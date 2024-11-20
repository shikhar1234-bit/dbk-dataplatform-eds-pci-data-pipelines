import json
import os
import time
import uuid
import google.auth
from google.auth.transport.requests import AuthorizedSession
from google.cloud import firestore, storage
from cloudevents.http import CloudEvent
from typing import Any, Dict
import functions_framework
import base64
import logging
import requests
import traceback
from google.cloud import logging as cloud_logging


logging_config = {}
storage_client = storage.Client()
cloud_logging_client = cloud_logging.Client()
LOGGER_NAME = "pci-cloud-logging"
cloud_logger = cloud_logging_client.logger(LOGGER_NAME)
logger = logging.getLogger()
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
logger.addHandler(handler)

SUCCESSFUL_EXECUTION = 'SUCCESSFUL_EXECUTION'
INVALID_FILE = 'INVALID_FILE'

firestore_client = firestore.Client()
datasource_names = ["omaha_cardholder", "omaha_transaction", "cardholder_promotion", "cardholder_user_defined",
                    "cardholder_loyalty", "cardholder_detail"]

def get_config_from_firestore(firestore_collection_name: str, firestore_document_name: str) -> Dict[str, Any]:
    """
    Get and returns config stored in firestore.
    :param firestore_collection_name: collection name where corresponding document is stored
    :param firestore_document_name: document name where config is stored
    :return: A dictionary object representing the configuration
    
    """
    config = firestore_client.collection(firestore_collection_name).document(firestore_document_name).get()
    config_dict = config.to_dict()
    logger.info("firestore config %s", config_dict)
    if config_dict is None:
        raise ValueError(
            f"Can't find the specified firestore document {firestore_document_name} in collection {firestore_collection_name}."
        )
    return config_dict


def serialize_complex_objects(config: Dict[str, Any]) -> None:
    """
    Serializes complex objects present in config such as dictionary and list.

    :param config: Configuration which needs to be serialized
    :return:
    """
    for key, value in config.items():
        if isinstance(value, (list, dict)):
            config[key] = json.dumps(value)


def create_config(config: Dict[str, Any], event_data: Dict[str, str]) -> None:
    bucket_name = event_data.get("bucket")
    config["bucket_name"] = bucket_name
    config["target_bucket_name"] = f"{bucket_name}-obfuscated"
    config["landing_file_path"] = event_data.get("name")
    file_path = event_data.get("name").split("/", 1)[1]
    uuid_value = uuid.uuid4().hex
    staging_file_path = f'staging/{file_path}/{uuid_value}'
    config["archive_file_path"] = f"archive/{file_path}"
    config["processed_file_path"] = f"processed/{file_path}"
    config["staging_file_path"] = staging_file_path
    config["target_file_path"] = f"target/{file_path}"
    config["logging_config"]["workflow_identifier"] = ""
    config["logging_config"]["file_path"] = f"gs://{event_data.get('bucket')}/archive/{file_path}"
    config["logging_config"]["details"] = {}
    config["logging_config"]["details"]["file_size"] = event_data.get("size")
    config["logging_config"]["details"]["file_created_timestamp"] = event_data.get("timeCreated")
    config["logging_config"]["details"]["file_date"] = event_data.get("name").split("/")[3]
    config["logging_config"]["fi_id"] = event_data.get("name").split("/")[1]
    global logging_config
    logging_config = config["logging_config"]


def trigger_dag(payload: Dict[str, Any]) -> requests.Response:
    """
    Triggers dag.

    :param payload: Configuration which needs to be sent to dag
    :return: response object
    """
    airflow_uri = os.getenv("AIRFLOW_URI")
    dag_id = os.getenv("DAG_ID")
    credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    endpoint = f"api/v1/dags/{dag_id}/dagRuns"
    api_url = f"{airflow_uri}/{endpoint}"
    authorized_session = AuthorizedSession(credentials)
    logger.info("api url %s", api_url)
    return authorized_session.request("POST", api_url, timeout=180, json=payload)


def handler(cloud_event):
    """
    This functions handles cloud events and performs necessary actions
    :param cloud_event: cloud function generated dict
    :return: string response
    """

    event_data = json.loads(base64.b64decode(cloud_event.data.get("message").get("data")).decode("utf-8"))
    logger.info("Event message data - %s ", event_data)
    firestore_collection_name = os.getenv("FIRESTORE_COLLECTION_NAME")
    datasource_name = event_data.get("name").split("/")[-3]
    if datasource_name not in datasource_names:
        logger.info("Exiting as incorrect document_name obtained %s for collection %s", datasource_name,
                    firestore_collection_name)
        return INVALID_FILE

    logger.info("getting config for collection: %s, document: %s", firestore_collection_name, datasource_name)
    config = get_config_from_firestore(firestore_collection_name, datasource_name)
    create_config(config, event_data)

    logger.info("Serialize the complex objects in config %s", config)
    serialize_complex_objects(config)
    payload = {"conf": config}
    response = trigger_dag(payload)

    if response.status_code == 200:
        logger.info("Trigger dag successful %s", response.text)
    else:
        # raises HTTTPError exception
        response.raise_for_status()

    return SUCCESSFUL_EXECUTION


def log_success(time_elapsed: float):
    cloud_logger.log_struct(
        {
            "workflow_identifier": logging_config.get("workflow_identifier"),
            "status": "SUCCESS",
            "fi_id": logging_config.get("fi_id"),
            "vendor_name": logging_config.get("vendor_name"),
            "vendor_type": logging_config.get("vendor_type"),
            "component": logging_config.get("component"),
            "processing_state": "DATA_PROCESSING_STRATEGY",
            "datasource_name": logging_config.get("datasource_name"),
            "file_path": logging_config.get("file_path"),
            "time_taken_in_seconds": time_elapsed,
            "details": {
                "file_size": logging_config.get("details").get("file_size"),
                "file_created_timestamp": logging_config.get("details").get("file_created_timestamp"),
                "file_date": logging_config.get("details").get("file_date")
            },
            "error": {
                "message": None,
                "stacktrace": None,
                "code": None
            }
        }
    )


def log_failure(time_elapsed: float, error: Exception):
    cloud_logger.log_struct(
        {
            "workflow_identifier": logging_config.get("workflow_identifier"),
            "status": "FAILURE",
            "fi_id": logging_config.get("fi_id"),
            "vendor_name": logging_config.get("vendor_name"),
            "vendor_type": logging_config.get("vendor_type"),
            "component": logging_config.get("component"),
            "processing_state": "DATA_PROCESSING_STRATEGY",
            "datasource_name": logging_config.get("datasource_name"),
            "file_path": logging_config.get("file_path"),
            "time_taken_in_seconds": time_elapsed,
            "details": {
                "file_size": logging_config.get("details").get("file_size"),
                "file_created_timestamp": logging_config.get("details").get("file_created_timestamp"),
                "file_date": logging_config.get("details").get("file_date")
            },
            "error": {
                "message": f"File couldn't be copied - {error}",
                "stacktrace": traceback.format_exc(),
                "code": None
            }
        }
    )


@functions_framework.cloud_event
def main(cloud_event: CloudEvent):
    start_time = time.time()
    try:
        logger.info("event info %s", cloud_event)
        function_execution = handler(cloud_event)
        if function_execution is SUCCESSFUL_EXECUTION:
            log_success(time.time() - start_time)
    except Exception as e:
        log_failure(time.time() - start_time, e)
        logging.error("Error while handling cloud event %s", e, exc_info=True)
        raise e
