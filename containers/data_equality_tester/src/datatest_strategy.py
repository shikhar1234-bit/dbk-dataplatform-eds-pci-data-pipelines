from typing import Tuple
from pandas.testing import assert_frame_equal
import pandas as pd
import numpy as np

from commons.logger import logger

log = logger.get_logger(__name__)

class PandasTest:
    """
    class for testing data using pandas
    """

    def __init__(self, args):
        self.args = args

    def column_order(self, source_df, target_df) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        This function is used to order columns of 2 dataframes
        :param source_df: source dataframe
        :param target_df: target dataframe
        :return source dataframe and target dataframe
        """
        exclude_columns = self.args.EXCLUDE_COLUMNS
        log.info("exclude columns %s", exclude_columns)
        columns_lst_source = [i for i in source_df if i not in exclude_columns]
        columns_lst_target = [i for i in target_df if i not in exclude_columns]
        columns_lst_source.sort()
        columns_lst_target.sort()
        if columns_lst_source == columns_lst_target:
            source_df = source_df[columns_lst_source]
            target_df = target_df[columns_lst_source]
        else:
            ValueError(f'Column Mismatch Error found %s %s', source_df.columns, target_df.columns)

        log.info("source columns %s target columns %s", source_df.columns, target_df.columns)
        return source_df, target_df

    def row_order(self, source_df, target_df) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        This function is used to order rows of 2 dataframes
        :param source_df: source dataframe
        :param target_df: target dataframe
        :return source dataframe and target dataframe
        """
        nd_array_columns_list = [i for i in source_df if source_df[i].apply(lambda x: isinstance(x, np.ndarray)).any()]
        log.info("ndarray columns %s", nd_array_columns_list)
        columns_list = [i for i in source_df.columns.tolist() if i not in nd_array_columns_list] 
        log.info("sort values by %s", columns_list)
        source_df = source_df.sort_values(by=columns_list).reset_index(drop=True)
        target_df = target_df.sort_values(by=columns_list).reset_index(drop=True)
        return source_df, target_df

    def test_dataframe_equal(self, dataframe_source: pd.DataFrame, dataframe_target: pd.DataFrame):
        """
        This function is used to whether 2 dataframes are equal
        :param dataframe_source: pandas dataframe source
        :param dataframe_target: pandas dataframe target
        """
        dataframe_source, dataframe_target = self.column_order(dataframe_source, dataframe_target)
        dataframe_source, dataframe_target = self.row_order(dataframe_source, dataframe_target)
        assert_frame_equal(dataframe_source, dataframe_target)
        log.info('pandas test strategy %s successful', self.get_name())

    @staticmethod
    def get_name() -> str:
        """
        This function returns PandasTest
        :return: string
        """
        return 'PandasTest'
