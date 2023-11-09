from data_preprocessor.merge_data_config_schema import merge_data_config
from data_preprocessor.base_preprocessor import BasePreprocessor
from typing import List
from jsonschema import validate
from commons.logger import logger
from io import BytesIO
from file import File

log = logger.get_logger(__name__)


class MergeDataPreprocessor(BasePreprocessor):
    def __init__(self, preprocess_config, files_list):
        """
        This is the class for merging files to a single file
        :param preprocess_config: data preprocessor config
        :param files_list: list of File objects
        Example -
        {
            "task_name": "MERGE_DATA",
            "data_format": "NEWLINE_DELIMITED_JSON"
        }
        """
        super().__init__(preprocess_config, files_list)

    def validate_config(self, config_obj: dict, schema_obj: dict) -> None:
        """
            validates config with the predefined config schema
            Parameters:
            param config_obj: source config dictionary, which includes all necessary information for downloading source
                file, preprocessing it and loading to output source
            param config_schema_obj: predefined config schema dictionary
        """
        log.info("Validating config data %s with config_schema %s", config_obj, schema_obj)
        validate(instance=config_obj, schema=schema_obj)

    def merge_to_newline_delimited_json(self) -> BytesIO:
        """
        This function merges files into single newline delimited json file
        :return: BytesIO object of newline delimited json file
        """
        files = [file.file_content.getvalue().decode() for file in self.files_list]
        newline_delimited_json_file = '\n'.join(files)
        newline_delimited_json_file_bytesio = BytesIO(newline_delimited_json_file.encode())
        return newline_delimited_json_file_bytesio

    def preprocess(self) -> List[File]:
        """
        Merges files into a single file
        :return: list of merged file and filename
        """
        log.info("validate data decompression config")
        self.validate_config(self.preprocess_config, merge_data_config)
        files_list = []
        match self.preprocess_config['data_format']:
            case 'NEWLINE_DELIMITED_JSON':
                files_list.append(File('merge_file.json', self.merge_to_newline_delimited_json()))
            case _:
                raise ValueError(f'unsupported merge {self.preprocess_config["data_format"]}')
        return files_list

    @staticmethod
    def get_name() -> str:
        """
        Returns the name of the data_preprocessor.
        """
        return 'MERGE_DATA'
