from data_preprocessor.data_format_conversion_config_schema import data_format_conversion_config
from data_preprocessor.base_preprocessor import BasePreprocessor
from typing import List
from jsonschema import validate
from file import File
from commons.logger import logger
from io import BytesIO
import json
import xmltodict

log = logger.get_logger(__name__)


# CONSTANTS


class DataFormatConversionPreprocessor(BasePreprocessor):
    def __init__(self, preprocess_config, files_list):
        """
        This is the class for converting file format to required format
        :param preprocess_config: data preprocessor config
        :param files_bytesio: files as bytesio object
        :param filename_list: list of file names
        Example -
        {
            "task_name": "DATA_FORMAT_CONVERSION",
            "input_data": {
                "format": "XML"
            },
            "output_data": {
                "format": "JSON"
            },
            "conversion_strategy" : {
                "xml_attributes": "IGNORE"
            }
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

    def xml_to_json(self, file_bytes: BytesIO) -> BytesIO:
        """
        This function converts xml file format to json file format
        :param file_bytes: BytesIO object of file
        :return: BytesIO object of converted file
        """
        parse_xml_attributes = False if self.preprocess_config.get('conversion_strategy').get(
            'xml_attributes') == 'IGNORE' else True
        file_dict = xmltodict.parse(file_bytes.getvalue(), xml_attribs=parse_xml_attributes)
        file_json = json.dumps(file_dict)
        return BytesIO(file_json.encode())

    def perform_conversion(self, file_bytes: BytesIO, input_format: str, output_format: str) -> BytesIO:
        """
        This functions performs conversion to target format
        :param file_bytes: bytesio object of file
        :param input_format: format of input file
        :param output_format: target file format
        :return: BytesIO object of file
        """
        conversion = {'input': input_format.upper(), 'output': output_format.upper()}
        match conversion:
            case {'input': 'XML', 'output': 'JSON'}:
                return self.xml_to_json(file_bytes)
            case _:
                raise ValueError(f'unsupported conversion {conversion}')

    def preprocess(self) -> List[File]:
        """
        Changes file format to required file format
        :return: list of converted files bytesio and filenames
        """
        log.info("validate data decompression config")
        self.validate_config(self.preprocess_config, data_format_conversion_config)
        input_format = self.preprocess_config['input_data']['format']
        output_format = self.preprocess_config['output_data']['format']
        log.info('converting files from %s to %s', input_format, output_format)
        converted_files_list = []
        for file in self.files_list:
            log.info('converting file %s', file.file_name)
            converted_file_name = file.file_name.replace(f'.{input_format}', f'.{output_format}')
            converted_files_list.append(
                File(converted_file_name, self.perform_conversion(file.file_content, input_format, output_format)))
        return converted_files_list

    @staticmethod
    def get_name() -> str:
        """
        Returns the name of the data_preprocessor.
        """
        return 'DATA_FORMAT_CONVERSION'
