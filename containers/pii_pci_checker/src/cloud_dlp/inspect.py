from baseclass import CloudDlp
from typing import Dict,Optional,LiteralString
from argparse import Namespace
from google.cloud import dlp_v2
from commons.logger import logger
import tempfile
from app_config import DATASET
from commons.cloud.google.gcp_bigquery_manager import GCPBigqueryManager
from commons.cloud.google.gcp_storage_manager import GCPStorageManager

log = logger.get_logger(__name__)

class Inspect(CloudDlp):
    """
    Class for Inspect service
    """
    def __int__(self, table_name:str, args: Namespace, bigquery_manager:GCPBigqueryManager):
        super().__init__()
        self.bigquery_manager = bigquery_manager
        self.storage_manager = GCPStorageManager()


    def get_inspect_config(self, clouddlp_response_table:str) -> Dict:
        """
        This function generates inspect_config
        """
        inspect_job_config = {
            'storage_config': {
                "big_query_options": {
                    "table_reference": {
                        "project_id": self.args.PROJECT_ID,
                        "dataset_id": DATASET,
                        "table_id": self.table_name,
                    }
                }
            },
            'inspect_config': {
                'info_types': self.args.CLOUDDLP_CONFIG['info_types'],
                'include_quote': True
            },
            'actions': [
                {
                    'save_findings': {
                        'output_config': {
                            'table': {
                                "project_id": self.args.PROJECT_ID,
                                "dataset_id": DATASET,
                                "table_id": clouddlp_response_table
                            }
                        }

                    },
                },
            ]
        }
        return inspect_job_config

    def write_out_to_gcs(self,clouddlp_response_table:str) -> Optional[LiteralString]:
        """
        This function writes clouddlp inspect response to gcs
        :param clouddlp_response_table: response table name
        :return: gcs uri
        """
        df = self.bigquery_manager.read_full_table(self.args.PROJECT_NAME, DATASET, clouddlp_response_table)
        if df.shape[0] == 0:
            return None
        local_temp_folder = tempfile.TemporaryDirectory()
        response_file_name = f'{clouddlp_response_table}.csv'
        response_cloud_path = f"{'/'.join(self.args.TARGET_FILE_PATH.split('/')[:-1])}/{response_file_name}"
        response_local_path = f'{local_temp_folder.name}/{response_file_name}'
        df.to_csv(response_local_path)
        self.storage_manager.write(self.args.CLOUDDLP_CONFIG['response_bucket_name'].format(GCP_PROJECT_ID=self.args.PROJECT_NAME),response_cloud_path,response_local_path)
        return f'gs://{self.args.CLOUDDLP_CONFIG["response_bucket_name"].format(GCP_PROJECT_ID=self.args.PROJECT_NAME)}/{response_cloud_path}'

    def process(self):
        """
        This function performs inspect functionality using cloud dlp library
        """
        dlp_client = dlp_v2.DlpServiceClient()
        clouddlp_response_table = self.table_name.replace('temp', 'clouddlp_stat')
        inspect_config = self.get_inspect_config(clouddlp_response_table)
        parent=f'projects/{self.args.PROJECT_ID}'
        dlp_client.create_dlp_job(
            request={"parent": parent, "inspect_job": inspect_config}
        )
        response_uri = self.write_out_to_gcs(clouddlp_response_table)
        log.info('cloud dlp response file uri - %s',response_uri)
        return response_uri