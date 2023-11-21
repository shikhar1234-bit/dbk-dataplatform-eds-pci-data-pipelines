import json
import base64
import os
import google.auth
from google.auth.transport.requests import AuthorizedSession
from google.cloud import storage
from google.cloud import firestore
from typing import Any, Dict
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
logger.addHandler(handler)

project_id = os.getenv("FIRESTORE_GCP_PROJECT_ID")
firestore_client = firestore.Client(project=project_id)
datasource_names = [
    "authorization",
    "settlement"
]
supported_file_extension = ['.txt', '.csv', '.parquet']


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


def trigger_dag(payload: Dict[str, Any]) -> google.auth.transport.Response:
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


def serialize_complex_objects(config: Dict[str, Any]) -> None:
    """
    Serializes complex objects present in config such as dictionary and list.

    :param config: Configuration which needs to be serialized
    :return:
    """
    for key, value in config.items():
        if isinstance(value, (list, dict)):
            config[key] = json.dumps(value)


def handler(cloud_event):
    event_data = json.loads(base64.b64decode(cloud_event["data"]).decode("utf-8"))
    logger.info("Event message data - %s ", event_data)
    bucket_name = event_data["bucket"]
    landing_file_path = event_data["name"]

    firestore_collection_name = os.getenv("FIRESTORE_COLLECTION_NAME")
    datasource_name = landing_file_path.split("/")[-3]
    if datasource_name not in datasource_names:
        logger.info("Exiting as incorrect document_name obtained %s", datasource_name)
        return
    logger.info("getting config for collection name %s document name %s", firestore_collection_name,
                datasource_name)
    config = get_config_from_firestore(firestore_collection_name, datasource_name)
    config["bucket_name"] = bucket_name
    config["landing_file_path"] = landing_file_path
    file_path = landing_file_path.split("/", 1)[1]
    temp_file_path = file_path
    file_extension = os.path.splitext(temp_file_path)[1]
    if file_extension in supported_file_extension:
        temp_file_path = os.path.splitext(file_path)[0]
    config["archive_file_path"] = f"archive/{file_path}"
    config["processed_file_path"] = f"processed/{file_path}"
    config["temp_file_path"] = f"temp/{temp_file_path}"
    config["target_file_path"] = f"target/{file_path}"
    config["gcp_project_id"] = os.getenv("GCP_PROJECT_ID")

    # Serialize the complex objects
    logger.info("serializing the complex objects in config")
    serialize_complex_objects(config)

    payload = {"conf": config}
    response = trigger_dag(payload)

    if response.status_code == 200:
        logger.info("Trigger dag successful %s", response.text)
    else:
        # raises HTTTPError exception
        response.raise_for_status()


def main(event, context):
    try:
        logger.info("event info %s", event)
        handler(event)
    except Exception:
        logging.error("Error while handling cloud event", exc_info=True)
        raise Exception