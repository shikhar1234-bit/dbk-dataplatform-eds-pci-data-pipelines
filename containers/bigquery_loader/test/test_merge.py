import argparse
import json
import pandas as pd
from pandas.testing import assert_frame_equal
import pytest
from containers.bigquery_loader.src import main
from google.cloud import storage, bigquery
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from test.test_merge_data import test_cases
from commons.logger import logger

log = logger.get_logger(__name__)


@pytest.fixture
def args():
    return argparse.Namespace(STAGING_DETAILS=json.loads('{"dataset_name": "bigquery_merge_test", '
                                                         '"create_staging_table": '
                                                         ' false, "source_format": "PARQUET", "compression": "snappy", '
                                                         '"table_name":"employee_staging"}'),
                              TARGET_DETAILS=json.loads('{"dataset_name": "bigquery_merge_test", "load_strategy": '
                                                        '"MERGE" '
                                                        ',"primary_key":["employee_id"],"update_key":"last_updated", '
                                                        '"table_name": "employee_target"}'),
                              BUCKET_NAME='dbk-sre-streamingapi-1575-us-container-testing',
                              STAGING_FILE_PATH="",
                              PROJECT_NAME='dbk-sre-streamingapi-1575',
                              LOGGING_CONFIG=None)


@pytest.fixture
def storage_manager():
    storage_client = storage.Client()
    storage_manager = GCPStorageManager(storage_client)
    return storage_manager


@pytest.fixture(autouse=True)
def setup_teardown(args):
    client = bigquery.Client()
    dataset_id = f"{args.PROJECT_NAME}.{args.TARGET_DETAILS['dataset_name']}"
    dataset = bigquery.Dataset(dataset_id)
    client.create_dataset(dataset)
    staging_table_id = f"{args.PROJECT_NAME}.{args.STAGING_DETAILS['dataset_name']}.{args.STAGING_DETAILS['table_name']}"
    target_table_id = f"{args.PROJECT_NAME}.{args.TARGET_DETAILS['dataset_name']}.{args.TARGET_DETAILS['table_name']}"
    staging_table_schema = [
        bigquery.SchemaField("employee_id", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("employee_name", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("joining_date", "DATE", mode="NULLABLE"),
        bigquery.SchemaField("last_updated", "TIMESTAMP", mode="NULLABLE"),
        bigquery.SchemaField("salary", "FLOAT", mode="NULLABLE"),
        bigquery.SchemaField("archive_file_path", "STRING", mode="REQUIRED")
    ]

    staging_table = bigquery.Table(staging_table_id, schema=staging_table_schema)
    client.create_table(staging_table)

    target_table_schema = staging_table_schema
    target_table_schema.append(
        bigquery.SchemaField("record_load_date_time", "TIMESTAMP", mode="NULLABLE"))

    target_tabel = bigquery.Table(target_table_id, schema=target_table_schema)
    client.create_table(target_tabel)
    yield
    client = bigquery.Client()
    dataset_id = f"{args.PROJECT_NAME}.{args.TARGET_DETAILS['dataset_name']}"
    client.delete_dataset(dataset_id, delete_contents=True, not_found_ok=True)


@pytest.mark.parametrize('test_case', test_cases['test_single_file'])
def test_single_file(args, storage_manager, test_case):
    local_file_path = test_case['local_file_path']
    args.STAGING_FILE_PATH = test_case['cloud_file_path']
    cloud_file_path = test_case['cloud_file_path']
    output_file_path = test_case['output_file_path']
    client = bigquery.Client()
    table_id = f"{args.PROJECT_NAME}.{args.TARGET_DETAILS['dataset_name']}.{args.TARGET_DETAILS['table_name']}"
    table_ref = client.get_table(table_id)
    df_expected = pd.read_parquet(output_file_path).sort_values(by=['employee_name']).reset_index(drop=True)
    storage_manager.write(args.BUCKET_NAME, cloud_file_path, local_file_path)
    main.execute(args)
    df_output = client.list_rows(table_ref).to_dataframe().drop(['record_load_date_time'], axis=1).sort_values(
        by=['employee_name']).reset_index(drop=True)
    assert_frame_equal(df_expected, df_output, check_dtype=False, check_like=True)


@pytest.mark.parametrize('test_case', test_cases['test_same_file'])
def test_same_file(args, storage_manager, test_case):
    local_file_path1 = test_case['local_file_path1']
    cloud_file_path1 = test_case['cloud_file_path1']

    storage_manager.write(args.BUCKET_NAME, cloud_file_path1, local_file_path1)

    local_file_path2 = test_case['local_file_path2']
    cloud_file_path2 = test_case['cloud_file_path2']
    storage_manager.write(args.BUCKET_NAME, cloud_file_path2, local_file_path2)
    output_file_path = test_case['output_file_path']
    df_expected = pd.read_parquet(output_file_path).drop_duplicates(). \
        sort_values(by=['employee_name']).reset_index(drop=True)

    args.STAGING_FILE_PATH = cloud_file_path1
    client = bigquery.Client()
    table_id = f"{args.PROJECT_NAME}.{args.TARGET_DETAILS['dataset_name']}.{args.TARGET_DETAILS['table_name']}"
    table_ref = client.get_table(table_id)
    main.execute(args)
    args.STAGING_FILE_PATH = cloud_file_path2
    main.execute(args)
    df_output = client.list_rows(table_ref).to_dataframe().drop(['record_load_date_time'], axis=1).sort_values(
        by=['employee_name']).reset_index(drop=True)
    assert_frame_equal(df_expected, df_output, check_dtype=False, check_like=True)


@pytest.mark.parametrize('test_case', test_cases['test_different_file'])
def test_different_file(args, storage_manager, test_case):
    local_file_path1 = test_case['local_file_path1']
    cloud_file_path1 = test_case['cloud_file_path1']

    storage_manager.write(args.BUCKET_NAME, cloud_file_path1, local_file_path1)

    local_file_path2 = test_case['local_file_path2']
    cloud_file_path2 = test_case['cloud_file_path2']

    storage_manager.write(args.BUCKET_NAME, cloud_file_path2, local_file_path2)
    output_file_path = test_case['output_file_path']
    df_expected = pd.read_parquet(output_file_path).drop_duplicates() \
        .sort_values(by=['employee_name']) \
        .reset_index(drop=True)

    args.STAGING_FILE_PATH = cloud_file_path1
    client = bigquery.Client()
    table_id = f"{args.PROJECT_NAME}.{args.TARGET_DETAILS['dataset_name']}.{args.TARGET_DETAILS['table_name']}"
    table_ref = client.get_table(table_id)
    main.execute(args)
    args.STAGING_FILE_PATH = cloud_file_path2
    main.execute(args)
    df_output = client.list_rows(table_ref).to_dataframe().drop(['record_load_date_time'], axis=1).sort_values(
        by=['employee_name']).reset_index(drop=True)
    assert_frame_equal(df_expected, df_output, check_dtype=False, check_like=True)
