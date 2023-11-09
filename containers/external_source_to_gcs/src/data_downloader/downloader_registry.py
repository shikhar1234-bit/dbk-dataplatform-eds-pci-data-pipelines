from data_downloader.sftp_downloader import SFTPDownloader
from commons.logger import logger
from typing import Any
log = logger.get_logger(__name__)


class DownloaderRegistry:
    def __init__(self):
        self.registry = {
            SFTPDownloader.get_name(): SFTPDownloader
        }

    def get_downloader(self, name) -> Any:
        """
        :param name: name of downloader
        :return: type of downloader
        """
        downloader = self.registry.get(name)
        if downloader is None:
            raise ValueError(f"{name} data downloader is not defined")
        log.info("returning data downloader %s", name)
        return downloader
