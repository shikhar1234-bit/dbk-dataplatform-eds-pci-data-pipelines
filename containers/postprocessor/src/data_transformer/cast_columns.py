from data_transformer.base_transformer import BaseTransformer
import pandas as pd
from dateutil.parser import parse
from commons.logger import logger
from jsonschema import validate
from data_transformer.cast_columns_config_schema import cast_columns_schema
from typing import List, Dict

log = logger.get_logger(__name__)


class CastColumnsTransformer(BaseTransformer):

    def __init__(self, transform_config: List[Dict], dataframe: pd.DataFrame):
        """
        This transformer class cast columns of the dataframe object into given type.
        :param transform_config: transformer configuration
        :param dataframe: pandas dataframe
        'cast_columns': [
                    {
                        'column_name' : 'col1',
                        'column_type': 'int'
                    },
                    {
                        'column_name' : 'col2',
                        'column_type': 'str',
                        'errors' : 'raise', 
                    },
                    {
                        'column_name' : 'col3',
                        'column_type': 'timestamp',
                        'format': 'dd-MM-yyyy %H:%M:%S',
                        'default_value': '19-12-2020'  
                    }
                ]
        """
        super().__init__(transform_config, dataframe)

    def parse_config(self) -> List[Dict]:
        return self.transform_config

    def validate_config(self, config_obj: List[Dict], config_schema_obj: Dict):
        """
        validates config with the predefined config schema
        Parameters:
        :param config_obj: source config dictionary, which includes all necessary information for downloading source
                           file, transforming it and loading to output source
        :param config_schema_obj: predefined config schema dictionary
        """
        log.info("Validating config data\n %s \n with config_schema \n %s", config_obj, config_schema_obj)
        validate(instance=config_obj, schema=config_schema_obj)

    def cast_column(self, column_dtype_dict: List[Dict]):
        """
        cast the columns in a dataframe
        :param column_dtype_dict: list of dictionary containing cast columns and types
        """
        log.info(f'cast columns to {column_dtype_dict}')
        columns = self.dataframe.columns
        for column_dict in column_dtype_dict:
            column_name = column_dict['column_name']
            column_dtype = column_dict['column_type']
            not_date_time_count = 0
            if column_name in columns:
                match column_dtype:
                    case "date":
                        format_type = column_dict.get('format', 'dd-MM-yyyy')
                        self.dataframe[column_name] = pd.to_datetime(
                            self.dataframe[column_name],
                            format=format_type,
                            errors=column_dict.get("errors", "coerce"),
                        )
                        self.dataframe[column_name] = self.dataframe[column_name].apply(
                            lambda x: x.date())
                        not_date_time_count = self.dataframe[column_name].isna().sum()
                    case "timestamp":
                        format_type = column_dict.get('format', 'dd-MM-yyyy')
                        self.dataframe[column_name] = pd.to_datetime(
                            self.dataframe[column_name],
                            format=format_type,
                            errors=column_dict.get("errors", "coerce"),
                        )
                        not_date_time_count = self.dataframe[column_name].isna().sum()
                    case "int":
                        log.info("casting the column %s of type %s", column_name, column_dtype)
                        self.dataframe[column_name] = self.dataframe[column_name].astype("float64").astype("Int64")
                    case "array_str":
                        self.dataframe[column_name] = self.dataframe[column_name].apply(lambda x: x.astype('str'))
                    case _:
                        self.dataframe[column_name] = self.dataframe[column_name].astype(column_dtype)

                if not_date_time_count > 0:
                    log.info("column %s contains %s NaT values", column_name, not_date_time_count)
                    if column_dict.get('default_value'):
                        if column_dtype == 'date':
                            self.dataframe[column_name] = self.dataframe[column_name].replace(
                                {pd.NaT: parse(column_dict['default_value']).date()})
                        else:
                            self.dataframe[column_name] = self.dataframe[column_name].replace(
                                {pd.NaT: parse(column_dict['default_value'])})
            else:
                raise ValueError(f'Column {column_name} is not present in dataframe')

        log.info('cast column successful')

    def transform(self) -> pd.DataFrame:
        """
        This function validates config provided and performs required transformations
        :return: dataframe 
        """
        self.validate_config(self.transform_config, cast_columns_schema)
        column_dtype_dict = self.parse_config()
        log.debug("before transformation dataframe %s", self.dataframe)
        self.cast_column(column_dtype_dict)
        log.debug("after transformation dataframe %s", self.dataframe)
        return self.dataframe

    @staticmethod
    def get_name() -> str:
        """
        :return: transformer name 
        """
        return 'cast_columns'
