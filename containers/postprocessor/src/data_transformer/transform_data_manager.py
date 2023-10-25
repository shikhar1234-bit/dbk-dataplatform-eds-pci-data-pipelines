import os
import pandas as pd
from commons.logger import logger
from data_transformer.transformer_registry import TransformerRegistry
from commons.cloud.google.gcp_credential_manager import GCPCredentialManager, GCS_SERVICE
from commons.cloud.google.gcp_storage_manager import GCPStorageManager
from typing import Dict, Any

log = logger.get_logger(__name__)

# CONSTATS
ORDER_OF_TRANSFORMATION = ['add_columns', 'cast_columns']
NOT_AVAILABLE = 'NOT AVAILABLE'


class TransformDataManager:
    """
    This class is used for downloading source file, transforming it and loading to output source
    """
    CSV_FORMAT = 'CSV'
    PARQUET_FORMAT = 'PARQUET'
    NEWLINE_DELIMITED_JSON_FORMAT = 'NEWLINE_DELIMITED_JSON'

    def __init__(self, args):
        """
        Initializes config data
        Parameters:
            args : a dictionary containing arguments
        """
        self.args = args
        gcp_credential_manager = GCPCredentialManager()
        self.storage_client = gcp_credential_manager.connect(GCS_SERVICE)
        self.storage_manager = GCPStorageManager(self.storage_client)

    def execute(self) -> None:
        """
        entrypoint for transform data manager which manages all operations in it
        downloads data from input source, does transformation on the data and
        writes back to the cloud storage
        """
        if self.args['file_location'] == "CLOUD_STORAGE":
            input_bucket = self.args['input_bucket']
            input_file_path = self.args['input_file_path']
            log.info('input bucket - %s', input_bucket)
            log.info('input file path - %s', input_file_path)
            file_path = self.download_from_input_source(input_bucket, input_file_path)

            transform_config = self.args['post_process_config']
            transformed_file_path = self.transform_data(file_path, transform_config)
            log.info('transformed file path - %s', transformed_file_path)

            # ingesting data to output source
            output_bucket = self.args['output_bucket']
            output_file_path = self.args['output_file_path']
            log.info('output bucket - %s', output_bucket)
            log.info('output file path - %s', output_file_path)
            self.upload_data_to_output_source(transformed_file_path, output_bucket, output_file_path)
        elif self.args['file_location'] == "LOCAL_STORAGE":
            file_path = self.args['input_file_path']
            log.info('input file path - %s', file_path)

            # transforming source data as per data_transformer config provided
            transform_config = self.args['post_process_config']
            transformed_file_path = self.transform_data(file_path, transform_config)
            log.info('transformed file path - %s', transformed_file_path)

    def download_from_input_source(self, input_bucket, input_file_path) -> str:
        """
        downloads data from input source(cloud storage) into local machine
        :param input_bucket: input source bucket name
        :param input_file_path: file path name
        :return: local file path where file is downloaded
        """
        file_name = input_file_path.split('/')[-1]
        local_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), file_name)
        log.info('downloading file at path - %s', local_file_path)
        downloaded_file_path = self.storage_manager.download(input_bucket, input_file_path, local_file_path)
        return downloaded_file_path

    # TODO:This functionality is not fully developed and tested. It is not required in current usecases as of now.
    def unnest_columns(self, dataframe) -> pd.DataFrame:
        """
        unnest the nested column in the dataframe
        :param dataframe: dataframe
        :return: unnested dataframe
        """

        def recurse_dict(temp_val, column_string):
            """
            This function recursively traverse through nested dictionary
            :param temp_val: dictionary value
            :param column_string: column path
            """
            if not isinstance(temp_val, dict):
                new_dict[column_string.strip('.')] = temp_val
                return
            for key in temp_val:
                recurse_dict(temp_val[key], column_string + '.' + key)

        data = dataframe.to_dict('records')
        new_li = []
        for record in data:
            new_dict = {}
            recurse_dict(record, '')
            new_li.append(new_dict)
        columns = pd.DataFrame(new_li).columns
        for record in new_li:
            for col in columns:
                if col not in record.keys():
                    record[col] = NOT_AVAILABLE
        dataframe = pd.DataFrame(new_li).convert_dtypes()
        return dataframe

    # TODO:This functionality is not fully developed and tested. It is not required in current usecases as of now.
    def nest_columns(self, df_unnested) -> pd.DataFrame:
        """
        nest the unnested columns in the dataframe
        :param df_unnested: dataframe
        :return: nested dataframe
        """
        data_list = []
        columns = df_unnested.columns
        for row in range(0, df_unnested.shape[0]):
            cur_dict = {}
            for col in columns:
                if df_unnested[col][row] == NOT_AVAILABLE:
                    continue
                keys = col.split('.')
                temp_dict = cur_dict
                for i, key in enumerate(keys):
                    if i == len(keys) - 1:
                        temp_dict[key] = df_unnested[col][row]
                    else:
                        temp_dict = temp_dict.setdefault(key, {})
            data_list.append(cur_dict)
        df = pd.DataFrame(data_list).convert_dtypes()
        return df

    def transform_data(self, file_path, transform_config) -> str:
        """
        transforms data as per config provided in transform config list
        Parameters:
            :param file_path: file path of downloaded file from input source
            :param transform_config: a list containing all transformation info

        Returns:
            file_path: file path where transformed file is stored after transformation
        """
        log.info("Transforming data")
        # creates data_transformer registry object
        transformer_registry = TransformerRegistry()

        # get dataframe from file
        dataframe = self.get_dataframe(file_path)

        # transforms source data as per transformation config
        for transformer in ORDER_OF_TRANSFORMATION:
            if transformer in transform_config.keys():
                log.info("Transformer - %s", transformer)
                transformer_obj = transformer_registry.get_transformer(transformer)(transform_config[transformer],
                                                                                    dataframe)
                dataframe = transformer_obj.transform()
        transformed_file_path = self.get_transformed_file_path(file_path)
        log.info('Transformed file path %s', transformed_file_path)
        # write dataframe to file
        self.write_dataframe(dataframe, transformed_file_path)
        return transformed_file_path

    def upload_data_to_output_source(self, local_file_path, output_bucket, output_file_path) -> None:
        """
        uploads data to a cloud storage bucket
        :param local_file_path: local file path where file is stored
        :param output_bucket: destination output bucket name
        :param output_file_path: destination output file path
        :return: None
        """
        self.storage_manager.write(output_bucket, output_file_path, local_file_path)

    def write_dataframe(self, dataframe, file_path) -> None:
        """
        writes dataframe to file stored at file path
        Parameters:
            dataframe (obj): dataframe object
            file_path (str): file path where file is stored
        """
        file_format = self.args['post_process_config'].get('output_data', {'format': 'PARQUET'}).get('format',
                                                                                                     'PARQUET')
        log.info('file format - %s', file_format)
        match file_format.upper():
            case TransformDataManager.PARQUET_FORMAT:
                dataframe.to_parquet(file_path, index=False, engine='pyarrow')
            case TransformDataManager.NEWLINE_DELIMITED_JSON_FORMAT:
                # not required as of now
                # dataframe = self.nest_columns(dataframe)
                for col_name in dataframe.columns:
                    col_type = dataframe[col_name].dtype
                    if col_type == 'datetime64[ns]':
                        log.info('casting %s to string',col_name)
                        dataframe[col_name] = dataframe[col_name].astype(str)
                dataframe.to_json(file_path, orient='records', lines=True)
            case default:
                raise Exception(f"file format not supported {file_path}")

    def _read_csv(self, file_path: str, input_data: Dict[str, Any]):
        """
        Reads csv file data in a dataframe

        :param input_bucket: google cloud storage bucket
        :param file_path: file path
        :param input_data: config containing information about the input data

        :return: dataframe
        """
        header = input_data.get("header", True)
        delimiter = input_data.get('delimiter', ',')
        if header:
            return pd.read_csv(file_path, header=0, sep=delimiter)
        else:
            return pd.read_csv(file_path, header=None, sep=delimiter)

    def get_dataframe(self, file_path) -> pd.DataFrame:
        """
        creates dataframe of file stored at file path
        Parameters:
            file_path (str): file path where file is stored

        Returns:
            dataframe (obj): dataframe object
        """
        input_data = self.args['post_process_config'].get('input_data')
        file_format = self.args['post_process_config'].get('input_data', {'format': 'PARQUET'}).get('format',
                                                                                                    'PARQUET')
        log.info('file format - %s', file_format)
        match file_format.upper():
            case TransformDataManager.CSV_FORMAT:
                dataframe = self._read_csv(file_path, input_data)
                return dataframe
            case TransformDataManager.PARQUET_FORMAT:
                dataframe = pd.read_parquet(file_path, engine="pyarrow", dtype_backend='numpy_nullable')
                return dataframe
            case TransformDataManager.NEWLINE_DELIMITED_JSON_FORMAT:
                dataframe = pd.read_json(file_path, orient='records', lines=True)
                # not required as of now
                # return self.unnest_columns(dataframe)
                return dataframe
            case default:
                raise Exception(f"file format not supported {file_path}")

    def get_transformed_file_path(self, file_path) -> str:
        """
        creates file path where transformed file will be stored
        Parameters:
            file_path (str): file path where file is stored

        Returns:
            transformed_file_path (str): path where transformed file will be stored
        """
        input_file_format = os.path.splitext(file_path)[1]
        file_format = self.args['post_process_config'].get('output_data', {'format': 'PARQUET'}).get('format',
                                                                                                     'PARQUET')
        if file_format == TransformDataManager.NEWLINE_DELIMITED_JSON_FORMAT:
            file_format = 'json'
        file_path = file_path.replace(input_file_format, f'.{file_format}')
        path = os.path.split(file_path)
        return os.path.join(path[0], f"transformed_{path[1]}")
