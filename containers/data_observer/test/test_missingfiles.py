import pytest
from test_missingfiles_data import test_cases
from argparse import Namespace
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from commons.logger import logger
from google.cloud import storage
from main import FAILURE_LOGGER_DICT
from utility import get_failed_logs,copy_files_to_uri,delete_files_in_uri
log = logger.get_logger(__name__)
import os
import glob

#CONSTANT
TEST_BUCKET_ID = 'dbk-sre-streamingapi-1575-us-test-data'
LOCAL_PATH = 'data_observer'

@pytest.fixture
def storage_service_client() -> storage.Client:
    """
    This function return storage service client
    :return: gcs storage service client
    """
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(GCS_SERVICE)
    return client


@pytest.fixture(autouse=True)
def setup_teardown():
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(GCS_SERVICE)
    bucket = client.bucket(TEST_BUCKET_ID)
    def copy_files(path):
        for local_file in glob.glob(path + '/**'):
            if not os.path.isfile(local_file):
                bucket_blob = bucket.blob(local_file + '/')
                bucket_blob.upload_from_string('', content_type='application/x-www-form-urlencoded;charset=UTF-8')
                copy_files(local_file)
            else:
                bucket_blob = bucket.blob(local_file)
                bucket_blob.upload_from_filename(local_file)
    copy_files(LOCAL_PATH)
    yield
    blobs = bucket.list_blobs(prefix=LOCAL_PATH)
    for blob in blobs:
        blob.delete()

@pytest.mark.parametrize('test_case', test_cases['positive_test_cases'])
def test_positive(storage_service_client, test_case):
    output = test_case['output']
    config = test_case['config']
    args = Namespace(**config)
    FAILURE_LOGGER_DICT["MISSING_FILES"](args, storage_service_client).execute()
    result_df = get_failed_logs(config['VENDOR_BUCKETS_INFO'][0]['vendor_name'])
    if result_df['table'].to_list().sort() == output['failure_log_table_names'].sort() and result_df['file_date'].to_list().sort() == output['failure_log_date'].sort():
        pass
    else:
        raise ValueError(f'Validation failed!')


@pytest.mark.parametrize('test_case', test_cases['exception_test_cases'])
def test_exception(storage_service_client, test_case):
    exception = test_case['exception']
    config = test_case['config']
    args = Namespace(**config)
    with pytest.raises(exception):
        FAILURE_LOGGER_DICT["MISSING_FILES"](args, storage_service_client).execute()
