from abc import ABC, abstractmethod


class BaseTransformer(ABC):
    def __init__(self, post_process_config, dataframe):
        """
        Initializes the data_transformer with post_process_config.

        Args:
        - post_process_config: A JSON string containing transform config information.
        - dataframe: A pandas DataFrame that will be transformed.
        """
        self.transform_config = post_process_config
        self.dataframe = dataframe

    @abstractmethod
    def transform(self):
        """
        Transforms the data based on the transformation rules.
        """
        pass

    @staticmethod
    @abstractmethod
    def get_name():
        """
        Returns the name of the data_transformer.
        """
        pass
