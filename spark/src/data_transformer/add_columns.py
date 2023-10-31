from typing import List, Any
from jsonschema import validate
from data_transformer.add_column_config_schema import add_columns_schema
from data_transformer.base_transformer import BaseTransformer
from commons.logger import logger
from pyspark.sql.functions import col, to_date, to_timestamp
from pyspark.sql.functions import lit

log = logger.get_logger(__name__)


class AddColumnsTransformer(BaseTransformer):
    def __init__(self, post_process_config, dataframe):
        """
        This is the class for adding static columns to a dataframe
        Attributes:
        :param post_process_config
        :param dataframe
            post_process_config: a dictionary containing column name, it's value and datatype
            Example -
                "add_columns":[
                        {
                            'column_name': 'load_date',
                            'column_type': 'date',
                            'column_value': 'some_value',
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
        parse add column list
        :return: List of columns that need to be added in dataframe
        """
        return self.transform_config

    def transform(self) -> Any:
        """
            This is the entrypoint for this class. It does the transformation
            Returns: a dataframe object after transformation
        """
        log.info("add columns data_transformer")
        self.validate_config(self.transform_config, add_columns_schema)
        col_to_add = self.parse_config()
        log.debug("before transformation dataframe columns - %s", self.dataframe.columns)
        self.add_columns(col_to_add)
        log.debug("after transformation dataframe - %s", self.dataframe.columns)
        return self.dataframe

    @staticmethod
    def get_name() -> str:
        return 'add_columns'

    def add_columns(self, col_to_add) -> None:
        """
        Add static columns to input dataframe

        Returns: a dataframe object with added static columns
        """
        for col_data in col_to_add:
            column_name = col_data['column_name']
            column_value = col_data['column_value']
            column_type = col_data['column_type']
            data_format = col_data.get('format', None)
            log.info("Adding column : %s of type : %s and value: %s", column_name, column_type,
                     column_value)
            self.add_column_to_dataframe(column_name, column_type, column_value, data_format)

    def add_column_to_dataframe(self, col_name, col_type, col_value, format) -> None:
        """
        Adds a column to the dataframe
        Parameters:
            col_name: column which needs to be added
            col_type: column data type
            col_value: column value
            format: date or timestamp format
        Returns:
            a dataframe object with added static columns
        """

        if col_name not in self.dataframe.columns:
            self.dataframe = self.dataframe.withColumn(col_name, lit(col_value))
            self.cast_col_value(col_type, col_name, format)
        else:
            raise ValueError(f'column {col_name} is already present in dataframe')

    def cast_col_value(self, col_type, col_name, format):
        """
        this function cast column value to their corresponding data type
        :param col_type: column data type
        :param col_name: column name
        :param format : column format
        """
        match col_type:
            case "date":
                self.dataframe = self.dataframe.withColumn(col_name, to_date(col_name, format))
            case "timestamp":
                self.dataframe = self.dataframe.withColumn(col_name, to_timestamp(col_name))
            case "str":
                self.dataframe = self.dataframe.withColumn(col_name, col(col_name).cast('string'))
            case default:
                self.dataframe = self.dataframe.withColumn(col_name, col(col_name).cast(col_type))
