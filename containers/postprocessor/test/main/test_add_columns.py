import argparse
import os.path
from data_transformer.transform_data_manager import TransformDataManager
import pytest
from test_add_columns_data import test_cases
import pandas as pd
from pandas.testing import assert_frame_equal
import json


@pytest.fixture
def args():
    return vars(argparse.Namespace(file_location="LOCAL_STORAGE",
                                   input_bucket="",
                                   input_file_path="",
                                   output_bucket="",
                                   output_file_path="",
                                   post_process_config={
                                       "add_columns": None,
                                       'input_data': '',
                                       'output_data': ''
                                   },
                                   LOGGING_CONFIG=None
                                   ))


CSV_FORMAT = 'CSV'
PARQUET_FORMAT = 'PARQUET'
NEWLINE_DELIMITED_JSON_FORMAT = 'NEWLINE_DELIMITED_JSON'


@pytest.fixture
def transform_data_manager(args):
    """
        creates transformer data manager object

        Returns: transformer data manager object

    """
    transform_data_manager = TransformDataManager(args)
    return transform_data_manager


def read_in_dataframe(file_path, file_format):
    if file_format == CSV_FORMAT:
        df = pd.read_csv(file_path)
    elif file_format == PARQUET_FORMAT:
        df = pd.read_parquet(file_path)
    elif file_format == NEWLINE_DELIMITED_JSON_FORMAT:
        df = pd.read_json(file_path, orient='records', lines=True)
    else:
        raise Exception(f"file format not supported: {file_path}")
    return df


@pytest.mark.parametrize('test_case', test_cases['positive_test_cases'])
def test_add_column_positive(args, transform_data_manager, test_case):
    args['input_file_path'] = test_case['local_input_file_path']
    config_file_path = test_case['config_file_path']
    with open(config_file_path, 'r') as json_file:
        data = json.load(json_file)
    args['post_process_config']['add_columns'] = data['add_columns']
    args['post_process_config']['input_data'] = data['input']
    args['post_process_config']['output_data'] = data['output']
    local_output_file_path = test_case['local_output_file_path']
    df_local = read_in_dataframe(local_output_file_path, data['output']['format'])
    transform_data_manager.execute()
    download_file_path = test_case['download_file_path']
    df_output = read_in_dataframe(download_file_path, data['output']['format'])
    assert_frame_equal(df_local, df_output, check_dtype=False, check_like=True)


@pytest.mark.parametrize('test_case', test_cases['exception_test_cases'])
def test_add_column_exception(args, transform_data_manager, test_case):
    args['input_file_path'] = test_case['local_input_file_path']
    config_file_path = test_case['config_file_path']
    with open(config_file_path, 'r') as json_file:
        data = json.load(json_file)
    args['post_process_config']['add_columns'] = data['add_columns']
    args['post_process_config']['input_data'] = data['input']
    args['post_process_config']['output_data'] = data['output']
    with pytest.raises(Exception) as ex:
        transform_data_manager.execute()
