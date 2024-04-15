import pytest
from argparse import Namespace
from commons.cloud.google.gcp_bigquery_manager import GCPBigqueryManager
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE, BIGQUERY_SERVICE
from google.cloud.bigquery import LoadJobConfig
from google.cloud import bigquery
from commons.logger import logger
from test_inspect_data import test_cases
from cloud_dlp.inspect import Inspect
from utility import get_response_data_fields
import os
import glob

log = logger.get_logger(__name__)

# CONSTANT
TEST_BUCKET_ID = 'dbk-sre-streamingapi-1575-staging-data'
LOCAL_PATH = 'pii_pci_checker'
gcp_credentialmanager = GCPCredentialManager()
bq_client = gcp_credentialmanager.connect(BIGQUERY_SERVICE)
gcs_client = gcp_credentialmanager.connect(GCS_SERVICE)
bigquery_manager = GCPBigqueryManager(bq_client)


@pytest.fixture(autouse=True)
def setup_teardown():
    bucket = gcs_client.bucket(TEST_BUCKET_ID)
    bq_client.create_dataset(bigquery.Dataset('dbk-sre-streamingapi-1575.cloud_dlp'), exists_ok=True)
    config = LoadJobConfig(
        autodetect=True,
        write_disposition='WRITE_TRUNCATE',
        source_format='CSV'
    )

    def upload_files_to_tables(path):
        for local_file in glob.glob(path + '/**'):
            if not os.path.isfile(local_file):
                bucket_blob = bucket.blob(local_file + '/')
                bucket_blob.upload_from_string('', content_type='application/x-www-form-urlencoded;charset=UTF-8')
                upload_files_to_tables(local_file)
            else:
                bucket_blob = bucket.blob(local_file)
                bucket_blob.upload_from_filename(local_file)
                bq_client.load_table_from_uri(
                    source_uris=f'gs://dbk-sre-streamingapi-1575-staging-data/{local_file}',
                    destination=f'dbk-sre-streamingapi-1575.cloud_dlp.{"_".join(local_file.split("/")[:-1])}_data',
                    job_config=config
                )

    upload_files_to_tables(LOCAL_PATH)
    yield
    blobs = bucket.list_blobs(prefix=LOCAL_PATH)
    for blob in blobs:
        blob.delete()
    bq_client.delete_dataset(bigquery.Dataset('dbk-sre-streamingapi-1575.cloud_dlp'), delete_contents=True,
                             not_found_ok=True)


@pytest.mark.parametrize('test_case', test_cases['positive_test_cases'])
def test_positive(test_case):
    input_table = test_case['input']['table_name']
    field_ids = test_case['output']['clouddlp_field_id']
    response_uri_bool_expected = test_case['output']['response_uri']
    config = test_case['config']
    args = Namespace(**config)
    response_uri = Inspect(table_name=input_table, args=args, bigquery_manager=bigquery_manager).process()
    response_uri_bool = True if response_uri else False
    assert response_uri_bool is response_uri_bool_expected
    if response_uri_bool:
        response_bucket = config['CLOUDDLP_CONFIG']['response_bucket_name'].format(GCP_PROJECT_ID=config['PROJECT_NAME'])
        response_filepath = response_uri.removeprefix(f'gs://{response_bucket}/')
        # response_table = response_uri.split('/')[-1].removesuffix('.json')
        sensitive_columns = get_response_data_fields(response_bucket,response_filepath)
        assert sorted(field_ids) == sorted(sensitive_columns)


@pytest.mark.parametrize('test_case', test_cases['exception_test_cases'])
def test_exception(test_case):
    input_table = test_case['input']['table_name']
    exception = test_case['exception']
    config = test_case['config']
    args = Namespace(**config)
    with pytest.raises(exception):
        Inspect(table_name=input_table, args=args, bigquery_manager=bigquery_manager).process()
