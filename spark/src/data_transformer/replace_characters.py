from typing import List, Any, Dict
from jsonschema import validate
from data_transformer.replace_characters_config_schema import replace_characters_schema
from data_transformer.base_transformer import BaseTransformer
from commons.logger import logger
from pyspark.sql.functions import regexp_replace,trim

log = logger.get_logger(__name__)


class ReplaceCharactersTransformer(BaseTransformer):
    def __init__(self, post_process_config, dataframe):
        """
        This is the class for removing or replacing unwanted characters from any column.
        Attributes:
        :param post_process_config
        :param dataframe
            post_process_config: a dictionary containing column name, character to replace(original character) and 
            character to replace with(replace character)
            Example -
                "replace_characters":[
                        {
                            'column_name': 'load_date',
                            replace_config:[
                                {
                                    'actual_char': 'some_value',
                                    'replace_char': 'some_value',(Optional, default will be replaced with empty)
                                }
                            ]
                        }
                    ]
            dataframe: dataframe object
        """
        super().__init__(post_process_config, dataframe)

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

    def __parse_config(self) -> List:
        """
        parse REPLACE CHARACTERS column list
        :return: List of columns that need to be added in dataframe
        """
        return self.transform_config

    def transform(self) -> Any:
        """
            This is the entrypoint for this class. It does the transformation
            Returns: a dataframe object after transformation
        """
        log.info("replace characters data_transformer")
        self.__validate_config(self.transform_config, replace_characters_schema)
        col_to_replace_char = self.__parse_config()
        self.__replace_characters(col_to_replace_char)
        return self.dataframe

    @staticmethod
    def get_name() -> str:
        return 'replace_characters'

    def __replace_characters(self, col_to_replace_char: List) -> None:
        """
         remove or replace unwanted characters from any column.
        Returns: a dataframe object with added static columns
        """
        for col_data in col_to_replace_char:
            column_name = col_data['column_name']
            replace_config = col_data['replace_config']
            self.__replace_char_from_column(column_name, replace_config)

    def __replace_char_from_column(self, col_name: str, replace_config: List[Dict[str, str]]) -> None:
        """
        replace unwanted characters from any column to the dataframe
        Parameters:
            col_name: column name
            replace_config: dict of actual char and replace char

        Returns:
            a dataframe object with replace character from given columns
        """

        if col_name in self.dataframe.columns:
            for config in replace_config:
                actual_char = config['actual_char']
                replace_char = config.get('replace_char', '')
                log.info("replacing character : %s with char : %s from column: %s", actual_char, replace_char, col_name)
                match actual_char:
                    case 'null':
                        self.dataframe = self.dataframe.na.fill(value=replace_char, subset=[col_name])
                    case default:
                        log.info('replacing special character')
                        self.dataframe = self.dataframe.withColumn(col_name,
                                                                   trim(regexp_replace(col_name, actual_char, replace_char)))
                log.info("replaced char %s  with  %s from column %s", actual_char, replace_char, col_name)
        else:
            raise ValueError(f'column {col_name} is not present in dataframe')
