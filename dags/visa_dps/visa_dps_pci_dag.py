import datetime
import tempfile
import os
import json
from airflow import DAG
from airflow.operators.dummy_operator import DummyOperator
from airflow.operators.python_operator import PythonOperator
from airflow.utils.trigger_rule import TriggerRule
from airflow.models import Variable
from google.cloud import storage
from airflow.providers.google.cloud.operators import dataproc
from airflow.models import Pool
from airflow.providers.cncf.kubernetes.operators import kubernetes_pod as kubernetes_pod_operator

namespace = os.environ["K_NAMESPACE"]
service_account_name = os.environ["KSA_NAME"]
gcp_project_id = os.getenv("GCP_PROJECT")
unique_cluster_name = f"dataproc-cluster-{gcp_project_id}"
image_repo_location = os.environ["IMAGE_REPO_LOCATION"]
cluster_region = os.environ["GCE_REGION"]

# Create a pool
pool_name = 'midas-dataproc-pool'
pool = Pool(pool=pool_name)
# this gives the ability to override the image tag from airflow variables
try:
    tag = Variable.get("DOCKER_IMAGE_TAG")
except:
    tag = os.environ["DOCKER_IMAGE_TAG"]

CLUSTER_CONFIG = dataproc.ClusterGenerator(
        project_id=gcp_project_id,
        image_version='2.1-debian11',
        service_account=f"composer2-worker@{gcp_project_id}.iam.gserviceaccount.com",
        master_machine_type=Variable.get("DATAPROC_MASTER_MACHINE_TYPE", "n2-standard-4"),
        worker_machine_type=Variable.get("DATAPROC_WORKER_MACHINE_TYPE", "n2-standard-2"),
        num_masters=int(Variable.get("DATAPROC_MASTER_NUM_INSTANCES", 1)),
        num_workers=int(Variable.get("DATAPROC_WORKER_NUM_INSTANCES", 2)),
        metadata={"PIP_PACKAGES": "jsonschema==4.17.3 google-cloud-bigquery==3.6.0 "
                                "google-cloud-storage==2.7.0"
                },
        subnetwork_uri=os.getenv("SUBNETWORK_URI"),
        internal_ip_only=True,
        idle_delete_ttl=600
    ).make()

dag_id = "visa_dps_pci_dag"
args = {"owner": "airflow", "retries": Variable.get("DAG_RETRIES", 7), "retry_delay": datetime.timedelta(minutes=5)}
tags = ["pci", "visa_dps"]

# Define your DAG
dag = DAG(
    dag_id=dag_id,
    start_date=datetime.datetime(2023, 9, 16),
    catchup=False,
    schedule=None,
    default_args=args,
    tags=tags,
)
dag.pool = pool  # Set the pool for the DAG


def download_file(bucket_name, source_blob_name):
    """Download a file from Google Cloud Storage and return its content."""
    try:
        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(source_blob_name)
        return blob.download_as_text()
    except Exception as e:
        raise Exception(f"Error downloading file: {e}")


def download_csv_and_save_to_temp_file(bucket_name, file_format, folder_path, kwargs):
    # Initialize the GCS client
    try:
        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)

        # Check if the _SUCCESS file exists in the folder
        success_blob = bucket.blob(f"{folder_path}/_SUCCESS")
        if not success_blob.exists():
            raise Exception("_SUCCESS file does not exist.")

        # List all objects in the folder
        blobs = list(bucket.list_blobs(prefix=folder_path))
        cnt = 0
        folder_path = f"{folder_path}/"
        file_extension = f".{file_format.lower()}"
        source_blob = None
        for blob in blobs:
            if blob.name == folder_path:
                continue
            elif blob.name != success_blob.name and blob.name.endswith(file_extension):
                source_blob = blob
                kwargs['ti'].xcom_push(key='source_blob', value=source_blob.name)
            cnt += 1
        if cnt != 2:
            raise Exception(f"There should be only one data file in staging folder, got {cnt-1}")

        # download the data file(s) in the folder
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False, mode='wb', suffix=file_extension) as temp_file:
            # Download the CSV file content and write it to the temporary file
            source_blob.download_to_file(temp_file)
        # Return the path to the temporary file
        return temp_file.name
    except Exception as e:
        raise Exception(f"Error downloading {file_format} file: {e}")


# Define a Python function to process and push data to XCom
def extract_header_and_trailer_records(**kwargs):
    bucket_name = kwargs['dag_run'].conf.get('bucket_name')
    landing_file_path = kwargs['dag_run'].conf.get('landing_file_path')
    processed_file_path = kwargs['dag_run'].conf.get('processed_file_path')

    text_data = download_file(bucket_name, landing_file_path)

    lines = [line.strip() for line in text_data.split('\n') if line.strip()]

    data = []
    headers = []
    trailers = []

    # Iterate through lines to separate headers, trailers, and data
    for line in lines:
        if line.startswith('H'):
            headers.append(line)
        elif line.startswith('T'):
            trailers.append(line)
        else:
            data.append(line)

    # Join headers and trailers to single strings
    headers = '\n'.join(headers)
    trailers = '\n'.join(trailers)
    data = '\n'.join(data)

    # Get blob for storing the modified data and upload to GCS
    try:
        processed_blob = storage.Client().bucket(bucket_name).blob(processed_file_path)
        processed_blob.upload_from_string(data)
    except Exception as e:
        raise Exception(f"Error uploading processed data: {e}")

    kwargs['ti'].xcom_push(key='headers', value=headers)
    kwargs['ti'].xcom_push(key='trailers', value=trailers)


# Define a Python function to add header/trailer and print the modified data
def attach_header_and_trailer_records(**kwargs):
    source_bucket_name = kwargs['dag_run'].conf.get('target_bucket_name')
    target_bucket_name = kwargs['dag_run'].conf.get('target_bucket_name')
    staging_file_path = kwargs['dag_run'].conf.get('staging_file_path')
    target_file_path = kwargs['dag_run'].conf.get('target_file_path')
    file_format = json.loads(kwargs['dag_run'].conf.get('post_process_config')).get('output_data').get('format')

    headers = kwargs['ti'].xcom_pull(key='headers')
    trailers = kwargs['ti'].xcom_pull(key='trailers')

    # Download the processed text file
    temp_csv_file_path = download_csv_and_save_to_temp_file(source_bucket_name, file_format, staging_file_path, kwargs)

    # Initialize an empty string for modified data
    modified_data = headers + '\n'

    # Read the CSV content from the temporary file
    with open(temp_csv_file_path, 'r') as temp_csv_file:
        for line in temp_csv_file:
            modified_data += line

    modified_data += trailers

    target_blob = storage.Client().bucket(target_bucket_name).blob(target_file_path)
    try:
        target_blob.upload_from_string(modified_data)
    except Exception as e:
        raise Exception(f"Error uploading modified data: {e}")


start = DummyOperator(task_id="Start", dag=dag)
end = DummyOperator(task_id="end_task", trigger_rule=TriggerRule.ALL_SUCCESS, dag=dag)

archive_image = f"{image_repo_location}/gcs_copy:{tag}"
archive_script_path = "./src/main.py"

run_archive = kubernetes_pod_operator.KubernetesPodOperator(
    task_id="archive_task",
    name="archive_task",
    startup_timeout_seconds=300,
    namespace=namespace,
    image=archive_image,
    service_account_name=service_account_name,
    image_pull_policy="Always",
    cmds=["python3", archive_script_path],
    arguments=[
        "--SOURCE_BUCKET_NAME", "{{dag_run.conf['bucket_name']}}",
        "--SOURCE_BLOB_NAME", "{{dag_run.conf['landing_file_path']}}",
        "--TARGET_BUCKET_NAME", "{{dag_run.conf['bucket_name']}}",
        "--TARGET_BLOB_NAME", "{{dag_run.conf['archive_file_path']}}"
    ],
    get_logs=True,
    in_cluster=True,
    is_delete_operator_pod=True,
    dag=dag,
    trigger_rule=TriggerRule.ALL_SUCCESS,
)

extract_header_and_trailer_records = PythonOperator(
    task_id="extract_header_and_trailer_records",
    python_callable=extract_header_and_trailer_records,
    provide_context=True,
    dag=dag,
)

create_dataproc_cluster = dataproc.DataprocCreateClusterOperator(
    task_id='create_dataproc_cluster',
    cluster_name=unique_cluster_name,
    cluster_config=CLUSTER_CONFIG,
    region=cluster_region,
    dag=dag
)

run_dataproc_spark = dataproc.DataprocSubmitJobOperator(
    task_id='run_dataproc_spark',
    job={
        'reference': {'project_id': gcp_project_id},
        'placement': {'cluster_name': unique_cluster_name},
        'pyspark_job': {
            'main_python_file_uri': f"gs://{gcp_project_id}-us-pyspark-jobs/src/spark_job.py",
            'python_file_uris': [
                f"gs://{gcp_project_id}-us-pyspark-jobs/src/data_transformer",
                f"gs://{gcp_project_id}-us-pyspark-jobs/commons"],
            'args': [
                "--input_bucket", "{{dag_run.conf['bucket_name']}}",
                "--input_file_path", "{{ dag_run.conf['processed_file_path']}}",
                "--output_bucket", "{{dag_run.conf['target_bucket_name']}}",
                "--output_file_path", "{{dag_run.conf['staging_file_path']}}",
                "--post_process_config", "{{dag_run.conf['post_process_config']}}"
            ]
        }
    },
    region=cluster_region,
    project_id=gcp_project_id,
    pool=pool_name,
    dag=dag
)

attach_header_trailer_records = PythonOperator(
    task_id="attach_header_trailer_records",
    python_callable=attach_header_and_trailer_records,
    provide_context=True,
    dag=dag,
)

pii_pci_checker_image = f"{image_repo_location}/pii_pci_checker:{tag}"
pii_pci_checker_script_path = "./src/main.py"

pii_pci_checker = kubernetes_pod_operator.KubernetesPodOperator(
    task_id="pii_pci_checker",
    name="pii_pci_checker",
    startup_timeout_seconds=300,
    namespace=namespace,
    image=pii_pci_checker_image,
    service_account_name=service_account_name,
    image_pull_policy="Always",
    cmds=["python3", pii_pci_checker_script_path],
    arguments=[
        "--PROJECT_NAME", gcp_project_id,
        "--CLOUDDLP_CONFIG", "{{dag_run.conf['clouddlp_config']}}",
        "--BUCKET_NAME", "{{dag_run.conf['target_bucket_name']}}",
        "--TARGET_FILE_PATH", "{{ti.xcom_pull(task_ids='attach_header_trailer_records',key='source_blob')}}",
        "--LOGGING_CONFIG", "{{dag_run.conf['logging_config']}}"
    ],
    get_logs=True,
    in_cluster=True,
    is_delete_operator_pod=True,
    dag=dag,
    trigger_rule=TriggerRule.ALL_SUCCESS,
)



start >> run_archive >> extract_header_and_trailer_records >> create_dataproc_cluster >> run_dataproc_spark >> attach_header_trailer_records >> pii_pci_checker >> end
