from typing import List, Any
from jsonschema import validate
from data_transformer.copy_column_config_schema import copy_columns_schema
from data_transformer.base_transformer import BaseTransformer
from commons.logger import logger

log = logger.get_logger(__name__)


class CopyColumnsTransformer(BaseTransformer):
    def __init__(self, post_process_config, dataframe):
        """
        This is the class for copying existing column data to a new column in a dataframe
        Attributes:
        :param post_process_config
        :param dataframe
            post_process_config: a dictionary containing column name, it's value and datatype
            Example -
                "copy_columns": [
                    {
                        "column_name": "taxid_hashed",
                        "reference_column_name": "taxid"
                    }
                ]
            dataframe: dataframe object
        """
        super().__init__(post_process_config, dataframe)

    def validate_config(self, config_obj, schema_obj) -> None:
        """
            validates config with the predefined config schema
            Parameters:
            config_obj (dict): source config dictionary, which includes all necessary information for downloading source
                file, transforming it and loading to output source
            config_schema_obj (dict): predefined config schema dictionary
        """
        log.info("Validating config data %s with config_schema %s", config_obj, schema_obj)
        validate(instance=config_obj, schema=schema_obj)

    def parse_config(self) -> List:
        """
        parse copy column list
        :return: List of columns that need to be added in dataframe
        """
        return self.transform_config

    def transform(self) -> Any:
        """
            This is the entrypoint for this class. It does the transformation
            Returns: a dataframe object after transformation
        """
        log.info("copy columns data_transformer")
        self.validate_config(self.transform_config, copy_columns_schema)
        cols_to_add = self.parse_config()
        log.debug("before transformation dataframe columns - %s", self.dataframe.columns)
        self.copy_columns(cols_to_add)
        log.debug("after transformation dataframe - %s", self.dataframe.columns)
        return self.dataframe

    @staticmethod
    def get_name() -> str:
        return 'copy_columns'

    def copy_columns(self, cols_to_add) -> None:
        """
        Add new columns to input dataframe

        Returns: a dataframe object with copied columns
        """
        for col_data in cols_to_add:
            column_name = col_data['column_name']
            reference_column_name = col_data['reference_column_name']
            log.info("Copying column : %s as : %s ", reference_column_name, column_name)
            self.add_column_with_existing_data(column_name, reference_column_name)

    def add_column_with_existing_data(self, col_name, reference_column_name) -> None:
        """
        Adds a column to the dataframe from an existing column
        Parameters:
            col_name: column which needs to be added
            reference_column_name: column name to copy from
        Returns:
            a dataframe object with copied columns
        """
        if reference_column_name not in self.dataframe.columns:
            raise ValueError(f'column {reference_column_name} is not present in dataframe')
        if col_name in self.dataframe.columns:
            raise ValueError(f'column {col_name} is already present in dataframe')
        if col_name not in self.dataframe.columns:
            self.dataframe = self.dataframe.withColumn(col_name, self.dataframe[reference_column_name])