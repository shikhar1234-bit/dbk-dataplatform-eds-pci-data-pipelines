import argparse
import json
import sys
import time
import traceback

from commons.logger import logger
from data_transformer.transform_data_manager import TransformDataManager
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, CLOUD_LOGGING_SERVICE

PROCESSING_STATE = "DATA_POSTPROCESSOR"
CLOUD_LOGGER_NAME = "midas-cloud-logging"

log = logger.get_logger(__name__)


def arg_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_bucket", action="store", type=str, required=True)
    parser.add_argument("--input_file_path", action="store", type=str, required=True)
    parser.add_argument("--output_bucket", action="store", type=str, required=True)
    parser.add_argument("--output_file_path", action="store", type=str, required=True)
    parser.add_argument("--post_process_config", action="store", type=json.loads, required=True)
    parser.add_argument("--LOGGING_CONFIG", action="store", type=json.loads, required=False, default=None)
    return parser.parse_args()


def main():

    start_time = time.time()
    args = vars(arg_parser())
    log.info("Arguments received %s", args)
    gcp_credential_manager = GCPCredentialManager()
    cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE), CLOUD_LOGGER_NAME,
                                          PROCESSING_STATE, args['LOGGING_CONFIG'])
    transform_data_manager = TransformDataManager(args)
    try:
        transform_data_manager.execute()
        log.info("Spark job is successful")
        if args['LOGGING_CONFIG'] is not None:
            cloud_logger.log_success(time.time() - start_time)
        sys.exit(0)
    except Exception as ex:
        if args.get("LOGGING_CONFIG") is not None:
            error_message = f"File gs://{args.get('input_bucket')}/{args.get('input_file_path')} couldn't be " \
                            f"processed - {ex} "
            cloud_logger.log_failure(time.time() - start_time, error_message, traceback.format_exc())
        log.error("Error in data transformation %s", ex, exc_info=True)
        log.error("Spark job has failed %s", ex, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
