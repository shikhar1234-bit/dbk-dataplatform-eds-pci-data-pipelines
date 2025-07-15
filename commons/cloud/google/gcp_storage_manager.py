from google.cloud.storage import Client, Blob
from commons.logger import logger
import os

from google.api_core.retry import Retry

log = logger.get_logger(__name__)


class GCPStorageManager:
    """
    A class to manage gcs operations.

    :ivar client: Storage client object
    """

    def __init__(self, client: Client) -> None:
        """
        Initializes the GCPStorageManager class.

        :param client: Storage client object
        """
        self.client: Client = client
        self.custom_retry=Retry(
            initial=2.0,  # Start with 2 seconds delay
            maximum=256.0,  # Cap retries at 256 seconds delay
            multiplier=2.0,  # Keep exponential growth
            deadline=600.0  # Allow up to 10 minutes for retries
        )

    def move(self, source_bucket_name: str, source_blob_name: str, target_bucket_name: str,
             target_blob_name: str):
        """
        This function is used to move blob from one bucket to another bucket
        :param source_bucket_name: Name of the source bucket
        :param source_blob_name: Source file path
        :param target_bucket_name: Name of the destination bucket
        :param target_blob_name: Destination file path
        """
        self.copy(source_bucket_name, source_blob_name, target_bucket_name, target_blob_name)
        self.delete(source_bucket_name, source_blob_name)
        log.info("moved blob from %s/%s to %s/%s", source_bucket_name, source_blob_name, target_bucket_name,
                 target_blob_name)

    def delete(self, bucket_name: str, blob_name: str):
        """
        This function is used to delete blob in gcs bucket
        :param bucket_name: name of the bucket
        :param blob_name: path of the blob
        """
        bucket = self.client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        blob.delete(retry=self.custom_retry)
        log.info("blob %s/%s deleted", bucket_name, blob_name)

    def copy(self, source_bucket_name: str, source_blob_name: str, target_bucket_name: str,
             target_blob_name: str) -> None:
        """
        Copy the object from source bucket to destination bucket.

        :param source_bucket_name: Name of the source bucket
        :param source_blob_name: Source file path
        :param target_bucket_name: Name of the destination bucket
        :param target_blob_name: Destination file path
        :return:
        """
        source_bucket = self.client.bucket(source_bucket_name)
        source_blob = source_bucket.blob(source_blob_name)
        target_bucket = self.client.bucket(target_bucket_name)
        log.info("Trying to copy blob %s in bucket %s to blob %s in bucket %s", source_blob_name,
                 source_bucket_name, target_blob_name, target_bucket_name)
        blob_copy = source_bucket.copy_blob(source_blob, target_bucket, target_blob_name,retry=self.custom_retry)
        log.info("Blob %s in bucket %s copied to blob %s in bucket %s", source_blob_name, source_bucket_name,
                 blob_copy.name, target_bucket_name)

    def __get_file_object(self, bucket_name: str, cloud_path: str) -> Blob:
        """
        Grabs the file blob and returns it.
        :param bucket_name: gcs bucket name
        :param cloud_path: gcs path for file to download
        :return: Blob object of the file.
        """
        log.info("Getting file %s from bucket %s", cloud_path, bucket_name)
        bucket = self.client.bucket(bucket_name)
        blob = bucket.blob(cloud_path)
        return blob

    def read(self, bucket_name: str, cloud_path: str) -> str:
        """
        Reads data from cloud storage bucket and returns it as string.

        :param bucket_name: gcs bucket name
        :param cloud_path: gcs path for file to download
        :return: A string containing file data.
        """
        file_object = self.__get_file_object(bucket_name, cloud_path)
        return file_object.download_as_string(retry=self.custom_retry).decode()

    def download(self, bucket_name: str, cloud_path: str, local_filepath: str) -> str:
        """
        Downloads file from gcs and put it into destination mention in function call return the file path.

        :param bucket_name: gcs bucket name
        :param cloud_path: gcs path for file to download
        :param local_filepath: path where file will be written
        :return: path where downloaded file will reside
        """
        log.info("Downloading file from bucket name %s and cloud path %s", bucket_name, cloud_path)
        log.info("Writing file into %s", local_filepath)
        file_object = self.__get_file_object(bucket_name, cloud_path)
        file_object.download_to_filename(local_filepath,retry=self.custom_retry)
        return local_filepath

    def download_multiple(self, bucket_name: str, cloud_path_prefix: str, local_filepath_prefix: str,
                          file_format: str = "") -> str:
        """
        Downloads file from gcs and put it into destination mentioned in function call return the file path.

        :param bucket_name: gcs bucket name
        :param cloud_path_prefix: gcs path for file to download
        :param local_filepath_prefix: path where file will be written
        :param file_format: file format 
        :return: path where downloaded file will reside
        """
        bucket = self.client.bucket(bucket_name)
        blobs = bucket.list_blobs(prefix=cloud_path_prefix) if cloud_path_prefix else bucket.list_blobs()
        for blob in blobs:
            if blob.name.endswith(file_format):
                file_name = blob.name.split('/')[-1]
                self.download(bucket_name, blob.name, os.path.join(local_filepath_prefix, file_name))
        return local_filepath_prefix

    def write(self, bucket_name, cloud_path, file_path):
        """
        Uploads file to google cloud storage bucket

        :param bucket_name: gcs bucket name
        :param cloud_path: gcs path where file will be uploaded
        :param file_path: local file path
        """
        log.info("Copying file %s to google storage %s/%s", file_path, bucket_name, cloud_path)
        bucket = self.client.bucket(bucket_name)
        blob = bucket.blob(cloud_path)
        blob.upload_from_filename(file_path, retry=self.custom_retry)
