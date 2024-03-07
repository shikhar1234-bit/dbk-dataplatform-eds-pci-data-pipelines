from cloud_dlp.baseclass import CloudDlp
from typing import Dict
from argparse import Namespace
from google.cloud import dlp_v2
from commons.logger import logger
from app_config import DATASET
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE
from commons.cloud.google.gcp_bigquery_manager import GCPBigqueryManager
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
import time
log = logger.get_logger(__name__)
FILE_FORMAT = 'NEWLINE_DELIMITED_JSON'


class Inspect(CloudDlp):
    """
    Class for Inspect service
    """

    def __init__(self, table_name: str, args: Namespace, bigquery_manager: GCPBigqueryManager):
        super().__init__(table_name, args)
        self.bigquery_manager = bigquery_manager
        gcp_credentialmanager = GCPCredentialManager()
        client = gcp_credentialmanager.connect(GCS_SERVICE)
        self.storage_manager = GCPStorageManager(client)

    def get_inspect_config(self) -> Dict:
        """
        This function generates inspect_config
        """
        inspect_job_config = {
            'storage_config': {
                "big_query_options": {
                    "table_reference": {
                        "project_id": self.args.PROJECT_NAME,
                        "dataset_id": DATASET,
                        "table_id": self.table_name,
                    }
                }
            },
            'inspect_config': {
                'info_types': self.args.CLOUDDLP_CONFIG['info_types'],
                'include_quote': True,
                "min_likelihood": dlp_v2.Likelihood.POSSIBLE
            },
            'actions': [
                {
                    'save_findings': {
                        'output_config': {
                            'table': {
                                "project_id": self.args.PROJECT_NAME,
                                "dataset_id": DATASET
                            }
                        }
                    },
                },
            ]
        }
        return inspect_job_config

    def delete_bigquery_responsetable(self, clouddlp_response_table):
        """
        This function deletes temporary bigquery table
        :param clouddlp_response_table: temporary response table name
        :return:
        """
        self.bigquery_manager.delete_bq_table(self.args.PROJECT_NAME, DATASET, clouddlp_response_table, True)

    def write_out_to_gcs(self, clouddlp_response_table: str) -> str | None:
        """
        This function writes clouddlp inspect response to gcs
        :param clouddlp_response_table: response table name
        :return: gcs uri
        """
        df = self.bigquery_manager.read_full_table(self.args.PROJECT_NAME, DATASET, clouddlp_response_table)
        log.info("response dataframe shape %s", df.shape)
        if df.shape[0] == 0:
            return None
        response_file_name = f'{clouddlp_response_table}.json'
        response_cloud_path = f"{'/'.join(self.args.TARGET_FILE_PATH.split('/')[:-1])}/{response_file_name}"
        response_uri = f'gs://{self.args.CLOUDDLP_CONFIG["response_bucket_name"].format(GCP_PROJECT_ID=self.args.PROJECT_NAME)}/{response_cloud_path}'
        self.bigquery_manager.export_to_gcs(self.args.PROJECT_NAME, DATASET, clouddlp_response_table, response_uri,
                                            FILE_FORMAT)
        return response_uri

    def process(self):
        """
        This function performs inspect functionality using cloud dlp library
        """
        dlp_client = dlp_v2.DlpServiceClient()
        inspect_config = self.get_inspect_config()
        parent = f'projects/{self.args.PROJECT_NAME}'
        log.info('clouddlp inspect config %s parent %s', inspect_config, parent)
        response = dlp_client.create_dlp_job(
            request={"parent": parent, "inspect_job": inspect_config}
        )
        clouddlp_response_table = response.inspect_details.requested_options.job_config.actions[
            0].save_findings.output_config.table.table_id
        log.info('clouddlp response table name %s', clouddlp_response_table)
        while(response.state != dlp_v2.types.DlpJob.JobState.DONE and response.state != dlp_v2.types.DlpJob.JobState.FAILED):
            response = dlp_client.get_dlp_job(request={"name": response.name})
        else:
            if response.state == dlp_v2.types.DlpJob.JobState.FAILED:
                time.sleep(60)
                raise Exception(f'cloud dlp job {response.name} failed!')
            elif response.state == dlp_v2.types.DlpJob.JobState.DONE:
                time.sleep(60)
                log.info('clouddlp job %s is successful', response.name)
        response_uri = self.write_out_to_gcs(clouddlp_response_table)
        self.delete_bigquery_responsetable(clouddlp_response_table)
        return response_uri