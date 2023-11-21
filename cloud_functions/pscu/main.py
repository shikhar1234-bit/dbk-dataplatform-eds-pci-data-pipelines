import json
import os
import google.auth
from google.auth.transport.requests import AuthorizedSession
from google.cloud import firestore, storage
from cloudevents.http import CloudEvent
from typing import Any, Dict
import functions_framework
import base64
import logging
import sys
import requests

storage_client = storage.Client()

logger = logging.getLogger()
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
logger.addHandler(handler)

firestore_client = firestore.Client()
datasource_names = ["omaha_cardholder", "omaha_transaction", "cardholder_promotion", "cardholder_user_defined", "cardholder_loyalty", "cardholder_detail"]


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
    config["bucket_name"] = event_data.get("bucket")
    config["landing_file_path"] = event_data.get("name")
    file_path = event_data.get("name").split("/", 1)[1]
    config["archive_file_path"] = f"archive/{file_path}"
    config["processed_file_path"] = f"processed/{file_path}"
    staging_file_path = os.path.splitext(file_path)[0]
    config["staging_file_path"] = f"staging/{staging_file_path}"
    config["target_file_path"] = f"target/{file_path}"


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
    return authorized_session.request("POST", api_url, timeout=90, json=payload)


def handler(cloud_event) -> None:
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
        return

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


@functions_framework.cloud_event
def main(cloud_event: CloudEvent):
    try:
        logger.info("event info %s", cloud_event)
        handler(cloud_event)
    except Exception as e:
        logging.error("Error while handling cloud event %s", e, exc_info=True)
        raise e
