from abc import ABC, abstractmethod
from typing import Tuple, List
from commons.logger import logger

log = logger.get_logger(__name__)
ARCHIVE_FILE_PATH = 'archive_file_path'
FARM_FINGERPRINT = 'FARM_FINGERPRINT'


class LoadStrategy(ABC):
    """
    abstract class for load strategy
    """

    def __init__(self, args, warehouse_manager):
        """
        Initializes args, warehouse manager
        :param args: passed args
        :param warehouse_manager: manager for warehouse service
        """
        self.args = args
        self.target_table_ref = f"`{self.args.PROJECT_NAME}.{self.args.TARGET_DETAILS['dataset_name']}.{self.args.TARGET_DETAILS['table_name']}`"
        self.staging_table_ref = f"`{self.args.PROJECT_NAME}.{self.args.STAGING_DETAILS['dataset_name']}.{self.args.STAGING_DETAILS['table_name']}`"
        self.warehouse_manager = warehouse_manager

    def get_column_val_list(self) -> List[Tuple]:
        """
        This function is used to provide column name corresponding value
        :return: List of Tuples containing column name and column value
        """
        staging_table = self.warehouse_manager.get_table(self.args.STAGING_DETAILS['dataset_name'],
                                                         self.args.STAGING_DETAILS['table_name'])
        target_table = self.warehouse_manager.get_table(self.args.TARGET_DETAILS['dataset_name'],
                                                        self.args.TARGET_DETAILS['table_name'])
        """
        Below lines of code is a hack to solve issue with parquet files.
        For parquet files generated using pandas, we can not load Primitive Repeated (String/Integer/Numeric Repeated type) directly in table.
        It loads them as Record Repeated. Since in the target table we need the original Primitive Repeated type
        we have to do the below conversions.
        Record Repeated -> String Repeated
        Record Repeated -> Integer Repeated etc.
        """
        record_repeated_staging_list = [col.name for col in staging_table.schema if col.mode == 'REPEATED' and col.field_type == 'RECORD']
        primitive_repeated_target_list = [col.name for col in target_table.schema if col.mode == 'REPEATED' and col.field_type != 'RECORD']
        record_to_primitive_col_list = [i for i in record_repeated_staging_list if i in primitive_repeated_target_list]
        record_to_primitive_col_val_list = [(f'`{col}`', f"ARRAY(SELECT * FROM UNNEST({col}))") for col in record_to_primitive_col_list]
        non_record_to_primitive_col_list = [col.name for col in staging_table.schema if col.name not in record_to_primitive_col_list]
        non_record_to_primitive_col_val_list = [(f'`{col}`', f'temp_table.`{col}`') for col in non_record_to_primitive_col_list]
        non_record_to_primitive_col_val_list.append(('`record_load_date_time`', 'CURRENT_TIMESTAMP()'))
        col_val_list = record_to_primitive_col_val_list + non_record_to_primitive_col_val_list
        return col_val_list

    def get_insert_string(self) -> Tuple[str, str]:
        """
        This function is used to return insert string
        :return: query
        """
        col_val_list = self.get_column_val_list()
        col_list = [i[0] for i in col_val_list]
        val_list = [i[1] for i in col_val_list]
        col_string = ', '.join(col_list)
        val_string = ', '.join(val_list)
        return col_string, val_string

    @abstractmethod
    def prepare_query(self) -> str:
        pass


class Overwrite(LoadStrategy):
    """
    class for overwrite load strategy
    """

    def __init__(self, args, warehouse_manager):
        super().__init__(args, warehouse_manager)

    def prepare_query(self) -> str:
        """
        This function is used to prepare overwrite query
        :return: query
        """
        insert_col_string, insert_val_string = self.get_insert_string()
        log.info("truncate target table %s", self.target_table_ref)
        self.warehouse_manager.truncate_table(self.args.PROJECT_NAME, self.args.TARGET_DETAILS['dataset_name'],
                                              self.args.TARGET_DETAILS['table_name'])
        overwrite_query = f"""
        INSERT INTO {self.target_table_ref}
        ({insert_col_string})
        SELECT {insert_val_string}
        FROM {self.staging_table_ref} temp_table;
        """
        log.info("overwrite query %s", overwrite_query)
        return overwrite_query

    @staticmethod
    def get_name() -> str:
        """
        This function returns overwrite
        :return: string
        """
        return 'OVERWRITE'


class Append(LoadStrategy):
    """
    class for append load strategy
    """

    def __init__(self, args, warehouse_manager):
        super().__init__(args, warehouse_manager)

    def get_delete_where_condition_string(self) -> str:
        """
        This function returns delete where condition string
        :return: string
        """
        delete_where_condition = f'target_table.{ARCHIVE_FILE_PATH} = (SELECT distinct {ARCHIVE_FILE_PATH} from {self.staging_table_ref})'
        return delete_where_condition

    def prepare_query(self) -> str:
        """
        This function is used to prepare overwrite query
        :return: query
        """
        delete_where_condition = self.get_delete_where_condition_string()
        insert_col_string, insert_val_string = self.get_insert_string()
        append_query = f"""
        DELETE FROM {self.target_table_ref} target_table WHERE {delete_where_condition};
        INSERT INTO {self.target_table_ref}
        ({insert_col_string})
        SELECT {insert_val_string}
        FROM {self.staging_table_ref} temp_table;
        """
        log.info("append query %s", append_query)
        return append_query

    @staticmethod
    def get_name() -> str:
        """
        This function returns APPEND
        :return: string
        """
        return 'APPEND'


class Merge(LoadStrategy):
    """
    class for merge load strategy
    """

    def __init__(self, args, warehouse_manager):
        super().__init__(args, warehouse_manager)

    def get_farm_fingerprint_string(self) -> str:
        """
        This function returns farm fingerprint string required in query
        :return: string
        """
        staging_table = self.warehouse_manager.get_table(self.args.STAGING_DETAILS['dataset_name'],
                                                         self.args.STAGING_DETAILS['table_name'])
        target_table = self.warehouse_manager.get_table(self.args.TARGET_DETAILS['dataset_name'],
                                                        self.args.TARGET_DETAILS['table_name'])
        nested_col_list = [col.name for col in staging_table.schema if
                           col.mode == 'REPEATED' or col.field_type == 'RECORD']
        non_nested_col_list = [col.name for col in staging_table.schema if col not in nested_col_list]
        non_nested_col_list.remove(ARCHIVE_FILE_PATH)
        farm_fingerprint_list = []
        for col in non_nested_col_list:
            farm_fingerprint_list.append(f'CAST(temp_table.{col} AS STRING)')
        for col in nested_col_list:
            farm_fingerprint_list.append(f'TO_JSON_STRING(temp_table.{col})')
        farm_fingerprint_string = f'FARM_FINGERPRINT(CONCAT({", ".join(farm_fingerprint_list)}))'
        return farm_fingerprint_string

    def get_update_set_string(self) -> str:
        """
        This function returns update case string
        :return: query
        """
        col_val_list = self.get_column_val_list()
        update_set_list = [f'{i[0]} = {i[1]}' for i in col_val_list]
        update_set_string = ', '.join(update_set_list)
        return update_set_string

    def get_on_condition_string(self) -> str:
        """
        This function returns on condition string
        :return: string
        """
        on_condition_list = []
        for key in self.args.TARGET_DETAILS["primary_key"]:
            match key:
                case "FARM_FINGERPRINT":
                    on_condition_list.append(
                        f'target_table.{self.args.TARGET_DETAILS["table_name"]}_farmfingerprint = {self.get_farm_fingerprint_string()}')
                case _:
                    on_condition_list.append(f"target_table.{key} = temp_table.{key}")
        primary_keys_where_condition = ' AND '.join(on_condition_list)
        return primary_keys_where_condition

    def get_update_condition_string(self) -> str:
        """
        This function returns update condition string
        :return: string
        """
        update_key = self.args.TARGET_DETAILS['update_key']
        update_condition = f"target_table.{update_key} < temp_table.{update_key}"
        return update_condition

    def prepare_merge_query(self) -> str:
        """
        This function is used to prepare merge query
        :return: query
        """

        primary_keys_on_condition = self.get_on_condition_string()
        update_set_string = self.get_update_set_string()
        insert_columns_string, insert_values_string = self.get_insert_string()
        if FARM_FINGERPRINT in self.args.TARGET_DETAILS["primary_key"]:
            update_set_string = update_set_string + f', `{self.args.TARGET_DETAILS["table_name"]}_farmfingerprint` = {self.get_farm_fingerprint_string()}'
            insert_columns_string = insert_columns_string + f', `{self.args.TARGET_DETAILS["table_name"]}_farmfingerprint`'
            insert_values_string = insert_values_string + f', {self.get_farm_fingerprint_string()}'
        update_condition = True
        if self.args.TARGET_DETAILS.get("update_key"):
            update_condition = self.get_update_condition_string()
        merge_query = f"""MERGE {self.target_table_ref} target_table
                    USING {self.staging_table_ref} temp_table
                    ON {primary_keys_on_condition}
                    WHEN MATCHED AND {update_condition} THEN
                      UPDATE SET {update_set_string}
                    WHEN NOT MATCHED THEN
                      INSERT ({insert_columns_string}) VALUES ({insert_values_string});
                """
        log.info("merge query %s", merge_query)
        return merge_query

    def get_delete_where_condition_string(self) -> str:
        """
        This function returns delete where condition string
        :return: string
        """
        delete_where_condition = f'target_table.{ARCHIVE_FILE_PATH} = (SELECT distinct {ARCHIVE_FILE_PATH} from {self.staging_table_ref})'
        return delete_where_condition

    def prepare_delete_insert_query(self) -> str:
        """
        This function is used to prepare delete insert query
        :return: query
        """

        delete_where_condition = self.get_delete_where_condition_string()
        insert_col_string, insert_val_string = self.get_insert_string()
        delete_insert_query = f"""
                          DELETE FROM {self.target_table_ref} target_table WHERE {delete_where_condition};
                          INSERT INTO {self.target_table_ref}({insert_col_string}) SELECT {insert_val_string} FROM {self.staging_table_ref} temp_table;
                        """
        log.info("delete insert query %s", delete_insert_query)
        return delete_insert_query

    def prepare_query(self) -> str:
        """
        This function is used to prepare merge strategy query
        :return: query
        """
        primary_keys = 'PROVIDED' if self.args.TARGET_DETAILS.get('primary_key') else 'NOT PROVIDED'
        match primary_keys:
            case 'PROVIDED':
                query = self.prepare_merge_query()
            case 'NOT PROVIDED':
                query = self.prepare_delete_insert_query()
        return query

    @staticmethod
    def get_name() -> str:
        """
        This function returns merge
        :return: string
        """
        return 'MERGE'
