import pytest
import pandas as pd
from pandas.testing import assert_frame_equal
from data_transformer.transformer_registry import TransformerRegistry
from test.data_transformer.test_cast_column_data import test_cases
from commons.logger import logger

log = logger.get_logger(__name__)


@pytest.fixture
def transformer_registry():
    """
    provides transform_registry dictionary dependency for test_cast_columns
    :return transform_registry: 
    """
    transformer_registry = TransformerRegistry()
    return transformer_registry


@pytest.mark.parametrize('test_case', test_cases['positive_test_cases'])
def test_cast_positive(transformer_registry, test_case):
    df_input = pd.DataFrame(test_case['input'])
    df_output = pd.DataFrame(test_case['output'])
    df_output['sclass'] = df_output['sclass'].astype('Int64')
    config = test_case['cast_columns']
    transformer = transformer_registry.get_transformer('cast_columns')(config, df_input)
    result_dataframe = transformer.transform()
    assert_frame_equal(result_dataframe, df_output)


@pytest.mark.parametrize('test_case', test_cases['exception_test_cases'])
def test_cast_exception(transformer_registry, test_case):
    df_input = pd.DataFrame(test_case['input'])
    config = test_case['cast_columns']
    exception = test_case['exception']
    transformer = transformer_registry.get_transformer('cast_columns')(config, df_input)
    with pytest.raises(exception):
        result_dataframe = transformer.transform()
