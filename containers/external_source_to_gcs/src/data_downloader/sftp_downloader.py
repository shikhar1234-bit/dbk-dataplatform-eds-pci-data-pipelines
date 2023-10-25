import fnmatch
import os.path
import paramiko
from google.cloud import secretmanager
from io import StringIO
from data_downloader.base_downloader import BaseDownloader
from commons.logger import logger

log = logger.get_logger(__name__)


class SFTPDownloader(BaseDownloader):
    PRIVATE_KEY_AUTHENTICATION = 'PRIVATE_KEY_AUTHENTICATION'
    BASIC_AUTHENTICATION = 'BASIC_AUTHENTICATION'

    def __init__(self, project_id, details):
        self.source_dir = details['source_dir']
        self.file_name = details['file_name']
        self.project_id = project_id
        self.auth_strategy = details['authentication_strategy']
        self.auth_details = details['authentication_details']

    def download(self):
        sftp_client = None
        hostname = self.auth_details['hostname']
        username = self.auth_details['username']
        port = int(self.auth_details['port'])
        secret = self.auth_details['secret']
        match self.auth_strategy:
            case SFTPDownloader.PRIVATE_KEY_AUTHENTICATION:
                sftp_client = self.__open_connection_using_key(hostname, port, username, secret)
            case SFTPDownloader.BASIC_AUTHENTICATION:
                sftp_client = self.__open_connection_using_password(hostname, port, username, secret)
            case default:
                log.error("Authentication process not supported")
        remote_file_name = self.__get_remote_file_name(sftp_client)
        log.info("remote file name %s",remote_file_name)
        remote_path = os.path.join(self.source_dir, remote_file_name)
        local_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), remote_file_name)
        sftp_client.get(remote_path, local_path)
        log.info('Downloaded file %s at path %s', remote_file_name, local_path)
        self.__close_connection(sftp_client)
        return local_path, remote_file_name

    def __get_remote_file_name(self, sftp_client):
        for file in sftp_client.listdir(self.source_dir):
            if fnmatch.fnmatch(file, self.file_name):
                log.info("file name %s", file)
                return file

    def __open_connection_using_key(self, hostname, port, username, secret):
        private_key = StringIO(self.__get_secret_value(secret))
        rsa_key = paramiko.RSAKey.from_private_key(private_key)
        ssh_client = paramiko.SSHClient()
        ssh_client.load_system_host_keys()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        log.info("Trying to establishing connection")
        log.info("Authenticating using ssh key")
        ssh_client.connect(hostname=hostname, username=username, port=port, pkey=rsa_key, timeout=600)
        sftp_client = ssh_client.open_sftp()
        log.info("Connection established")
        return sftp_client

    def __open_connection_using_password(self, hostname, port, username, secret):
        password = self.__get_secret_value(secret)
        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        log.info("Trying to establishing connection")
        log.info("Authenticating using password")
        ssh_client.connect(hostname=hostname, port=port, username=username, password=password, timeout=600)
        sftp_client = ssh_client.open_sftp()
        log.info("Connection established")
        return sftp_client

    def __get_secret_value(self, secret):

        secret_id = secret['secret_key']
        version_id = secret['version_id']
        client = secretmanager.SecretManagerServiceClient()
        key_name = f"projects/{self.project_id}/secrets/{secret_id}/versions/{version_id}"
        response = client.access_secret_version(name=key_name)
        return response.payload.data.decode('UTF-8')

    def __close_connection(self, sftp_client):
        sftp_client.close()
        log.info("Connection closed")

    @staticmethod
    def get_name():
        return "SFTP"
