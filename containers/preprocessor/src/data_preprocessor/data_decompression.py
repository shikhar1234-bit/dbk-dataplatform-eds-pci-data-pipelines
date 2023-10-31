from data_preprocessor.data_decompression_config_schema import data_decompression_config
from data_preprocessor.base_preprocessor import BasePreprocessor
from typing import List
from zipfile import ZipFile
from jsonschema import validate
from commons.logger import logger
from io import BytesIO
from file import File
import re

log = logger.get_logger(__name__)


class DataDecompressionPreprocessor(BasePreprocessor):
    def __init__(self, preprocess_config: dict, files_list: List[File]):
        """
        This is the class for decompressing compressed files
        :param preprocess_config: data preprocessor config
        :param files_list: list of File objects
        Example -
        {
            "task_name": "DATA_DECOMPRESSION",
            "compression": "ZIP",
            "files_filter": [".*XML"]
        }
        """
        super().__init__(preprocess_config, files_list)

    def validate_config(self, config_obj: dict, schema_obj: dict) -> None:
        """
        This function validates config with the predefined config schema
        Parameters:
        param config_obj: source config dictionary, which includes all necessary information for downloading source
            file, preprocessing it and loading to output source
        param config_schema_obj: predefined config schema dictionary
        """
        log.info("Validating config data %s with config_schema %s", config_obj, schema_obj)
        validate(instance=config_obj, schema=schema_obj)

    def get_compressed_files(self) -> List[File]:
        """
        Decompress compressed files
        :return: list of decompressed files bytesio and filenames
        """
        decompressed_files_list = []
        match self.preprocess_config['compression']:
            case 'ZIP':

                for file in self.files_list:
                    compression_object = ZipFile(file.file_content)
                    for fileitem in compression_object.namelist():
                        conditions = [re.match(i, fileitem) for i in self.preprocess_config.get('files_filter', [])]
                        if all(conditions):
                            log.info('decompressed file %s', fileitem)
                            decompressed_files_list.append(File(fileitem, BytesIO(compression_object.read(fileitem))))

                return decompressed_files_list
            case _:
                raise ValueError(f'unsupported compression format {self.preprocess_config["compression"]}')

    def preprocess(self) -> List[File]:
        """
        Decompresses compressed files
        :return: list of decompressed File objects
        """
        log.info("validate data decompression config")
        self.validate_config(self.preprocess_config, data_decompression_config)
        decompressed_files_list = self.get_compressed_files()
        return decompressed_files_list

    @staticmethod
    def get_name() -> str:
        """
        Returns the name of the data_preprocessor.
        """
        return 'DATA_DECOMPRESSION'
