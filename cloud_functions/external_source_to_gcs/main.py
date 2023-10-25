import json
import os
import google.auth
import requests
from google.auth.transport.requests import AuthorizedSession
from google.cloud import firestore
from typing import Any, Dict
import functions_framework

firestore_gcp_project_id = os.getenv("FIRESTORE_GCP_PROJECT_ID")
firestore_client = firestore.Client(project=firestore_gcp_project_id)


def get_config_from_firestore(firestore_collection_name: str, firestore_document_name: str) -> Dict[str, Any]:
    """
    Get and returns config stored in firestore.

    :param firestore_collection_name: collection name where corresponding document is stored
    :param firestore_document_name: document name where config is stored
    :return: A dictionary object representing the configuration
    """
    config = firestore_client.collection(firestore_collection_name).document(firestore_document_name).get()
    config_dict = config.to_dict()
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


def trigger_dag(payload: Dict[str, str]) -> google.auth.transport.Response:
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
    return authorized_session.request("POST", api_url, timeout=90, json=payload)


@functions_framework.cloud_event
def main(cloud_event) -> Any:
    event_data = cloud_event.data["message"]["attributes"]
    firestore_collection_name = os.getenv("FIRESTORE_COLLECTION_NAME")
    firestore_document_name = event_data['doc_name']
    # Get config from firestore
    config = get_config_from_firestore(firestore_collection_name, firestore_document_name)
    # Serialize the complex objects
    serialize_complex_objects(config)

    # Trigger dag
    payload = {"conf": config}
    response = trigger_dag(payload)

    if response.status_code == 403:
        raise requests.HTTPError("You do not have a permission to perform this operation."
                                 f"{response.headers} / {response.text}")
    elif response.status_code != 200:
        response.raise_for_status()
    else:
        return response.text
