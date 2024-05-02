from typing import List, Any
from jsonschema import validate
from data_transformer.hashing_column_config_schema import hashing_columns_schema
from data_transformer.base_obfuscator import BaseObfuscator
from commons.logger import logger
from pyspark.sql.functions import sha1, sha2, md5, hash, trim, col, concat, lit

log = logger.get_logger(__name__)


class HashingColumnsObfuscator(BaseObfuscator):
    def __init__(self, obfuscate_config, dataframe):
        """
        This is the class for hash columns for data security
        Attributes:
        :param transform_config
        :param dataframe
            transform_config: a dictionary containing column name, it's value and datatype
            Example -
                "obfuscate_columns":[
                        {
                            'column_name': 'load_date',
                            'type': 'hashing',
                            'details':{
                                'algorithm': 'SHA-2',
                                'bit_length':256 (Only for SHA-2 algorithm, bit length can be 256 or 224 or 384 etc)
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
        self.__validate_config(self.obfuscate_config, hashing_columns_schema)
        self.__obfuscate_columns(self.obfuscate_config)
        return self.dataframe

    @staticmethod
    def get_name() -> str:
        return 'HASHING'

    def __obfuscate_columns(self, obfuscate_config) -> None:
        """
        Obfuscate columns to input dataframe

        Returns: a dataframe object with added static columns
        """
        column_name = obfuscate_config['column_name']
        details = obfuscate_config['details']
        self.__obfuscate_column_in_dataframe(column_name, details)
        log.info('obfuscating column successful')

    def __obfuscate_column_in_dataframe(self, col_name, details) -> None:
        """
        Obfuscate a column in the dataframe
        Parameters:
            col_name: column which needs to be added
            details: algorithm to use for obfuscation like md5 or sha2 etc
        """
        algorithm = details['algorithm']
        self.dataframe = self.dataframe.withColumn(col_name, trim(col(col_name)))
        match algorithm:
            case 'SHA-1':
                self.dataframe = self.dataframe.withColumn(col_name, sha1(col_name))
            case 'SHA-2':
                bit_length = int(details['bit_length'])
                self.dataframe = self.dataframe.withColumn(col_name, sha2(col_name, bit_length))
            case 'MD5':
                self.dataframe = self.dataframe.withColumn(col_name, md5(col_name))
            case 'HASH':
                self.dataframe = self.dataframe.withColumn(col_name, hash(col_name))
            case default:
                raise ValueError(f"hashing algorithm {details} is not supported")
