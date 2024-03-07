import argparse
from argparse import Namespace
import sys
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE
from commons.logger import logger
import json
from google.cloud import storage
from failure_logger import MissingFiles

log = logger.get_logger(__name__)

# CONSTANTS
FAILURE_LOGGER_DICT = {
    'MISSING_FILES': MissingFiles
}


def arg_parser() -> Namespace:
    """
    This function parses arguments
    :return: parsed argument
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--PROJECT_NAME", action="store", type=str, required=True)
    parser.add_argument("--DATE", action="store", type=str, required=True)
    parser.add_argument("--VENDOR_BUCKETS_INFO", action="store", type=json.loads, required=True)
    parser.add_argument("--FAILURE_LOGGERS", action="store", type=json.loads, required=False, default=['MISSING_FILES'])
    return parser.parse_args()


def get_storage_service_client() -> storage.Client:
    """
    This function return storage service client
    :return: gcs storage service client
    """
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(GCS_SERVICE)
    return client


def main():
    """
    main entry point of container
    """
    log.info("parsing arguments and obtaining service clients")
    args = arg_parser()
    storage_client = get_storage_service_client()
    try:
        log.info("processing failure loggers passed by user")
        for failure_logger in args.FAILURE_LOGGERS:
            FAILURE_LOGGER_DICT[failure_logger](args, storage_client).execute()
        sys.exit(0)
    except Exception:
        log.error("Error while monitoring vendors", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
