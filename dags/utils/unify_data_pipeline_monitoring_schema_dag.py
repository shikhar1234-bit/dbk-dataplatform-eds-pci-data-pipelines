import datetime
import logging
from airflow import DAG
from airflow.models import Variable
from airflow.operators.dummy_operator import DummyOperator
from airflow.utils.trigger_rule import TriggerRule
from airflow.operators.python import PythonOperator
from google.cloud import logging as cloud_logging


dag_id = "dummy_data_ingestion_dag"
args = {"owner": "airflow", "retries": Variable.get("DAG_RETRIES", 7), "retry_delay": datetime.timedelta(minutes=5)}
tags = ["pci_pipeline", "dummy_data"]

dag = DAG(
    dag_id=dag_id,
    start_date=datetime.datetime(2023, 1, 1),
    catchup=False,
    schedule=None,
    tags=tags,
    default_args=args
)
start = DummyOperator(task_id="Start", dag=dag)
end = DummyOperator(task_id="end_task", trigger_rule=TriggerRule.ALL_SUCCESS, dag=dag)
cloud_logging_client = cloud_logging.Client()
LOGGER_NAME = "pci-cloud-logging"
cloud_logger = cloud_logging_client.logger(LOGGER_NAME)


# Define a Python function to ingest dummy data into logging table
def log_data():
    logging.info("inserting record to cloud logger")
    cloud_logger.log_struct(
        {
            "workflow_identifier": "NONE",
            "status": "NONE",
            "vendor_name": "DUMMY",
            "vendor_type": "NONE",
            "component": "NONE",
            "processing_state": "NONE",
            "datasource_name": "NONE",
            "file_path": "NONE",
            "time_taken_in_seconds": 0,
            "details": {
                "file_size": 0,
                "file_created_timestamp": "1970-01-01 00:00:00.000000",
                "records_upserted_in_table": 0,
                "table_name": "NONE",
                "file_date": "1970-01-01"
            },
            "error": {
                "message": "NONE",
                "stacktrace": "NONE",
                "code": "NONE"
            }
        }
    )

    logging.info("record inserted in cloud logger")


log_dummy_monitoring_record = PythonOperator(
    task_id="log_data",
    python_callable=log_data,
    provide_context=True,
    dag=dag,
)

start >> log_dummy_monitoring_record >> end
