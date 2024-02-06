import argparse
from argparse import Namespace
import sys
import json
import random
import string
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE, CLOUD_LOGGING_SERVICE
from commons.cloud.google.gcp_bigquery_manager import GCPBigqueryManager
from cloud_dlp.inspect import Inspect
from commons.logger import logger
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
import time
import traceback

CLOUD_LOGGER_NAME = "midas-cloud-logging"
PROCESSING_STATE = "DATA_VERIFICATION"

log = logger.get_logger(__name__)


def arg_parser() -> Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--PROJECT_NAME", action="store", type=json.loads, default=None)
    parser.add_argument("--TEMP_TABLE_DETAILS", action="store", type=json.loads, default=None)
    parser.add_argument("--BUCKET_NAME", action="store", type=str, required=True)
    parser.add_argument("--TARGET_FILE_PATH", action="store", type=str, required=True)
    parser.add_argument("--INFO_TYPE_LIST", action="store", type=str, required=True)
    parser.add_argument("--CUSTOM_INFO_TYPE_LIST", action="store", type=str, required=True)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=False, default=None)
    return parser.parse_args()


def load_file_to_bigquery(bigquery_manager: GCPBigqueryManager, args: Namespace) -> str:
    """
    This function loads file into temporary bigquery table
    :param bigquery_manager: bigquery manager
    :param args: parsed arguments
    :return: temporary table name
    """
    temp_table_name = f"temp-{''.join(random.choice(string.ascii_lowercase) for _ in range(5))}"
    bigquery_manager.load_to_bq_uri(args.TEMP_TABLE_DETAILS['dataset_name'],temp_table_name,'WRITE_TRUNCATE',args.TEMP_TABLE_DETAILS['source_format'],f'gs://{args.BUCKET_NAME}/{args.TARGET_FILE_PATH}')
    return temp_table_name

def delete_bigquery_table(bigquery_manager: GCPBigqueryManager, temp_table_name: str, args: Namespace):
    """
    This function deletes temporary bigquery table
    :param bigquery_manager: bigquery manager
    :param temp_table_name: temporary table name
    :param args: parsed arguments
    :return:
    """
    bigquery_manager.delete_bq_table(args.PROJECT_NAME,args.TEMP_TABLE_DETAILS['dataset_name'],temp_table_name,True)


def get_table_data(bigquery_manager: GCPBigqueryManager, args:Namespace, table_name: str) -> dict:
    """
    This function query table data
    :param bigquery_manager: bigquery manager
    :param args: parsed arguments
    :param table_name: name of the table containing data
    :return: table data as dict
    """
    df = bigquery_manager.read_full_table(args.PROJECT_NAME,args.TEMP_TABLE_DETAILS['dataset_name'],table_name)
    table = {
        'headers': [{'name': str(i)} for i in list(df.columns)],
        'rows': [{'values': [{'string_value': json.dumps(v)} for v in r] for r in df.values}]
    }
    return table
def get_bigquery_manager() -> GCPBigqueryManager:
    """
    This function is used to get cloud_bigquery_manager
    :return: bigquery_manager
    """
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(GCS_SERVICE)
    return GCPBigqueryManager(client)
def main():
    start_time = time.time()
    log.info("parsing arguments and getting storage service manager")
    args = arg_parser()
    gcp_credential_manager = GCPCredentialManager()
    cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                          PROCESSING_STATE, args.LOGGING_CONFIG)
    try:
        bigquery_manager = get_bigquery_manager()
        #load data into a temporary bq table
        temp_table_name = load_file_to_bigquery(bigquery_manager,args)
        #get table data and inspect for sensitive information using info_types
        table_data = get_table_data(bigquery_manager,args,temp_table_name)
        inspect = Inspect(table_data,args)
        response = inspect.process()
        #raise an alert if findings are available in response dict
        sensitive_data = []
        if response.result.findings:
            for finding in response.result.findings:
                sensitive_data.append(str(finding.location.content_locations))
            error_message = f"File gs://{args.BUCKET_NAME}/{args.TARGET_FILE_PATH} has non-obfuscated sensitive information - {sensitive_data}"
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        #delete temporary table
        delete_bigquery_table(bigquery_manager, temp_table_name, args)
        if args.LOGGING_CONFIG is not None:
            cloud_logger.log_success(time.time() - start_time)
        sys.exit(0)
    except Exception as e:
        if args.LOGGING_CONFIG is not None:
            error_message = f"File gs://{args.BUCKET_NAME}/{args.TARGET_FILE_PATH} can't be verified for sensitive information - {e}"
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Error in running pii_pci_checker", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
