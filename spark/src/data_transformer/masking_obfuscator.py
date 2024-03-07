from typing import Any
from jsonschema import validate
from data_transformer.mask_column_config_schema import masking_columns_schema
from data_transformer.base_obfuscator import BaseObfuscator
from commons.logger import logger
from pyspark.sql.functions import lit, udf
from pyspark.sql.types import StringType

log = logger.get_logger(__name__)


class MaskingColumnsObfuscator(BaseObfuscator):
    def __init__(self, obfuscate_config, dataframe):
        """
        This is the class for mask columns for data security
        Attributes:
        :param obfuscate_config
        :param dataframe
            transform_config: a dictionary containing column name, it's value and datatype
            Example -
                "obfuscate_columns":[
                    {
                        'column_name': 'email',
                        'type': 'MASKING',
                        'details':{
                            "unmasked_characters_from_start_length" : 4,
                            "unmasked_characters_from_end_length" : 4,
                            "masking_character" : "*"
                        }
                    }
                ]
            dataframe: dataframe object
        """

        super().__init__(obfuscate_config, dataframe)

    def __validate_config(self, config_obj, schema_obj) -> None:
        """
            validates config with the predefined config schema
            Parameters:
            config_obj (dict): source config dictionary, which includes all necessary information for downloading source
                file, transforming it and loading to output source
            config_schema_obj (dict): predefined config schema dictionary
        """
        log.info("Validating config data %s with config_schema %s", config_obj, schema_obj)
        validate(instance=config_obj, schema=schema_obj)

    def obfuscate(self) -> Any:
        """
            This is the entrypoint for this class. It does the transformation
            Returns: a dataframe object after transformation
        """
        log.info("obfuscate columns")
        self.__validate_config(self.obfuscate_config, masking_columns_schema)
        self.__obfuscate_columns(self.obfuscate_config)
        return self.dataframe

    @staticmethod
    def get_name() -> str:
        return 'MASKING'

    def __obfuscate_columns(self, obfuscate_config) -> None:
        """
        Obfuscate columns to input dataframe

        Returns: a dataframe object with added static columns
        """
        column_name = obfuscate_config['column_name']
        details = obfuscate_config['details']
        self.__obfuscate_column_in_dataframe(column_name, details)
        log.info('obfuscating column successful')

    @staticmethod
    @udf(returnType=StringType())
    def mask_columns(column, unmasked_characters_from_start_length, unmasked_characters_from_end_length,
                     masking_character):
        if not isinstance(column, str):
            return None
        remaining_char_length = len(column) - (unmasked_characters_from_start_length +
                                               unmasked_characters_from_end_length)
        masked_string = remaining_char_length * masking_character

        return column[0: unmasked_characters_from_start_length] + masked_string + \
               column[-unmasked_characters_from_end_length:]

    def __obfuscate_column_in_dataframe(self, col_name, details) -> None:
        """
        Obfuscate a column in the dataframe
        Parameters:
            col_name: column which needs to be masked
            details: masking details like which character to mask and which to exclude e.g - unmask first 4 characters
        """
        unmasked_characters_from_start_length = details.get("unmasked_characters_from_start_length", 0)
        unmasked_characters_from_end_length = details.get("unmasked_characters_from_end_length", 0)
        masking_character = details.get("masking_character", "*")
        self.dataframe = self.dataframe.withColumn(col_name, self.mask_columns(col_name,
                                                                               lit(unmasked_characters_from_start_length),
                                                                               lit(unmasked_characters_from_end_length),
                                                                               lit(masking_character)))
