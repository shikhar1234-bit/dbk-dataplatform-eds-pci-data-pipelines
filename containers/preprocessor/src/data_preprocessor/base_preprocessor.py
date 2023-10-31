from abc import ABC, abstractmethod


class BasePreprocessor(ABC):
    def __init__(self, preprocess_config, files_list):
        """
        Initializes the data_preprocessor with preprocess_config.

        Args:
        - preprocess_config: A JSON string containing preprocess config information.
        - filename_list: List of File objects
        """
        self.preprocess_config = preprocess_config
        self.files_list = files_list

    @abstractmethod
    def preprocess(self):
        """
        Preprocess the data based on the preprocessing rules.
        """
        pass

    @staticmethod
    @abstractmethod
    def get_name():
        """
        Returns the name of the data_preprocessor.
        """
        pass
