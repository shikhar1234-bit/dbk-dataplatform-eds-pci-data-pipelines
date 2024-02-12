from abc import ABC, abstractmethod
from typing import List, Any, Dict
from commons.cloud.google.gcp_cloud_logging_manager import GCPCloudLoggingManager
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, CLOUD_LOGGING_SERVICE
from commons.logger import logger
import traceback
from google.api_core import page_iterator

log = logger.get_logger(__name__)

# CONSTANTS
PROCESSING_STATE = "DATA_INGESTION"
CLOUD_LOGGER_NAME = "midas-cloud-logging"


class FailureLogger(ABC):
    """
    abstract class for failure logger
    """

    def __init__(self, args, storage_client):
        """
        Initializes arguments
        :param args: passed args
        :param storage_client: storage service client
        """
        self.args = args
        self.storage_client = storage_client

    def generate_logging_config(self, vendor_bucket_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        This function generates logging config
        :param vendor_bucket_info: info of vendor bucket
        :return: logging config
        """
        return {
            "component": "MIDAS_GENERIC_PIPELINE",
            "datasource_name": vendor_bucket_info['vendor_name'],
            "details": {
                "file_date": self.args.DATE,
                "file_hour": "",
                "table_name": ""  # need to be populated in runtime
            },
            "file_path": "",
            "vendor_name": vendor_bucket_info['vendor_name'],
            "vendor_type": vendor_bucket_info['vendor_type'],
            "workflow_identifier": ""
        }

    @abstractmethod
    def execute(self) -> str:
        pass


class MissingFiles(FailureLogger):
    """
    class for missing_files failure logger
    """

    def __init__(self, args, storage_client):
        super().__init__(args, storage_client)

    def get_bucket_datasources(self, bucket: str, prefix: str, delimiter: str) -> List[str]:
        """
        This function is used to list datasources in a vendor bucket
        :param bucket: name of the bucket
        :param prefix: prefix of files
        :param delimiter: directory delimiter
        :return: list of datasources in a bucket
        """

        def _item_to_value(itr, item):
            return item

        extra_params = {
            "projection": "noAcl",
            "prefix": prefix,
            "delimiter": delimiter
        }
        iterator = page_iterator.HTTPIterator(
            client=self.storage_client,
            api_request=self.storage_client._connection.api_request,
            path=f'/b/{bucket}/o',
            items_key='prefixes',
            item_to_value=_item_to_value,
            extra_params=extra_params,
        )
        return [x for x in iterator]

    def check_subdirectories(self, blobs: List[str], prefix: str):
        """
        This function is used to check subdirectory is present in list of blobs
        :param blobs: list of blobs
        :param prefix: prefix
        """
        for blob in blobs:
            if len(blob.removeprefix(prefix).split('/')) > 1:
                raise ValueError(f'{blob} is a subdirectory!')

    def get_datasource_blobs_by_date_hour(self, datasource: str, vendor_bucket_info: Dict[str, Any]) -> List[
                                                                                                            str] | \
                                                                                                        Dict[str, Any]:
        """
        This function is used to list blobs in a datasource in a vendor bucket based on date
        :param datasource: name of the datasource in bucket
        :param vendor_bucket_info: info of vendor bucket
        :return: list of blobs in a datasource
        """
        prefix = f'{datasource}{self.args.DATE}/'
        if datasource.removeprefix(vendor_bucket_info['prefix'])[:-1] in vendor_bucket_info.get("hourly_datasources",
                                                                                                []):
            filtered_blobs = {}
            for i in vendor_bucket_info['hours']:
                blobs_hour = self.storage_client.list_blobs(vendor_bucket_info['name'],
                                                            prefix=f'{prefix}{i}/')
                filtered_blobs[i] = [x.name for x in blobs_hour if x != f'{prefix}{i}/']
                self.check_subdirectories(filtered_blobs[i], f'{prefix}{i}/')
            return filtered_blobs
        else:
            filtered_blobs = [x.name for x in self.storage_client.list_blobs(vendor_bucket_info['name'], prefix=prefix)
                              if x != prefix]
            self.check_subdirectories(filtered_blobs, prefix)
            return filtered_blobs

    def raise_failure_msg(self, vendor_bucket_info: Dict[str, Any], table_name: str, hours: List[str] = None):
        """
        This function is used to log failure message
        :param vendor_bucket_info: info of vendor bucket
        :param table_name: name of the table
        :param hours: day hours
        """
        gcp_credential_manager = GCPCredentialManager()
        error_message = f"File for date - {self.args.DATE} hours - {hours} entity - {table_name} is missing!" if hours else f"File for date - {self.args.DATE} entity - {table_name} is missing!"
        logging_config = self.generate_logging_config(vendor_bucket_info)
        logging_config['details']['table_name'] = table_name
        logging_config['details']['file_hour'] = hours
        cloud_logger = GCPCloudLoggingManager(gcp_credential_manager.connect(CLOUD_LOGGING_SERVICE),
                                              CLOUD_LOGGER_NAME, PROCESSING_STATE, logging_config)
        # cloud_logger.log_failure(0, error_message, traceback.format_exc())

    def execute(self):
        """
        This function is used to execute missing_files failure logger
        """
        for vendor_bucket_info in self.args.VENDOR_BUCKETS_INFO:
            vendor_bucket_info['name'] = vendor_bucket_info['name'].format(PROJECT_ID=self.args.PROJECT_NAME)
            datasources = self.get_bucket_datasources(vendor_bucket_info['name'], vendor_bucket_info['prefix'],
                                                      vendor_bucket_info['delimiter'])
            log.info('list of datasources available in the bucket %s', datasources)
            for datasource in datasources:
                filtered_blobs = self.get_datasource_blobs_by_date_hour(datasource, vendor_bucket_info)
                log.info('list of blobs available in the datasource %s for a particular date %s : %s', datasource,
                         self.args.DATE, filtered_blobs)
                if len(filtered_blobs) == 0 and isinstance(filtered_blobs, List):
                    self.raise_failure_msg(vendor_bucket_info,
                                           datasource.removeprefix(vendor_bucket_info['prefix'])[:-1])
                if isinstance(filtered_blobs, Dict):
                    hours = []
                    for i, val in filtered_blobs.items():
                        if len(val) == 0:
                            hours.append(i)
                    self.raise_failure_msg(vendor_bucket_info,
                                           datasource.removeprefix(vendor_bucket_info['prefix'])[:-1], hours)

    @staticmethod
    def get_name() -> str:
        """
        This function returns overwrite
        :return: string
        """
        return 'MISSING_FILES'
