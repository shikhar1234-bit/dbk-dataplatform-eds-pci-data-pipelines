import argparse
from argparse import Namespace
import sys
import json
import os
from file import File
from typing import List
from data_preprocessor.preprocessor_registry import PreprocessorRegistry
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE, CLOUD_LOGGING_SERVICE
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from io import BytesIO
from commons.logger import logger
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
import time
import traceback

CLOUD_LOGGER_NAME = "pci-cloud-logging"
PROCESSING_STATE = "DATA_PREPROCESSOR"

log = logger.get_logger(__name__)


def arg_parser() -> Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--PROCESSING_TASKS", action="store", type=json.loads, default=None)
    parser.add_argument("--BUCKET_NAME", action="store", type=str, required=True)
    parser.add_argument("--LANDING_FILEPATH", action="store", type=str, required=True)
    parser.add_argument("--PROCESSED_FILEPATH", action="store", type=str, required=True)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=False, default=None)
    return parser.parse_args()


def read_file(file_path: str) -> List[File]:
    """
    This function reads files as BytesIO objects
    :param file_path: path of the input file
    :return: BytesIO object
    """
    files_list = []
    with open(file_path, "rb") as f:
        files_list.append(File(file_path.split('/')[-1], BytesIO(f.read())))
    return files_list


def write_file(file: File, file_path_prefix: str):
    """
    This function writes BytesIO object to specified filepath
    :param file: File object
    :param file_path_prefix: filepath prefix of output file
    """
    output_file_path = os.path.join(file_path_prefix, file.file_name)
    with open(output_file_path, "wb") as f:
        f.write(file.file_content.getvalue())
    return output_file_path


def execute_preprocessing_tasks(gcp_storage_manager: GCPStorageManager, args: Namespace):
    """
    This function executes pre processing tasks
    :param gcp_storage_manager: file manager for cloud storage
    :param args: arguments passed
    """
    landing_file_name = args.LANDING_FILEPATH.split('/')[-1]
    download_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'download')
    processed_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'processed')
    if not os.path.exists(download_path):
        os.makedirs(download_path)
    if not os.path.exists(processed_path):
        os.makedirs(processed_path)
    local_landing_download_path = os.path.join(download_path, landing_file_name)
    log.info("downloading file from %s/%s", args.BUCKET_NAME, args.LANDING_FILEPATH)
    local_landing_download_path = gcp_storage_manager.download(args.BUCKET_NAME, args.LANDING_FILEPATH,
                                                               local_landing_download_path)
    log.info('performing preprocessing tasks %s', args.PROCESSING_TASKS['tasks'])
    preprocessing_task_map = {i['task_name']: i for i in args.PROCESSING_TASKS['tasks']}
    preprocessor_registry = PreprocessorRegistry()
    log.info('input file path - %s', local_landing_download_path)
    files_list = read_file(local_landing_download_path)
    for preprocessor in preprocessing_task_map.keys():
        config = preprocessing_task_map[preprocessor]
        log.info("Transformer - %s config - %s", preprocessor, config)
        preprocessor_obj = preprocessor_registry.get_preprocessor(preprocessor)(config, files_list)
        files_list = preprocessor_obj.preprocess()
    local_landing_processed_path = write_file(files_list[0], processed_path)
    log.info("uploading file from %s to %s/%s", local_landing_processed_path, args.BUCKET_NAME, args.PROCESSED_FILEPATH)
    gcp_storage_manager.write(args.BUCKET_NAME, args.PROCESSED_FILEPATH, local_landing_processed_path)


def copy_file_to_bucket(gcp_storage_manager: GCPStorageManager, args: Namespace):
    """
    This function moves files from one bucket to another bucket in case of no preprocessing tasks
    :param gcp_storage_manager: file manager for cloud storage
    :param args: arguments passed
    """
    log.info("moving file from %s/%s to %s/%s", args.BUCKET_NAME, args.LANDING_FILEPATH,
             args.BUCKET_NAME, args.PROCESSED_FILEPATH)
    gcp_storage_manager.copy(args.BUCKET_NAME, args.LANDING_FILEPATH, args.BUCKET_NAME,
                             args.PROCESSED_FILEPATH)


def get_storage_manager() -> GCPStorageManager:
    """
    This function is used to get cloud storage manager
    :return: storage manager
    """
    gcp_credentialmanager = GCPCredentialManager()
    client = gcp_credentialmanager.connect(GCS_SERVICE)
    return GCPStorageManager(client)


def main():
    start_time = time.time()
    log.info("parsing arguments and getting storage service manager")
    args = arg_parser()
    gcp_credential_manager = GCPCredentialManager()
    cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                          PROCESSING_STATE, args.LOGGING_CONFIG)
    try:
        storage_manager = get_storage_manager()
        # dynamically switch to move data to another bucket if no processing tasks are provided
        if len(args.PROCESSING_TASKS) > 0:
            execute_preprocessing_tasks(storage_manager, args)
        else:
            copy_file_to_bucket(storage_manager, args)
        if args.LOGGING_CONFIG is not None:
            cloud_logger.log_success(time.time() - start_time)
        sys.exit(0)
    except Exception as e:
        if args.LOGGING_CONFIG is not None:
            error_message = f"File gs://{args.BUCKET_NAME}/{args.LANDING_FILEPATH} couldn't be processed - {e}"
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Error in running preprocessor", exc_info=True)
        sys.exit(1)
        


if __name__ == '__main__':
    main()
