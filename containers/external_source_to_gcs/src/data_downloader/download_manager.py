import os
from commons.logger import logger
from data_downloader.downloader_registry import DownloaderRegistry
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from typing import Dict

log = logger.get_logger(__name__)


class DownloadDataManager:
    """
    This class is used for downloading external source file, and upload it to output source(i.e google cloud)
    """

    def __init__(self, args):
        """
        Initializes config data
        Parameters:
            args : a dictionary containing arguments
        """
        self.args = args
        gcp_credential_manager = GCPCredentialManager()
        self.storage_client = gcp_credential_manager.connect(GCS_SERVICE)
        self.storage_manager = GCPStorageManager(self.storage_client)

    def execute(self) -> None:
        """
        entrypoint for download data manager which manages all operations in it
        downloads data from input source and
        uploads to the cloud storage
        """
        input_data_source = self.args['source']
        details = self.args['details']
        project_id = self.args['project_id']

        log.info('input file source - %s', input_data_source)
        local_file_path, file_name = self.__download_from_input_source(input_data_source, project_id, details)

        # ingesting data to output source
        output_bucket = self.args['output_bucket']
        output_folder_path = self.args['output_folder_path']
        output_file_path = os.path.join(output_folder_path, file_name)
        log.info('output bucket - %s', output_bucket)
        log.info('output file path - %s', output_file_path)
        self.__upload_data_to_output_source(local_file_path, output_bucket, output_file_path)

    def __download_from_input_source(self, input_data_source: str, project_id: str, details: Dict) -> str:
        """
        downloads data from input source(cloud storage/SFTP ect) into local machine
        :param input_bucket: input source bucket name
        :param input_file_path: file path name
        :return: local file path where file is downloaded
        """
        downloader_registry = DownloaderRegistry()
        downloader_obj = downloader_registry.get_downloader(input_data_source)(project_id, details)

        downloaded_file_path = downloader_obj.download()
        return downloaded_file_path

    def __upload_data_to_output_source(self, local_file_path, output_bucket, output_file_path) -> None:
        """
        uploads data to a cloud storage bucket
        :param local_file_path: local file path where file is stored
        :param output_bucket: destination output bucket name
        :param output_file_path: destination output file path
        :return: None
        """
        self.storage_manager.write(output_bucket, output_file_path, local_file_path)
        log.info("Uploaded file to GCS at %s", output_file_path)
