import json
import argparse
import sys
from data_transformer.transform_data_manager import TransformDataManager
from commons.logger import logger
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, CLOUD_LOGGING_SERVICE
import time
import traceback

CLOUD_LOGGER_NAME = "midas-cloud-logging"
PROCESSING_STATE = "DATA_POSTPROCESSOR"

log = logger.get_logger(__name__)


def arg_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file_location", default="CLOUD_STORAGE", action="store", required=True)
    parser.add_argument("--input_bucket", action="store", required=True)
    parser.add_argument("--input_file_path", action="store", required=True)
    parser.add_argument("--output_bucket", action="store", required=True)
    parser.add_argument("--output_file_path", action="store", required=True)
    parser.add_argument("--post_process_config", action="store", type=json.loads, required=False, default=None)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=False, default=None)

    return parser.parse_args()


def main() -> None:
    start_time = time.time()
    args = vars(arg_parser())
    gcp_credential_manager = GCPCredentialManager()
    cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                          PROCESSING_STATE, args.get("LOGGING_CONFIG"))
    try:
        transform_data_manager = TransformDataManager(args)
        transform_data_manager.execute()
        if args.get("LOGGING_CONFIG") is not None:
            cloud_logger.log_success(time.time() - start_time)
        sys.exit(0)
    except Exception as ex:
        if args.get("LOGGING_CONFIG") is not None:
            error_message = f"File gs://{args.get('input_bucket')}/{args.get('input_file_path')} couldn't be processed - {ex}"
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Error in data transformation %s", ex, exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
