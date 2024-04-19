import argparse
from argparse import Namespace
import sys
import json
import random
import string
from app_config import DATASET
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, BIGQUERY_SERVICE, CLOUD_LOGGING_SERVICE
from commons.cloud.google.gcp_bigquery_manager import GCPBigqueryManager
from cloud_dlp.inspect import Inspect
from commons.logger import logger
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
import time
import traceback

CLOUD_LOGGER_NAME = "pci-cloud-logging"
PROCESSING_STATE = "DATA_VERIFICATION"

log = logger.get_logger(__name__)


def arg_parser() -> Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--PROJECT_NAME", action="store", type=str, default=None)
    parser.add_argument("--BUCKET_NAME", action="store", type=str, required=True)
    parser.add_argument("--TARGET_FILE_PATH", action="store", type=str, required=True)
    parser.add_argument("--CLOUDDLP_CONFIG", action="store", type=json.loads, required=True)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=True)
    return parser.parse_args()


def load_file_to_bigquery(bigquery_manager: GCPBigqueryManager, args: Namespace) -> str:
    """
    This function loads file into temporary bigquery table
    :param bigquery_manager: bigquery manager
    :param args: parsed arguments
    :return: temporary table name
    """
    entity_name = args.TARGET_FILE_PATH.split('/')[2]
    temp_table_name = f"temp_{entity_name}_{''.join(random.choice(string.ascii_lowercase) for _ in range(5))}"
    schema = args.CLOUDDLP_CONFIG.get('table_schema', None)
    autodetect = False if schema else True
    bigquery_manager.load_to_bq_uri(DATASET, temp_table_name, 'WRITE_TRUNCATE', args.CLOUDDLP_CONFIG['file_format'],
                                    f'gs://{args.BUCKET_NAME}/{args.TARGET_FILE_PATH}',
                                    args.CLOUDDLP_CONFIG.get('field_delimiter'), autodetect, schema)
    return temp_table_name


def delete_bigquery_temptable(bigquery_manager: GCPBigqueryManager, args: Namespace, temp_table_name: str):
    """
    This function deletes temporary bigquery table
    :param bigquery_manager: bigquery manager
    :param temp_table_name: temporary table name
    :param args: parsed arguments
    :return:
    """
    bigquery_manager.delete_bq_table(args.PROJECT_NAME, DATASET, temp_table_name, True)


def get_bigquery_manager() -> GCPBigqueryManager:
    """
    This function is used to get cloud_bigquery_manager
    :return: bigquery_manager
    """
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(BIGQUERY_SERVICE)
    return GCPBigqueryManager(client)


def main():
    start_time = time.time()
    args = None
    log.info("parsing arguments and getting storage service manager")
    try:
        args = arg_parser()
        gcp_credential_manager = GCPCredentialManager()
        cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                              PROCESSING_STATE, args.LOGGING_CONFIG)
        bigquery_manager = get_bigquery_manager()
        # load data into a temporary bq dataset and table
        temp_table_name = load_file_to_bigquery(bigquery_manager, args)
        log.info('loaded file data to temporary table %s', temp_table_name)
        # get table name and inspect for sensitive information using info_types
        inspect = Inspect(temp_table_name, args, bigquery_manager)
        response_file_uri = inspect.process()
        log.info('cloud dlp response file uri - %s', response_file_uri)
        # raise an alert if findings are available in response uri
        if response_file_uri is not None:
            error_message = f"File gs://{args.BUCKET_NAME}/{args.TARGET_FILE_PATH} has non-obfuscated sensitive information - {response_file_uri}"
            log.info('cloud logger error msg - %s', error_message)
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc(), status='WARNING')
        # delete temporary table
        delete_bigquery_temptable(bigquery_manager, args, temp_table_name)
        if args.LOGGING_CONFIG is not None:
            cloud_logger.log_success(time.time() - start_time)
        sys.exit(0)
    except Exception as e:
        if args is not None:
            if args.LOGGING_CONFIG is not None:
                error_message = f"File gs://{args.BUCKET_NAME}/{args.TARGET_FILE_PATH} can't be verified for sensitive information - {e}"
                cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Error in running pii_pci_checker", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
