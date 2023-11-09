import pytest
from pyspark.sql import SparkSession
from data_transformer.transformer_registry import TransformerRegistry


@pytest.fixture(scope='module',autouse=True)
def spark_session():
    """
        creates spark session

        Returns: spark session object

    """
    spark = SparkSession.builder.master("local[1]") \
        .appName("SPARK Testing") \
        .config("spark.executor.cores", "1") \
        .config("spark.executor.instances", "1") \
        .config("spark.sql.shuffle.partitions", "1") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .config("spark.sql.parquet.int96RebaseModeInRead", "CORRECTED") \
        .config("spark.sql.parquet.int96RebaseModeInWrite", "CORRECTED") \
        .config("spark.sql.parquet.datetimeRebaseModeInRead", "CORRECTED") \
        .config("spark.sql.parquet.datetimeRebaseModeInWrite", "CORRECTED") \
        .getOrCreate()

    yield spark
    spark.stop()


@pytest.fixture(scope="module", autouse=True)
def transformer_registry():
    """
        creates data_transformer registry object

        Returns: data_transformer registry object

    """
    transformer_registry = TransformerRegistry()
    return transformer_registry
