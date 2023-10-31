from data_preprocessor.remove_rows_config_schema import remove_rows_config
from data_preprocessor.base_preprocessor import BasePreprocessor
from typing import List
from zipfile import ZipFile
from jsonschema import validate
from commons.logger import logger
from io import BytesIO
from file import File
import re

log = logger.get_logger(__name__)


class RemoveRowsPreprocessor(BasePreprocessor):
    def __init__(self, preprocess_config: dict, files_list: List[File]):
        """
        This is the class for removing certain rows from the file
        :param preprocess_config: remove rows preprocessor config
        :param files_list: list of File objects
        Example -
        {
            "task_name": "REMOVE_ROWS",
            "rows": { "top":10, "bottom": 10},
            "row_indexes": [1,2,3]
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

    def remove_rows(self) -> List[File]:
        """
        Remove rows from files
        :return: list of files bytesio and filenames
        """
        for file in self.files_list:
            file_lines = file.file_content.getvalue().decode().split('\n')
            if self.preprocess_config['rows'] is not None:
                if "top" in self.preprocess_config['rows']:
                    file_lines = file_lines[self.preprocess_config['rows']['top']:]
                if "bottom" in self.preprocess_config['rows']:
                    file_lines = file_lines[:-self.preprocess_config['rows']['bottom']]
            elif self.preprocess_config['row_indexes'] is not None:
                file_lines = [j for i, j in enumerate(file_lines) if i not in self.preprocess_config['row_indexes']]
            else:
                raise ValueError(f'remove rows not specified {self.preprocess_config["data_format"]}')
            file.file_content = BytesIO('\n'.join(file_lines).encode())
        return self.files_list

    def preprocess(self) -> List[File]:
        """
        Removes lines of data from existing files
        :return: list of File objects
        """
        log.info("validate remove rows config")
        self.validate_config(self.preprocess_config, remove_rows_config)
        updated_files_list = self.remove_rows()
        return updated_files_list

    @staticmethod
    def get_name() -> str:
        """
        Returns the name of the data_preprocessor.
        """
        return 'REMOVE_ROWS'