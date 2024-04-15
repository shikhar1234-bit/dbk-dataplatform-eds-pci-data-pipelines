from argparse import Namespace
from abc import ABC, abstractmethod


class CloudDlp(ABC):
    """
    Base class for CloudDlp services
    """

    def __init__(self, table_name: str, args: Namespace):
        self.table_name = table_name
        self.args = args

    @abstractmethod
    def process(self):
        pass
