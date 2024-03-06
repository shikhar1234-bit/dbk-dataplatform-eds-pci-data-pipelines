import pytest
from pyspark_test import assert_pyspark_df_equal
from pyspark.sql import SparkSession
from data_transformer.transformer_registry import TransformerRegistry
from test.data_transformer.data.test_obfuscate_column_data import test_cases
from commons.logger import logger

log = logger.get_logger(__name__)


@pytest.mark.parametrize('test_case', test_cases['positive_test_cases'])
def test_positive(spark_session, transformer_registry, test_case):
    input_data = test_case['input']['data']
    input_schema = test_case['input']['schema']
    df_input = spark_session.createDataFrame(data=input_data, schema=input_schema)
    output_data = test_case['output']['data']
    output_schema = test_case['output']['schema']
    df_output = spark_session.createDataFrame(data=output_data, schema=output_schema)
    config = test_case['obfuscate_columns']
    transformer = transformer_registry.get_transformer("obfuscate_columns")(config, df_input)
    result_dataframe = transformer.transform()
    assert_pyspark_df_equal(df_output, result_dataframe)


@pytest.mark.parametrize('test_case', test_cases['exception_test_cases'])
def test_exception(spark_session, transformer_registry, test_case):
    input_data = test_case['input']['data']
    input_schema = test_case['input']['schema']
    df_input = spark_session.createDataFrame(data=input_data, schema=input_schema)
    exception = test_case['exception']
    config = test_case['obfuscate_columns']
    transformer = transformer_registry.get_transformer("obfuscate_columns")(config, df_input)
    with pytest.raises(exception) as ex:
        result_dataframe = transformer.transform()
