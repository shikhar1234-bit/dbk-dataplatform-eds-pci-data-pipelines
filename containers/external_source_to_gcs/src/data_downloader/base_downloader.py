from abc import ABC, abstractmethod


class BaseDownloader(ABC):

    @abstractmethod
    def download(self):
        """
        Downloads data from external source
        """
        pass

    @staticmethod
    @abstractmethod
    def get_name():
        """
        Returns the name of the data_transformer.
        """
        pass
