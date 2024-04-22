import json
import argparse
import sys
import time
import traceback
from data_downloader.download_manager import DownloadDataManager
from commons.logger import logger
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, CLOUD_LOGGING_SERVICE

CLOUD_LOGGER_NAME = "pci-cloud-logging"
PROCESSING_STATE = "DATA_DOWNLOADER"

log = logger.get_logger(__name__)


def arg_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output_bucket", action="store", required=True)
    parser.add_argument("--output_folder_path", action="store", required=True)
    parser.add_argument("--source", action="store", required=True)
    parser.add_argument("--project_id", action="store", required=True)
    parser.add_argument("--details", action="store", type=json.loads, required=True)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=False, default=None)
    return parser.parse_args()


def main() -> None:
    args = vars(arg_parser())
    start_time = time.time()
    gcp_credential_manager = GCPCredentialManager()
    cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                          PROCESSING_STATE, args['LOGGING_CONFIG'])
    try:
        download_data_manager = DownloadDataManager(args)
        download_data_manager.execute()
        if args['LOGGING_CONFIG'] is not None:
            cloud_logger.log_success(time.time() - start_time)
        sys.exit(0)
    except Exception as ex:
        if args['LOGGING_CONFIG'] is not None:
            error_message = f"File couldn't be downloaded from sftp server - {ex}"
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Error in data downloading %s", ex, exc_info=True)
        sys.exit(1)



if __name__ == '__main__':
    main()
