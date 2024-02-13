from airflow import DAG
from airflow.operators.dummy_operator import DummyOperator
from airflow.operators import python_operator
from airflow.utils.trigger_rule import TriggerRule
from airflow.models import Variable
import datetime
from google.cloud import storage
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

storage_client = storage.Client()

dag_id = "adhoc_file_copy"
args = {"owner": "airflow", "retries": Variable.get("DAG_RETRIES", 7), "retry_delay": datetime.timedelta(minutes=5)}
tags = ["adhoc_file_copy", "utility"]
dag = DAG(
    dag_id=dag_id,
    start_date=datetime.datetime(2023, 1, 1),
    catchup=False,
    schedule_interval=None,
    tags=tags,
    default_args=args,
    render_template_as_native_obj=True
)
start = DummyOperator(task_id="Start", dag=dag)
end = DummyOperator(task_id="end_task", trigger_rule=TriggerRule.ALL_SUCCESS, dag=dag)


def copy_file(source_bucket_name: str, source_blob_name: str, target_bucket_name: str, target_blob_name: str) -> None:
    """
    Copy the object from source bucket to destination bucket.

    :param source_bucket_name: Name of the source bucket
    :param source_blob_name: Source file path
    :param target_bucket_name: Name of the destination bucket
    :param target_blob_name: Destination file path
    :return:
    """
    source_bucket = storage_client.bucket(source_bucket_name)
    source_blob = source_bucket.blob(source_blob_name)
    target_bucket = storage_client.bucket(target_bucket_name)
    logger.info("Trying to copy blob %s in bucket %s to blob %s in bucket %s", source_blob_name,
                source_bucket_name, target_blob_name, target_bucket_name)
    blob_copy = source_bucket.copy_blob(source_blob, target_bucket, target_blob_name)
    logger.info("Blob %s in bucket %s copied to blob %s in bucket %s", source_blob_name, source_bucket_name,
                blob_copy.name, target_bucket_name)


def copy_directory(source_bucket_name: str, source_path: str, target_bucket_name: str, target_path: str,
                   dry_run: bool) -> None:
    """
    Copy the object from source bucket to destination bucket.

    :param source_bucket_name: Name of the source bucket
    :param source_path: Source directory path
    :param target_bucket_name: Name of the destination bucket
    :param target_path: Destination directory path
    :param dry_run: If dry run true, does not actually copy files.
    :return:
    """
    logger.info("Trying to copy files from directory gs://%s/%s to gs://%s/%s", source_bucket_name, source_path,
                target_bucket_name, target_path)
    source_blobs = storage_client.list_blobs(source_bucket_name, prefix=source_path)
    for source_blob in source_blobs:
        if not source_blob.name.endswith("/"):
            target_blob_name = f"{target_path}{source_blob.name[len(source_path):]}"
            if dry_run:
                print(
                    f"Copy file from location gs://{source_bucket_name}/{source_blob.name} to gs://{target_bucket_name}/{target_blob_name}"
                )
            else:
                copy_file(source_bucket_name, source_blob.name, target_bucket_name, target_blob_name)


def copy(
        source_bucket_name: str,
        source_path: str,
        target_bucket_name: str,
        target_path: str,
        is_directory: bool,
        dry_run: bool
) -> None:
    """
    Copy file/directory from source location to target location

    :param source_bucket_name: Source bucket name
    :param source_path: Source file/directory path
    :param target_bucket_name: Target bucket name
    :param target_path: Target file/directory path
    :param is_directory: Tells if given path is a file path or directory path
    :param dry_run: If dry run true, does not actually copy files.
    :return:
    """
    if is_directory:
        if not source_path.endswith("/"):
            source_path = f"{source_path}/"
        if not target_path.endswith("/"):
            target_path = f"{target_path}/"
        copy_directory(source_bucket_name, source_path, target_bucket_name, target_path, dry_run)
    else:
        if dry_run:
            print(
                f"Copy file from location gs://{source_bucket_name}/{source_path} to gs://{target_bucket_name}/{target_path}"
            )
        else:
            copy_file(source_bucket_name, source_path, target_bucket_name, target_path)


copy_files = python_operator.PythonOperator(
    task_id="copy_files",
    python_callable=copy,
    op_kwargs={"source_bucket_name": "{{dag_run.conf['source_bucket_name']}}",
               "source_path": "{{dag_run.conf['source_path']}}",
               "target_bucket_name": "{{dag_run.conf['target_bucket_name']}}",
               "target_path": "{{dag_run.conf['target_path']}}",
               "is_directory": "{{dag_run.conf['is_directory']}}",
               "dry_run": "{{dag_run.conf['dry_run']}}"
               },
    dag=dag
)

start >> copy_files >> end
