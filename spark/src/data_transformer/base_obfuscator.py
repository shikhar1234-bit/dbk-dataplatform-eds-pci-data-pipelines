from abc import ABC, abstractmethod


class BaseObfuscator(ABC):
    def __init__(self, obfuscate_config, dataframe):
        """
        Initializes the data_transformer with obfuscate_config.

        Args:
        - transform_config: A JSON string containing obfuscate config information.
        - dataframe: A spark DataFrame that will be transformed.
        """
        self.obfuscate_config = obfuscate_config
        self.dataframe = dataframe

    @abstractmethod
    def obfuscate(self):
        """
        obfuscation of the data based on the obfuscation config.
        """
        pass

    @staticmethod
    @abstractmethod
    def get_name():
        """
        Returns the name of the data_obfuscator.
        """
        pass
