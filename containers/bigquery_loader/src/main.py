import argparse
from io import StringIO
from argparse import Namespace
import sys
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, BIGQUERY_SERVICE, GCS_SERVICE, \
    CLOUD_LOGGING_SERVICE
from commons.cloud.google.gcp_bigquery_manager import GCPBigqueryManager
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from google.cloud import bigquery
from table_load_strategy import Merge, Overwrite, Append
from commons.logger import logger
import json
import time
import traceback
import uuid
from google.api_core.exceptions import BadRequest
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager

PROCESSING_STATE = "DATA_STORAGE"
CLOUD_LOGGER_NAME = "midas-cloud-logging"
log = logger.get_logger(__name__)

# CONSTANTS
load_strategy_registry = {
    Merge.get_name(): Merge,
    Overwrite.get_name(): Overwrite,
    Append.get_name(): Append
}


def arg_parser() -> Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--STAGING_DETAILS", action="store", type=json.loads, required=True)
    parser.add_argument("--TARGET_DETAILS", action="store", type=json.loads, required=True)
    parser.add_argument("--BUCKET_NAME", action="store", type=str, required=True)
    parser.add_argument("--STAGING_FILE_PATH", action="store", type=str, required=True)
    parser.add_argument("--PROJECT_NAME", action="store", type=str, required=True)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=False, default=None)
    return parser.parse_args()


def get_storage_service_manager() -> GCPStorageManager:
    """
    This function is used to get storage service manager
    :return: service manager
    """
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(GCS_SERVICE)
    return GCPStorageManager(client)


def get_bigquery_service_manager() -> GCPBigqueryManager:
    """
    This function is used to get bigquery service manager
    :return: service manager
    """
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(BIGQUERY_SERVICE)
    return GCPBigqueryManager(client)


def prepare_begin_transaction_query() -> str:
    """
    This function is used to prepare begin transaction query
    :return: string
    """
    return "BEGIN TRANSACTION;"


def prepare_commit_transaction_query() -> str:
    """
    This function is used to prepare commit transaction query
    :return: string
    """
    return "COMMIT TRANSACTION;"


def create_bq_query(args: Namespace, warehouse_manager: GCPBigqueryManager) -> str:
    """
    This function creates upsert query to load data to target table
    :param args: passed arguments
    :param warehouse_manager: manager for warehouse service
    :return: upsert query
    """

    writer = StringIO()
    begin_transaction_query = prepare_begin_transaction_query()
    writer.write(begin_transaction_query)
    load_strategy_query = load_strategy_registry[args.TARGET_DETAILS["load_strategy"]](args,
                                                                                       warehouse_manager).prepare_query()
    writer.write(load_strategy_query)
    commit_transaction_query = prepare_commit_transaction_query()
    writer.write(commit_transaction_query)
    bq_query = writer.getvalue()
    return bq_query


def load_data_to_targettable(warehouse_manager: GCPBigqueryManager, args: Namespace) -> int:
    """
    This function is used to load data to target table
    :param warehouse_manager: service manager to query tables
    :param args: passed arguments
    """
    try:
        uri = f'gs://{args.BUCKET_NAME}/{args.STAGING_FILE_PATH}'
        log.info("loading data to staging table %s from uri %s", args.STAGING_DETAILS['table_name'], uri)
        write_disposition = bigquery.WriteDisposition.WRITE_EMPTY
        warehouse_manager.load_to_bq_uri(args.STAGING_DETAILS['dataset_name'], args.STAGING_DETAILS['table_name'],
                                         write_disposition, args.STAGING_DETAILS['source_format'],
                                         uri)
        log.info("creating query")
        bq_query = create_bq_query(args, warehouse_manager)
        log.info("executing query: %s", bq_query)

        # Below block of code is added to handle google.api_core.exceptions.BadRequest: 400 Query error:
        # Transaction is aborted due to concurrent update against table
        max_retry = 15
        current_retry = 0
        while current_retry < max_retry:
            try:
                warehouse_manager.execute_bq_query(bq_query)
                number_of_rows_inserted = warehouse_manager.get_count_of_rows(args.PROJECT_NAME,
                                                                              args.STAGING_DETAILS['dataset_name'],
                                                                              args.STAGING_DETAILS['table_name'])
                log.info("Successfully loaded data to target table %s.%s", args.TARGET_DETAILS.get("dataset_name"),
                         args.TARGET_DETAILS.get("table_name"))
                break
            except BadRequest as e:
                current_retry += 1
                log.info("Couldn't load data from staging table %s.%s to target table %s.%s - %s",
                         args.STAGING_DETAILS.get('dataset_name'), args.STAGING_DETAILS.get('table_name'),
                         args.TARGET_DETAILS.get("dataset_name"), args.TARGET_DETAILS.get("table_name"), e)
                log.info("Retrying... - %s/%s", current_retry, max_retry)
                time.sleep(60)
        else:
            raise Exception(
                f"Couldn't load data from staging table {args.STAGING_DETAILS.get('dataset_name')}.{args.STAGING_DETAILS.get('table_name')} to target table {args.TARGET_DETAILS.get('dataset_name')}.{args.TARGET_DETAILS.get('table_name')}")
        return number_of_rows_inserted
    except Exception:
        log.error("Error while loading data from staging bucket %s", args.BUCKET_NAME, exc_info=True)
        raise Exception(
            f'Error while loading data from staging bucket {args.BUCKET_NAME} to target table {args.TARGET_DETAILS["table_name"]}, deleted staging table {args.STAGING_DETAILS["table_name"]} data')
    finally:
        log.info("truncate staging table %s", args.STAGING_DETAILS['table_name'])
        warehouse_manager.truncate_table(args.PROJECT_NAME, args.STAGING_DETAILS['dataset_name'],
                                         args.STAGING_DETAILS['table_name'])


def create_temp_staging_table(project_name: str, dataset_name: str, table_name: str,
                              bigquery_manager: GCPBigqueryManager) -> str:
    old_table_name_full = f"{project_name}.{dataset_name}.{table_name}"
    new_table_name = f"{table_name}_{uuid.uuid4().hex}"
    new_table_name_full = f"{project_name}.{dataset_name}.{new_table_name}"
    query = f"CREATE TABLE {new_table_name_full} LIKE {old_table_name_full}"
    bigquery_manager.execute_bq_query(query)
    log.info("Successfully created table %s", new_table_name_full)
    return new_table_name


def execute(args):
    bigquery_manager = get_bigquery_service_manager()
    # We have set the default value to true for create_staging_table flag now as dags are already kicked off for
    # digital banking tables. Later default value would be set to false.
    if args.STAGING_DETAILS.get("create_staging_table", True):
        new_temp_staging_table = None
        try:
            new_temp_staging_table = create_temp_staging_table(args.PROJECT_NAME,
                                                               args.STAGING_DETAILS.get("dataset_name"),
                                                               args.STAGING_DETAILS.get("table_name"),
                                                               bigquery_manager)
            args.STAGING_DETAILS["table_name"] = new_temp_staging_table
            number_of_rows_inserted = load_data_to_targettable(bigquery_manager, args)
        finally:
            if new_temp_staging_table is not None:
                bigquery_manager.delete_bq_table(args.PROJECT_NAME, args.STAGING_DETAILS.get("dataset_name"),
                                                 new_temp_staging_table, True)
    else:
        log.info("check staging table %s is empty", args.STAGING_DETAILS['table_name'])
        staging_table_has_data = bigquery_manager.table_has_data(args.PROJECT_NAME,
                                                                 args.STAGING_DETAILS['dataset_name'],
                                                                 args.STAGING_DETAILS['table_name'])
        if staging_table_has_data:
            raise Exception(f'Staging Table {args.STAGING_DETAILS["table_name"]} is not empty')
        log.info("load data to target table %s", args.TARGET_DETAILS['table_name'])
        number_of_rows_inserted = load_data_to_targettable(bigquery_manager, args)

    return number_of_rows_inserted


def main():
    """
    main entry point of bigquey container
    """
    start_time = time.time()
    log.info("parsing arguments and obtaining service managers")
    args = arg_parser()
    gcp_credential_manager = GCPCredentialManager()
    cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                          PROCESSING_STATE, args.LOGGING_CONFIG)
    try:
        number_of_rows_inserted = execute(args)
        if args.LOGGING_CONFIG is not None:
            cloud_logger.log_success(time.time() - start_time, number_of_rows_inserted)
        sys.exit(0)
    except Exception as e:
        if args.LOGGING_CONFIG is not None:
            error_message = f"File gs://{args.BUCKET_NAME}/{args.STAGING_FILE_PATH} data couldn't be loaded to table {args.TARGET_DETAILS['table_name']} - {e}"
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Error while loading data from gcs to bq", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
