from google.cloud import bigquery
from google.cloud import storage
from google.cloud import logging

# CONSTANTS
BIGQUERY_SERVICE = 'BIGQUERY'
GCS_SERVICE = 'GOOGLE_CLOUD_STORAGE'
CLOUD_LOGGING_SERVICE = "CLOUD_LOGGING"


class GCPCredentialManager:
    """
    Implements The credentials manager to connect to Google Cloud services using google's cloud API Function
    """

    def connect(self, service: str) -> storage.Client | bigquery.Client:
        """
        Uses google's cloud API to create a client for interfacing with requested service.

        :param service: determines type of service
        :return: google client to query GCP Services
        :exception ValueError: when service is not a legal value
        """
        service = service.upper()
        if service == GCS_SERVICE:
            return storage.Client()
        elif service == BIGQUERY_SERVICE:
            return bigquery.Client()
        elif service == CLOUD_LOGGING_SERVICE:
            return logging.Client()
        else:
            raise ValueError(f"{service} is not a valid service")
