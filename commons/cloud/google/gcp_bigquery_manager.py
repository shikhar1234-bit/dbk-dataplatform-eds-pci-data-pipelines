import pandas as pd
from google.cloud import bigquery
from google.cloud.bigquery.client import Client, Table
from google.cloud.bigquery.table import RowIterator
from google.cloud.bigquery import LoadJobConfig, WriteDisposition, ParquetOptions
from commons.logger import logger
from typing import Union, List, Any

log = logger.get_logger(__name__)
SUPPORTED_FORMATS = ['NEWLINE_DELIMITED_JSON', 'PARQUET', 'CSV']


class GCPBigqueryManager:
    """
    Class to query data in bigquery table.

    :ivar client: Bigquery client
    """

    def __init__(self, client: Client) -> None:
        """
        Initializes the GCPBigqueryManager class.

        :param client: Bigquery client
        """
        self.client = client

    def get_count_of_rows(self, project_name: str, dataset_name: str, table_name: str) -> int:
        """
        Returns number of row in table

        :param project_name: Cloud project name.
        :param dataset_name: Dataset name in bigquery
        :param table_name: The bigquery table name
        :return: number of rows in table
        """
        query = f"SELECT COUNT(*) as count FROM `{project_name}.{dataset_name}.{table_name}`"
        results = self.execute_bq_query(query)
        count = list(results)[0]["count"]
        return count

    def table_has_data(self, project_name: str, dataset_name: str, table_name: str) -> bool:
        """
        Check if the table has data
        :param project_name: Cloud project name.
        :param dataset_name: Dataset name in bigquery
        :param table_name: The bigquery table name
        :return: boolean value
        """
        count = self.get_count_of_rows(project_name, dataset_name, table_name)
        log.info("query count %s", count)
        if count != 0:
            return True
        return False

    def read_full_table(self, project_name: str, dataset_name: str, table_name: str) -> pd.DataFrame:
        """
        Read data from table and return it as pandas dataframe.

        :param project_name: Cloud project name.
        :param dataset_name: Dataset name in bigquery
        :param table_name: The bigquery table name
        :return: dataframe
        """
        query: str = f"SELECT * FROM {project_name}.{dataset_name}.{table_name}"
        df: pd.DataFrame = self.execute_bq_query(query).to_dataframe()
        return df

    def export_to_gcs(self, project_name: str, dataset_name: str, table_name: str, gcs_uri: str, format: str):
        """
        Read data from table and export it to gcs.
        :param project_name: Cloud project name.
        :param dataset_name: Dataset name in bigquery
        :param table_name: The bigquery table name
        :param gcs_uri: uri of blob
        :param format: file format
        """
        match format:
            case 'NEWLINE_DELIMITED_JSON':
                job_config = bigquery.job.ExtractJobConfig(destination_format='NEWLINE_DELIMITED_JSON')
            case _:
                raise ValueError(f'export format {format} not supported.')
        job = self.client.extract_table(
            f'{project_name}.{dataset_name}.{table_name}',
            gcs_uri,
            job_config=job_config
        )
        job.result()
        if job.state == "DONE":
            log.info("Load job successful")

    def download(self, project_name: str, dataset_name: str, table_name: str, local_filepath: str) -> str:
        """
        Writes the table data as a csv file and return its file path.

        :param project_name: Cloud project name.
        :param dataset_name: Dataset name in bigquery
        :param table_name: The bigquery table name
        :param local_filepath: local file path where the result will be saved.
        :return: local file path
        """
        table_df: pd.DataFrame = self.read_full_table(project_name, dataset_name, table_name)
        table_df.to_csv(local_filepath, index=False)
        return local_filepath

    def create_dataset(self, project_name: str, dataset_name: str) -> None:
        """
        Creates a dataset

        :param project_name: Cloud project name.
        :param dataset_name: Dataset name in bigquery
        :return:
        """
        self.client.create_dataset(bigquery.Dataset(f'{project_name}.{dataset_name}'), exists_ok=True)
        log.info('created dataset %s', dataset_name)

    def delete_dataset(self, project_name: str, dataset_name: str, delete_contents: bool = False,
                       not_found_ok: bool = False) -> None:
        """
        Deletes a dataset

        :param project_name: Cloud project name.
        :param dataset_name: Dataset name in bigquery
        :param delete_contents: delete contents in dataset
        :param not_found_ok: not found ok check
        :return:
        """
        self.client.delete_dataset(bigquery.Dataset(f'{project_name}.{dataset_name}'), delete_contents=delete_contents,
                                   not_found_ok=not_found_ok)
        log.info('created dataset %s', dataset_name)

    def truncate_table(self, project_name: str, dataset_name: str, table_name: str):
        """
        This function is used to truncate data in a table
        """
        query = f"TRUNCATE TABLE {project_name}.{dataset_name}.{table_name}"
        job = self.client.query(query)
        job.result()
        if job.state == "DONE":
            log.info("Truncate Query job successful")

    def get_table(self, dataset_name: str, table_name: str) -> Table:
        """
        Get table by dataset name , table name
        :param dataset_name:
        :param table_name:
        :return: table instance
        """
        try:
            table = self.client.get_table(f'{dataset_name}.{table_name}')
            log.info('{%s}.{%s} exists!', dataset_name, table_name)
        except Exception:
            table = None
            log.info('{%s}.{%s} does not exist!', dataset_name, table_name)
        return table

    def get_loadjobconfig(self, disposition: WriteDisposition, fileformat: str,
                          autodetect: bool, table_schema: List[Any], field_delimiter: str) -> LoadJobConfig:
        """
        Get load job config
        :param disposition:
        :param fileformat:
        :param autodetect:
        :param table_schema:
        :param field_delimiter:
        :return: load job config
        """
        if fileformat not in SUPPORTED_FORMATS:
            raise ValueError(f'Unsupported file format {fileformat} received while loading data.')

        if autodetect:
            # create a table using autodetect feature
            config = LoadJobConfig(
                autodetect=True,
                write_disposition=disposition,
                source_format=fileformat
            )
        else:
            # create a table using schema
            match fileformat:
                case 'NEWLINE_DELIMITED_JSON':
                    config = LoadJobConfig(
                        schema=table_schema,
                        ignore_unknown_values=True,
                        write_disposition=disposition,
                        source_format=fileformat
                    )
                case 'PARQUET':
                    parquet_options = ParquetOptions()
                    parquet_options.enable_list_inference = True
                    config = LoadJobConfig(
                        schema=table_schema,
                        write_disposition=disposition,
                        parquet_options=parquet_options,
                        source_format=fileformat
                    )
                case 'CSV':
                    config = LoadJobConfig(
                        schema=table_schema,
                        skip_leading_rows=1,
                        write_disposition=disposition,
                        source_format=fileformat,
                        field_delimiter=field_delimiter
                    )
        return config

    def load_to_bq_uri(self, dataset_name: str, table_name: str, disposition: Union[WriteDisposition, str],
                       fileformat: str,
                       uri: str, field_delimiter: str, autodetect: bool = False, schema: list = None):
        """
        This function loads data from uri provided
        :param dataset_name: name of dataset
        :param table_name: name of table
        :param disposition: load method to table
        :param fileformat: file format of file
        :param uri: uri of the file
        :param field_delimiter: field delimiter
        :param autodetect: auto-detect schema check
        :param schema: table schema
        """
        table = self.get_table(dataset_name, table_name)
        if not schema and table:
            schema = table.schema
        config = self.get_loadjobconfig(disposition, fileformat, autodetect, schema, field_delimiter)
        log.info("loading data to table %s.%s", dataset_name, table_name)
        load_job = self.client.load_table_from_uri(
            source_uris=uri,
            destination=f'{dataset_name}.{table_name}',
            job_config=config
        )
        load_job.result()
        if load_job.state == "DONE":
            log.info("Load job successful")

    def delete_bq_table(self, project_name: str, dataset_name: str, table_name: str, not_found_ok: bool) -> None:
        """
        This method deletes the specified bigquery table.

        :param project_name: google project name
        :param dataset_name: bigquery dataset name
        :param table_name: bigquery table name
        :param not_found_ok: tells if table not found should raise error or not

        :return:
        """
        full_table_name = f"{project_name}.{dataset_name}.{table_name}"
        log.info("Deleting table %s", full_table_name)
        self.client.delete_table(full_table_name, not_found_ok=not_found_ok)

    def execute_bq_query(self, query: str) -> RowIterator:
        """
        This function executes query passed
        :param query: query string
        """
        log.info("executing query %s", query)
        query_job = self.client.query(query)
        results = query_job.result()
        if query_job.state == "DONE":
            log.info("Query job successful")
        return results
