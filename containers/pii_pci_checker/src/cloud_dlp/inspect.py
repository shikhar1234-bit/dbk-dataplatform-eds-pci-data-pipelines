from baseclass import CloudDlp
from typing import Dict
from argparse import Namespace
from google.cloud import dlp_v2
from commons.logger import logger

log = logger.get_logger(__name__)

class Inspect(CloudDlp):
    """
    Class for Inspect service
    """
    def __int__(self, table_data:dict, args: Namespace):
        super().__init__()

    @staticmethod
    def get_inspect_request(self) -> Dict:
        """
        This function generates inspect_request
        """
        inspect_config = {
            'include_quote': True
        }
        if len(self.args.INFO_TYPE_LIST) != 0:
            inspect_config['info_types'] = self.args.INFO_TYPE_LIST
        if len(self.args.CUSTOM_INFO_TYPE_LIST) != 0:
            inspect_config['custom_info_types'] = self.args.CUSTOM_INFO_TYPE_LIST
        inspect_request = {
            "parent": f'projects/{self.args.PROJECT_ID}',
            "inspect_config": inspect_config,
            "item": {'table': self.table_data}
        }
        return inspect_request

    def process(self):
        """
        This function performs inspect functionality using cloud dlp library
        """
        dlp_client = dlp_v2.DlpServiceClient()
        inspect_request = self.get_inspect_request()
        response = dlp_client.inspect_content(request=inspect_request)
        log.info('cloud dlp response - %s',response)
        return response