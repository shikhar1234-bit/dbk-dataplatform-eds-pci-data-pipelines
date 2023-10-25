import argparse
import os
from argparse import Namespace
import sys
import pandas as pd
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, BIGQUERY_SERVICE, GCS_SERVICE
from commons.cloud.google.gcp_bigquery_manager import GCPBigqueryManager
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from datatest_strategy import PandasTest
from commons.logger import logger
from typing import List, Tuple
import json
from datetime import datetime, timedelta
from dateutil.parser import parse

log = logger.get_logger(__name__)
# CONSTANTS
test_strategy_registry = {
    'PandasTest': PandasTest
}
type_dict = {
    'INTEGER': 'Int64',
    'DATETIME': 'datetime64[ns]',
    'TIMESTAMP': 'datetime64[ns]',
    'STRING': 'object',
    'DATE': 'dbdate',
    'FLOAT': 'float64',
    'BOOLEAN': 'boolean'
}
ISO8601 = 'ISO8601'
UTC = 'UTC'
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)


def arg_parser() -> Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--DAG_ID", action="store", type=str, required=True)
    parser.add_argument("--SOURCE_DETAILS", action="store", type=json.loads, required=False, default=None)
    parser.add_argument("--TARGET_DETAILS", action="store", type=json.loads, required=False)
    parser.add_argument("--EXCLUDE_COLUMNS", action="store", type=json.loads, required=True)
    parser.add_argument("--TEST_STRATEGY", action="store", type=json.loads, required=True)
    parser.add_argument("--START_DATE", action="store", type=str, required=True)
    parser.add_argument("--END_DATE", action="store", type=str, required=True)
    parser.add_argument("--DAYS_GAP", action="store", type=str, required=True)
    parser.add_argument("--FILTERS", action="store", type=json.loads, required=False)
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

def cast_source_dataframe(source_df: pd.DataFrame, target_df: pd.DataFrame, warehouse_manager: GCPBigqueryManager,
                          args: Namespace) -> pd.DataFrame:
    """
    This function is used to cast source dataframe to match schema of target dataframe
    :param source_df: dataframe to be casted
    :param target_df: target dataframe
    :param warehouse_manager: service manager to read gcs files
    :param args: arguments
    :return: source dataframe
    """
    table = warehouse_manager.get_table(args.TARGET_DETAILS["dataset"], args.TARGET_DETAILS["table"])
    for col in table.schema:
        if col.name in source_df.columns:
            if str(target_df[col.name].dtype) != str(source_df[col.name].dtype):
                log.info("casting %s to type %s", col.name, type_dict[col.field_type])
                match col.field_type:
                    case 'TIMESTAMP':
                        source_df[col.name] = pd.to_datetime(
                            source_df[col.name],
                            format=ISO8601,
                            errors="raise",
                        )
                        source_df[col.name] = source_df[col.name].dt.tz_localize(UTC)
                    case 'DATETIME':
                        source_df[col.name] = pd.to_datetime(
                            source_df[col.name],
                            format=ISO8601,
                            errors="raise",
                        )
                    case _:
                        source_df[col.name] = source_df[col.name].astype(type_dict[col.field_type])

    return source_df


def get_cloud_storage_dataframe(warehouse_manager: GCPStorageManager, args: Namespace, value: str, type: str) -> pd.DataFrame:
    """
    This function is used to get cloud storage pandas dataframe
    :param warehouse_manager: service manager to read gcs files
    :param args: arguments
    :param value: date value to be filtered
    :param type: either source or target
    :return: source dataframe
    """
    match type:
        case 'SOURCE':
            file_format = args.SOURCE_DETAILS['file_format']
            file_path_prefix = args.SOURCE_DETAILS['file_path_prefix']
            bucket_name = args.SOURCE_DETAILS['bucket_name']
        case 'TARGET':
            file_format = args.TARGET_DETAILS['file_format']
            file_path_prefix = args.TARGET_DETAILS['file_path_prefix']
            bucket_name = args.TARGET_DETAILS['bucket_name']

    local_download_path_prefix = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                              file_path_prefix.format(DATE=value))
    os.makedirs(local_download_path_prefix)
    path = warehouse_manager.download_multiple(bucket_name,file_path_prefix.format(DATE=value), local_download_path_prefix,
                                               file_format)
    match file_format:
        case 'parquet':
            df = pd.read_parquet(path, engine='pyarrow', dtype_backend='numpy_nullable')
        case _:
            raise ValueError(f'unsupported file format {file_format}')
    log.info('gcs dataframe schema %s', df.dtypes)
    return df


def get_bigquery_dataframe(warehouse_manager: GCPBigqueryManager, args: Namespace, value: str, type: str) -> pd.DataFrame:
    """
    This function is used to get bigquery pandas dataframe
    :param warehouse_manager: service manager to query tables
    :param args: arguments
    :param value: date value to be filtered
    :param type: either source or target
    :return: source dataframe
    """
    match type:
        case 'SOURCE':
            table_ref = f'{args.SOURCE_DETAILS["project"]}.{args.SOURCE_DETAILS["dataset"]}.{args.SOURCE_DETAILS["table"]}'
            except_columns = ''
            unique = 'distinct' if args.SOURCE_DETAILS["distinct"] else ''
            datetime_filter = f"CAST({args.SOURCE_DETAILS['filter_by_column']} AS STRING) LIKE '%{value}%'" if args.SOURCE_DETAILS['filter_by_column'] else '1=1'
        case 'TARGET':
            table_ref = f'{args.TARGET_DETAILS["project"]}.{args.TARGET_DETAILS["dataset"]}.{args.TARGET_DETAILS["table"]}'
            except_columns = f'EXCEPT({",".join(args.EXCLUDE_COLUMNS)})'
            unique = 'distinct' if args.TARGET_DETAILS["distinct"] else ''
            datetime_filter = f"CAST({args.TARGET_DETAILS['filter_by_column']} AS STRING) LIKE '%{value}%'" if args.TARGET_DETAILS['filter_by_column'] else '1=1'
    filters = ' AND '.join([f"{i['col']} {i['operator']} {i['val']}" for i in args.FILTERS]) if args.FILTERS else '1=1'
    query = f"SELECT {unique} * {except_columns} FROM {table_ref} WHERE {filters} AND {datetime_filter};"
    log.info("Bigquery query to fetch data %s", query)
    df = warehouse_manager.execute_bq_query(query).to_dataframe()
    log.info('bq dataframe schema %s', df.dtypes)
    return df


def get_date_list(start_date: str, end_date: str, days_gap: str) -> List[str]:
    """
    This function is used to get list of dates
    :param start_date: start date to test
    :param end_date: end date to test
    :param days_gap: gap in days to be considered
    :return: list of dates
    """
    dates_list = []
    if start_date and end_date:
        start = parse(start_date)
        end = parse(end_date)
    while start <= end:
        dates_list.append(datetime.strftime(start, '%Y-%m-%d'))
        start = start + timedelta(days=int(days_gap))
    return dates_list


def get_dataframe(storage_manager: GCPStorageManager, bigquery_manager: GCPBigqueryManager, args: Namespace, value: str,
                  dag_id: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    This function is used to get source and target dataframe
    :param storage_manager: service manager to query tables
    :param bigquery_manager: service manager to read gcs files
    :param args: arguments
    :param value: value to filter
    :param dag_id: dag id
    """
    match dag_id:
        case 'digital_banking_testing_dag_gcs_bq':
            source_df = get_cloud_storage_dataframe(storage_manager, args, value,'SOURCE')
            target_df = get_bigquery_dataframe(bigquery_manager, args, value,'TARGET')
            log.info('cast source dataframe to match target dataframe')
            source_df = cast_source_dataframe(source_df, target_df, bigquery_manager, args)
        case 'digital_banking_testing_dag_bq_bq':
            source_df = get_bigquery_dataframe(bigquery_manager, args, value,'SOURCE')
            target_df = get_bigquery_dataframe(bigquery_manager, args, value,'TARGET')
    return source_df, target_df

def main():
    try:
        log.info("parsing arguments and obtaining service managers")
        args = arg_parser()
        bigquery_manager = get_bigquery_service_manager()
        storage_manager = get_storage_service_manager()
        log.info("get range of dates to test")
        dates = get_date_list(args.START_DATE, args.END_DATE, args.DAYS_GAP)
        for date in dates:
            log.info("get source and target dataframe")
            source_df, target_df = get_dataframe(storage_manager, bigquery_manager, args, date, args.DAG_ID)
            log.info("compare data frame using testing strategy %s", args.TEST_STRATEGY)
            for strategy in args.TEST_STRATEGY:
                test_strategy_registry[strategy](args).test_dataframe_equal(source_df, target_df)
        sys.exit(0)
    except Exception:
        log.error("Error while testing data", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
