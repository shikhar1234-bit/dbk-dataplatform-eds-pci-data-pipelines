import sys
from google.cloud import storage
from argparse import ArgumentParser
from argparse import Namespace
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE, CLOUD_LOGGING_SERVICE
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from commons.logger import logger
import json
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
import time
import traceback


CLOUD_LOGGER_NAME = "pci-cloud-logging"
PROCESSING_STATE = "DATA_ARCHIVAL"

log = logger.get_logger(__name__)
def arg_parser() -> Namespace:
    """
    Parses command line arguments.

    :return: Returns the namespace containing all the arguments.
    """
    parser = ArgumentParser()
    parser.add_argument("--SOURCE_BUCKET_NAME", action="store", type=str, required=True)
    parser.add_argument("--SOURCE_BLOB_NAME", action="store", type=str, required=True)
    parser.add_argument("--TARGET_BUCKET_NAME", action="store", type=str, required=True)
    parser.add_argument("--TARGET_BLOB_NAME", action="store", type=str, required=True)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=False, default=None)
    return parser.parse_args()


def main():
    start_time = time.time()
    args: Namespace = arg_parser()
    gcp_credential_manager = GCPCredentialManager()
    cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                          PROCESSING_STATE, args.LOGGING_CONFIG)
    try:
        storage_client: storage.Client = gcp_credential_manager.connect(GCS_SERVICE)
        gcp_storage_manager = GCPStorageManager(storage_client)
        gcp_storage_manager.copy(args.SOURCE_BUCKET_NAME, args.SOURCE_BLOB_NAME, args.TARGET_BUCKET_NAME,
                                 args.TARGET_BLOB_NAME)
        if args.LOGGING_CONFIG is not None:
            cloud_logger.log_success(time.time() - start_time)
        sys.exit(0)
    except Exception as e:
        if args.LOGGING_CONFIG is not None:
            error_message = f"File gs://{args.SOURCE_BUCKET_NAME}/{args.SOURCE_BLOB_NAME} couldn't be copied to gs://{args.TARGET_BUCKET_NAME}/{args.TARGET_BLOB_NAME} - {e}"
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Files couldn't be copied %s", e, exc_info=True)
        sys.exit(1)
        


if __name__ == "__main__":
    main()
