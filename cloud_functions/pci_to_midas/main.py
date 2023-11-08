import json
import logging
from typing import Any
from google.cloud import storage
import functions_framework
import base64
from google.cloud import logging as cloud_logging

cloud_logging_client = cloud_logging.Client()
LOGGER_NAME = "pci-cloud-logging"
cloud_logger = cloud_logging_client.logger(LOGGER_NAME)
logger = logging.getLogger()
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
logger.addHandler(handler)


def copy(source_bucket_name: str, source_blob_name: str, target_bucket_name: str,
         target_blob_name: str) -> None:
    """
    Copy the object from source bucket to destination bucket.
    :param source_bucket_name: Name of the source bucket
    :param source_blob_name: Source file path
    :param target_bucket_name: Name of the destination bucket
    :param target_blob_name: Destination file path
    :param target_project_id : Destination project id
    :return:
    
    """
    storage_client = storage.Client()
    source_bucket = storage_client.bucket(source_bucket_name)
    source_blob = source_bucket.blob(source_blob_name)
    target_bucket = storage_client.bucket(target_bucket_name)
    logger.info("Trying to copy blob %s in bucket %s to blob %s in bucket %s", source_blob_name,
                source_bucket_name, target_blob_name, target_bucket_name)
    blob_copy = source_bucket.copy_blob(source_blob, target_bucket, target_blob_name)
    logger.info("Blob %s in bucket %s copied to blob %s in bucket %s", source_blob_name, source_bucket_name,
                blob_copy.name, target_bucket_name)


def handler(cloud_event):
    """
    This functions handles cloud events and performs neccessary actions
    :param cloud_event: cloud function generated dict
    :return: string response
    """

    event_data = json.loads(base64.b64decode(cloud_event.data["message"]["data"]).decode("utf-8"))
    logger.info(f"event data - {event_data}")
    bucket_name = event_data["bucket"]
    landing_file_path = event_data["name"]
    file_name = landing_file_path.split("/")[-1]

    # this check help us to prevent unnecessary trigger of dag when spark writes temp files in target bucket
    if file_name == '_SUCCESS' or "_temporary" in landing_file_path.split('/'):
        return
    datasource_name = landing_file_path.split("/")[2]
    fi_id = landing_file_path.split("/")[1]
    file_date = landing_file_path.split("/")[3]
    idx1 = bucket_name.index('-us-') + 4
    idx2 = bucket_name.index('-data')
    vendor = bucket_name[idx1:idx2]
    target_project_name = f"dbk-eds-{fi_id}"
    output_bucket_name = f"{target_project_name}-us-{vendor}-data"
    output_file_path = f"landing/{datasource_name}/{file_date}/{file_name}"
    copy(bucket_name, landing_file_path, output_bucket_name, output_file_path)


@functions_framework.cloud_event
def main(cloud_event) -> Any:
    try:
        logger.info("event info %s", cloud_event)
        handler(cloud_event)
    except Exception as e:
        logging.error("Error while handling cloud event", exc_info=True)
        raise Exception
