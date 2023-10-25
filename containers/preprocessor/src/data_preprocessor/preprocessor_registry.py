from data_preprocessor.data_decompression import DataDecompressionPreprocessor
from data_preprocessor.data_format_conversion import DataFormatConversionPreprocessor
from data_preprocessor.merge_data import MergeDataPreprocessor
from data_preprocessor.remove_rows_preprocessor import RemoveRowsPreprocessor
from commons.logger import logger
from typing import Any

log = logger.get_logger(__name__)


class PreprocessorRegistry:
    def __init__(self):
        self.registry = {
            DataDecompressionPreprocessor.get_name(): DataDecompressionPreprocessor,
            DataFormatConversionPreprocessor.get_name(): DataFormatConversionPreprocessor,
            MergeDataPreprocessor.get_name(): MergeDataPreprocessor,
            RemoveRowsPreprocessor.get_name(): RemoveRowsPreprocessor
        }

    def get_preprocessor(self, name) -> Any:
        """
        :param name: name of preprocessor
        :return: type of preprocessor
        """
        preprocessor = self.registry.get(name)
        if preprocessor is None:
            raise ValueError(f"{name} data preprocessor is not defined")
        log.info("returning data preprocessor %s", name)
        return preprocessor
