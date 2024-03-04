from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as spark_functions
from pyspark.sql.types import StringType, StructField, StructType
from commons.logger import logger
from data_transformer.transformer_registry import TransformerRegistry
from typing import Any, Dict, List

log = logger.get_logger(__name__)


class TransformDataManager:
    """
    This class is used for downloading source file, transforming it and loading to output source
    """
    CSV_FORMAT = 'CSV'
    PARQUET_FORMAT = 'PARQUET'
    FIXED_LENGTH_FILE_FORMAT = 'FIXED_LENGTH_FILE'
    ORDER_OF_TRANSFORMATION = ["add_columns", "copy_columns", "replace_characters", "cast_columns", "obfuscate_columns",
                               "mask_columns"]

    def __init__(self, args):
        """
        Initializes config data
        Parameters:
            args : a dictionary containing arguments
        """
        self.args = args
        self.spark = self._create_spark('spark_midas_pipeline')

    def _create_spark(self, spark_app_name):
        """
        :param spark_app_name: spark session name
        :return: spark session

        Added int96RebaseModeInRead/Write property below, to address issue SPARK-31404
        Parquet/Avro/ORC stores date/timestamp values as int/long, representing the days/seconds from the unix epoch (1970-01-01).
        That said, for the same date/timestamp value, Spark 2.x and Spark 3.0 may write different values to Parquet/Avro/ORC files.
        For example,1000-01-01 is 354285 days before the epoch via the Proleptic Gregorian calendar, but 354280 days via
        the hybrid calendar. The general idea is to "rebase" the days/seconds from one calendar to the other during read/write,
        so that Spark 3.0 can still read the files written by Spark 2.x, and vice versa. This effort is tracked by: [
        SPARK-31404] file source backward compatibility after calendar switch.
        The vectorized Parquet reader enables native record-level filtering using push-down filters. You should only disable it, if you have decimal type columns in your source data.
        """
        spark = SparkSession.builder \
            .appName(spark_app_name) \
            .config("spark.sql.parquet.int96RebaseModeInRead", "CORRECTED") \
            .config("spark.sql.parquet.int96RebaseModeInWrite", "CORRECTED") \
            .config("spark.sql.parquet.datetimeRebaseModeInRead", "CORRECTED") \
            .config("spark.sql.parquet.datetimeRebaseModeInWrite", "CORRECTED") \
            .config("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS") \
            .config("spark.sql.parquet.enableVectorizedReader", "false") \
            .getOrCreate()
        return spark

    def execute(self) -> None:
        """
        entrypoint for transform data manager which manages all operations in it
        downloads data from input source, does transformation on the data and
        writes back to the cloud storage
        """
        input_bucket = self.args['input_bucket']
        input_file_path = self.args['input_file_path']
        log.info('input bucket - %s', input_bucket)
        log.info('input file path - %s', input_file_path)
        # transforming source data as per data_transformer config provided
        post_process_config = self.args.get('post_process_config')
        dataframe = self.transform_data(input_bucket, input_file_path, post_process_config)
        output_data = post_process_config.get("output_data")
        # write dataframe to output file
        self.write_data(dataframe, output_data)

    def transform_data(self, input_bucket, file_path, post_process_config) -> Any:
        """
        transforms data as per config provided in transform config list
        Parameters:
            :param input_bucket : google cloud storage bucket where data is stored
            :param file_path: file path of downloaded file from input source
            :param post_process_config: a list containing all transformation info

        Returns:
            file_path: file path where transformed file is stored after transformation
        """
        log.info("Transforming data")
        # creates data_transformer registry object
        transformer_registry = TransformerRegistry()
        # get dataframe from file
        dataframe = self.get_dataframe(input_bucket, file_path, post_process_config.get("input_data"))

        # transforms source data as per transformation config
        for transformer in TransformDataManager.ORDER_OF_TRANSFORMATION:
            if post_process_config.get(transformer) is not None:
                log.info("Transformer - %s", transformer)
                transformer_obj = transformer_registry.get_transformer(transformer)(
                    post_process_config.get(transformer), dataframe)
                dataframe = transformer_obj.transform()
        return dataframe

    def write_data(self, dataframe: DataFrame, output_data: Dict[str, Any]):
        output_bucket = self.args['output_bucket']
        output_file_path = self.args['output_file_path']
        log.info('output bucket - %s', output_bucket)
        log.info('output file path - %s', output_file_path)
        target_path = f"gs://{output_bucket}/{output_file_path}"
        log.info("Writing file to path - " + target_path)
        output_data_format = output_data.get("format")
        match output_data_format:
            case TransformDataManager.PARQUET_FORMAT:
                coalesce = output_data.get("coalesce", False)
                if coalesce:
                    dataframe.coalesce(1).write.mode("overwrite").parquet(target_path)
                else:
                    dataframe.write.mode("overwrite").parquet(target_path)
            case TransformDataManager.CSV_FORMAT:
                delimiter = output_data.get("delimiter", ",")
                header = output_data.get("header", False)
                coalesce = output_data.get("coalesce", False)
                if coalesce:
                    dataframe.coalesce(1).write.mode("overwrite").option("header", header).option(
                        "delimiter", delimiter).csv(target_path)
                else:
                    dataframe.write.mode("overwrite").option("header", header).option("delimiter", delimiter).csv(
                        target_path)
            case default:
                raise Exception(f"file format not supported {output_data_format}")

    def _read_fixed_length_file(self, input_bucket: str, file_path: str, schema: List[Dict[str, str]]) -> DataFrame:
        """
        Reads fixed length file in a dataframe.

        :param input_bucket: google cloud storage bucket
        :param file_path: file path
        :param schema: config containing information about the columns length
        """
        df = self.spark.read.text(f"gs://{input_bucket}/{file_path}")
        records = []
        start = 1
        for item in schema:
            records.append(
                spark_functions.trim(df.value.substr(start, item.get("length"))).alias(item.get("column_name"))
            )
            start += item.get("length")
        return df.select(*records)

    def _prepare_dataframe_schema(self, schema: List[Dict[str, Any]]) -> StructType:
        """
        Returns StructType schema

        :param schema: config containing info about the schema

        :return: StructType schema
        """
        struct_field_list = []
        for item in schema:
            struct_field_list.append(StructField(item.get("name"), StringType()))
        return StructType(struct_field_list)

    def _read_csv(self, input_bucket: str, file_path: str, input_data: Dict[str, Any]) -> DataFrame:
        """
        Reads csv file data in a dataframe

        :param input_bucket: google cloud storage bucket
        :param file_path: file path
        :param input_data: config containing information about the input data

        :return: dataframe
        """
        path = f"gs://{input_bucket}/{file_path}"
        header = input_data.get("header")
        schema = input_data.get("schema")
        delimiter = input_data.get('delimiter', ',')

        if schema is not None:
            df_schema = self._prepare_dataframe_schema(schema)
            if header:
                return self.spark.read.csv(path, header=True, schema=df_schema, sep=delimiter)
            else:
                return self.spark.read.csv(path, header=False, schema=df_schema, sep=delimiter)
        else:
            if header:
                return self.spark.read.csv(path, header=True, sep=delimiter)
            else:
                raise ValueError("header and/or schema is required")

    def _read_parquet(self, input_bucket: str, file_path: str, input_data: Dict[str, Any]) -> DataFrame:
        """
        Reads parquet file data in a dataframe

        :param input_bucket: google cloud storage bucket
        :param file_path: file path
        :param input_data: config containing information about the input data

        :return: dataframe
        """
        path = f"gs://{input_bucket}/{file_path}"
        schema = input_data.get("schema", None)

        if schema is not None:
            log.info("reading using schema")
            df_schema = StructType.fromJson(schema)
            return self.spark.read.schema(df_schema).parquet(path)
        else:
            return self.spark.read.parquet(path)

    def get_dataframe(self, input_bucket: str, file_path: str, input_data: Dict[str, Any]) -> DataFrame:
        """
        creates dataframe of file stored at file path

        :param input_bucket: google cloud storage bucket
        :param file_path: file path
        :param input_data: config containing information about the input data

        :return: dataframe
        """

        input_file_format = input_data.get("format").upper()
        log.info('file format - %s', input_file_format)
        match input_file_format:
            case TransformDataManager.CSV_FORMAT:
                return self._read_csv(input_bucket, file_path, input_data)
            case TransformDataManager.PARQUET_FORMAT:
                return self._read_parquet(input_bucket, file_path, input_data)
            case TransformDataManager.FIXED_LENGTH_FILE_FORMAT:
                return self._read_fixed_length_file(input_bucket, file_path, input_data.get("schema"))
            case _:
                raise Exception(f"file format not supported {input_file_format}")
