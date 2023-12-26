import json
import logging
import time
from typing import Any
from google.cloud import storage
import functions_framework
import base64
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


def copy(source_bucket_name: str, source_blob_name: str, target_bucket_name: str,
         target_blob_name: str):
    """
    Copy the object from source bucket to destination bucket.
    :param source_bucket_name: Name of the source bucket
    :param source_blob_name: Source file path
    :param target_bucket_name: Name of the destination bucket
    :param target_blob_name: Destination file path
    :return:
    
    """
    source_bucket = storage_client.bucket(source_bucket_name)
    source_blob = source_bucket.blob(source_blob_name)
    target_bucket = storage_client.bucket(target_bucket_name)
    logger.info("Trying to copy blob %s in bucket %s to blob %s in bucket %s", source_blob_name,
                source_bucket_name, target_blob_name, target_bucket_name)
    blob_copy = source_bucket.copy_blob(source_blob, target_bucket, target_blob_name)
    logger.info("Blob %s in bucket %s copied to blob %s in bucket %s", source_blob_name, source_bucket_name,
                blob_copy.name, target_bucket_name)

    return blob_copy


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
        return INVALID_FILE
    datasource_name = landing_file_path.split("/")[2]
    fi_id = landing_file_path.split("/")[1]
    file_date = landing_file_path.split("/")[3]
    idx1 = bucket_name.index('-us-') + 4
    idx2 = bucket_name.index('-data')
    vendor = bucket_name[idx1:idx2]
    target_project_name = f"dbk-eds-{fi_id}"
    output_bucket_name = f"{target_project_name}-us-{vendor}-data"
    output_file_path = f"landing/{datasource_name}/{file_date}/{file_name}"
    blob_copy = copy(bucket_name, landing_file_path, output_bucket_name, output_file_path)

    if blob_copy is not None:
        return SUCCESSFUL_EXECUTION
    else:
        raise Exception(
            f"File copying from client bucket - {bucket_name}/{landing_file_path} to vendor bucket- {output_bucket_name}/{output_file_path} failed")


def log_success(time_elapsed: float):
    cloud_logger.log_struct(
        {
            "workflow_identifier": logging_config.get("workflow_identifier"),
            "status": "SUCCESS",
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
                "records_upserted_in_table": None,
                "table_name": logging_config.get("details").get("table_name"),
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
                "records_upserted_in_table": None,
                "table_name": logging_config.get("details").get("table_name"),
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
def main(cloud_event) -> Any:
    start_time = time.time()
    try:
        function_execution = handler(cloud_event)
        if function_execution is SUCCESSFUL_EXECUTION:
            log_success(time.time() - start_time)
    except Exception as e:
        log_failure(time.time() - start_time, e)
        logging.error("Error while handling cloud event", exc_info=True)
        raise Exception
