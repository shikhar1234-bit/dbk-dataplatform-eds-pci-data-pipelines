import logging
import argparse
from google.cloud import firestore
import os
from google.cloud import storage
import json
from google.cloud.firestore_v1 import CollectionReference

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

FIRESTORE_GCS_FOLDER = 'firestore'
EDS_VENDOR_FILE_NAME_LIST = ["eds-dna.json", "eds-visa-dps.json", "eds-pscu.json"]


def arg_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder_path", action="store", required=True)
    parser.add_argument("--gcp_project_id", action="store", type=str, required=True)

    return parser.parse_args()


def firestore_config_update(args):
    """
    This function read config file from GCS and update collection in Firestore
    """
    # Config required for cloud function
    project_id = args['gcp_project_id']
    # Source bucket
    folder_path = args['folder_path']
    logger.info("Object info: {}".format(folder_path))
    logs = dict()
    logs['project_id'] = project_id
    logger.info("Trigger info: {}".format(logs))

    store = firestore.Client(project=project_id)

    for file_name in os.listdir(folder_path):
        if is_vendor_config(file_name):
            config_data = load_config(folder_path, file_name)
            collection_name = file_name.split(".")[0]
            logger.info("Going to update/create collection name %s", collection_name)
            collection_ref = store.collection(collection_name)
            update_vendor_configs(collection_ref, config_data)


def is_vendor_config(blob_name: str) -> bool:
    """
    Checks if the blob_name matches any of the eds vendors file pattern
    :param blob_name: vendor file name
    :return: True if matches else False
    """
    logger.info("is blob %s vendor config", blob_name)
    for vendor_file_name in EDS_VENDOR_FILE_NAME_LIST:
        if vendor_file_name == blob_name:
            return True
    return False


def update_vendor_configs(collection_ref: CollectionReference, config_data: dict) -> None:
    """
    Method updates firestore collection with the provided config_data
    Args:
        collection_ref: Firestore collection reference
        config_data: Dictionary object contains documents and key-value pairs of configs
    Return:
        None
    """
    # Iterate over each FI record in the JSON Config
    for record in config_data:
        # Get the document record from the JSON
        document_name = list(record.keys())[0]
        firestore_document = record[document_name]
        # Get reference to the document from Firestore
        firestore_document_ref = collection_ref.document(document_name)
        # If Config document exists merge it with the data from the JSON
        if firestore_document_ref.get().exists:
            logger.info("Overwriting existing document %s", document_name)
        else:
            logger.info("Adding new document %s".format(document_name))
        firestore_document_ref.set(firestore_document)


def load_config(folder_name, file_name):
    """
    Method loads config json file from github
    Args:
        folder_name github folder name
        file_name Config file name
    Returns:
        A dict which has config information
    """
    file_path = os.path.join(folder_name, file_name)
    config_data = json.load(open(file_path))
    logger.info("Config file fetched successfully")
    return config_data


def main():
    args = vars(arg_parser())
    try:
        firestore_config_update(args)
    except Exception as ex:
        logging.error("Error while handling cloud event", ex, exc_info=True)
        # raise Exception


if __name__ == '__main__':
    main()
