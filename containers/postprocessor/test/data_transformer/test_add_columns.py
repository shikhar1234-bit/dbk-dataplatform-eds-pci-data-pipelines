import pytest
import pandas as pd
from pandas.testing import assert_frame_equal
from data_transformer.transformer_registry import TransformerRegistry
from test.data_transformer.test_add_column_data import test_cases
from commons.logger import logger

log = logger.get_logger(__name__)


@pytest.fixture
def transformer_registry():
    """
        creates data_transformer registry object

        Returns: data_transformer registry object

    """
    transformer_registry = TransformerRegistry()
    return transformer_registry


@pytest.mark.parametrize('test_case', test_cases['positive_test_cases'])
def test_positive(transformer_registry, test_case):
    df_input = pd.DataFrame(test_case['input'])
    df_output = pd.DataFrame(test_case['output'])
    config = test_case['add_columns']
    transformer = transformer_registry.get_transformer("add_columns")(config, df_input)
    result_dataframe = transformer.transform()
    assert_frame_equal(result_dataframe, df_output)


@pytest.mark.parametrize('test_case', test_cases['exception_test_cases'])
def test_exception(transformer_registry, test_case):
    df_input = pd.DataFrame(test_case['input'])
    exception = test_case['exception']
    config = test_case['add_columns']
    transformer = transformer_registry.get_transformer("add_columns")(config, df_input)
    with pytest.raises(exception) as ex:
        result_dataframe = transformer.transform()
