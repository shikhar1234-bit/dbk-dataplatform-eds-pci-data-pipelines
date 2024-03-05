from google.cloud.logging import Client
from typing import Any, Dict, Optional


class GCPCloudLoggingManager:
    """
    A class to manage google cloud logging

    :ivar client: Logging client object
    :ivar logger_name: cloud logger name
    :ivar cloud_logger: cloud logger object
    :ivar processing_state: file processing stage
    :ivar logging_config: logging configuration
    """

    def __init__(self, client: Client, logger_name: str, processing_state: str, logging_config: Dict[str, Any]) -> None:
        """
        Constructor to initialize the GCPCloudLoggingManager class

        :param client: Logging client object
        :param logger_name: cloud logger name
        :param processing_state: file processing stage
        :param logging_config: logging configuration
        :return:
        """
        self.client = client
        self.logger_name = logger_name
        self.cloud_logger = self.client.logger(self.logger_name)
        self.processing_state = processing_state
        self.logging_config = logging_config

    def log_success(self, time_elapsed: float, number_of_rows_inserted: Optional[int] = None) -> None:
        """
        Logs success on cloud logger.

        :param time_elapsed: time taken by task to complete
        :param number_of_rows_inserted: number of row inserted to bigquery
        """
        self.cloud_logger.log_struct(
            {
                "workflow_identifier": self.logging_config.get("workflow_identifier"),
                "status": "SUCCESS",
                "vendor_name": self.logging_config.get("vendor_name"),
                "vendor_type": self.logging_config.get("vendor_type"),
                "component": self.logging_config.get("component"),
                "processing_state": self.processing_state,
                "datasource_name": self.logging_config.get("datasource_name"),
                "file_path": self.logging_config.get("file_path"),
                "time_taken_in_seconds": time_elapsed,
                "details": {
                    "file_size": self.logging_config.get("details").get("file_size"),
                    "file_created_timestamp": self.logging_config.get("details").get("file_created_timestamp"),
                    "records_upserted_in_table": number_of_rows_inserted,
                    "table_name": self.logging_config.get("details").get("table_name"),
                    "file_date": self.logging_config.get("details").get("file_date")
                },
                "error": {
                    "message": None,
                    "stacktrace": None,
                    "code": None
                }
            }
        )

    def log_failure(self, time_elapsed: float, error_message: str, stack_trace: str,
                    error_code: Optional[str] = None, status: Optional[str] = 'FAILURE') -> None:
        """
        Logs failure on cloud logger.

        :param time_elapsed: time taken by task
        :param error_message: error message to be logged
        :param stack_trace: stack trace of the issue
        :param error_code: error code if any
        :return:
        """
        self.cloud_logger.log_struct(
            {
                "workflow_identifier": self.logging_config.get("workflow_identifier"),
                "status": status,
                "vendor_name": self.logging_config.get("vendor_name"),
                "vendor_type": self.logging_config.get("vendor_type"),
                "component": self.logging_config.get("component"),
                "processing_state": self.processing_state,
                "datasource_name": self.logging_config.get("datasource_name"),
                "file_path": self.logging_config.get("file_path"),
                "time_taken_in_seconds": time_elapsed,
                "details": {
                    "file_size": self.logging_config.get("details").get("file_size"),
                    "file_created_timestamp": self.logging_config.get("details").get("file_created_timestamp"),
                    "records_upserted_in_table": None,
                    "table_name": self.logging_config.get("details").get("table_name"),
                    "file_date": self.logging_config.get("details").get("file_date")
                },
                "error": {
                    "message": error_message,
                    "stacktrace": stack_trace,
                    "code": error_code
                }
            }
        )