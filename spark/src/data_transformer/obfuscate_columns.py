from typing import Any
from data_transformer.base_transformer import BaseTransformer
from data_transformer.obfuscator_registry import ObfuscatorRegistry
from commons.logger import logger

log = logger.get_logger(__name__)


class ObfuscateColumnsTransformer(BaseTransformer):
    def __init__(self, transform_config, dataframe):
        """
        This is the class for hash columns for data security
        Attributes:
        :param transform_config
        :param dataframe
            transform_config: a dictionary containing column name, it's value and datatype
            Example -
                "Obfuscate_columns":[
                    {
                        'column_name': 'load_date',
                        'type': 'hashing',
                        'details':{
                            'algorithm': 'SHA-2',
                            'bit_length':256 (Only for SHA-2 algorithm, bit length can be 256 or 224 or 384 etc)
                        }
                     },
                    {
                        'column_name': 'email',
                        'type': 'masking',
                        'details':{
                            "unmasked_characters_from_start_length" : 4,
                            "unmasked_characters_from_end_length" : 4,
                            "masking_character" : "*"
                        }
                    }
                ]
            dataframe: dataframe object
        """

        super().__init__(transform_config, dataframe)

    def transform(self) -> Any:
        """
            This is the entrypoint for this class. It does the transformation
            Returns: a dataframe object after transformation
        """
        log.info("obfuscate columns data_transformer")
        obfuscator_registry = ObfuscatorRegistry()
        log.info(self.transform_config)
        for obfuscator in self.transform_config:
            obfuscator_type = obfuscator['type'].upper()
            obfuscator_object = obfuscator_registry.get_obfuscator(obfuscator_type)(obfuscator, self.dataframe)
            self.dataframe = obfuscator_object.obfuscate()
        return self.dataframe

    @staticmethod
    def get_name() -> str:
        return 'obfuscate_columns'
