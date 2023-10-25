import pytest
from test.data_preprocessor.test_decompression_data import test_cases
from test.data_preprocessor.utility import read_file_as_bytesio

from commons.logger import logger
from data_preprocessor.preprocessor_registry import PreprocessorRegistry
from file import File

log = logger.get_logger(__name__)


@pytest.fixture
def preprocessor_registry():
    """
        creates data_preprocessor registry object

        Returns: data_preprocessor registry object

    """
    preprocessor_registry = PreprocessorRegistry()
    return preprocessor_registry


@pytest.mark.parametrize('test_case', test_cases['positive_test_cases'])
def test_positive(preprocessor_registry, test_case):
    input = [File(i['file_name'], read_file_as_bytesio(i['file_path'])) for i in test_case['input']]
    output = [File(i['file_name'], read_file_as_bytesio(i['file_path'])) for i in test_case['output']]
    config = test_case['config']
    preprocessor = preprocessor_registry.get_preprocessor(config['task_name'])(config, input)
    result = preprocessor.preprocess()
    for x in result:
        found_match = False
        for y in output:
            if x.file_name == y.file_name and x.file_content.getvalue() == y.file_content.getvalue():
                found_match = True
                break
        if not found_match:
            raise ValueError(f'Validation failed!')
        else:
            log.info('passed')


@pytest.mark.parametrize('test_case', test_cases['exception_test_cases'])
def test_exception(preprocessor_registry, test_case):
    input = [File(i['file_name'], read_file_as_bytesio(i['file_path'])) for i in test_case['input']]
    exception = test_case['exception']
    config = test_case['config']
    preprocessor = preprocessor_registry.get_preprocessor(config['task_name'])(config, input)
    with pytest.raises(exception) as ex:
        result = preprocessor.preprocess()
