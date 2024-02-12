import datetime
import os
import json
from airflow import DAG
from airflow.models import Variable
from airflow.operators.dummy_operator import DummyOperator
from airflow.providers.cncf.kubernetes.operators import kubernetes_pod as kubernetes_pod_operator
from airflow.utils.trigger_rule import TriggerRule
from airflow.providers.google.cloud.operators import dataproc
from airflow.models import Pool
from airflow.operators.python_operator import PythonOperator
from google.cloud import storage

namespace = os.environ["K_NAMESPACE"]
service_account_name = os.environ["KSA_NAME"]
gcp_project_id = os.getenv("GCP_PROJECT")
unique_cluster_name = f"dataproc-cluster-{gcp_project_id}"
image_repo_location = os.environ["IMAGE_REPO_LOCATION"]
cluster_region = os.environ["GCE_REGION"]
# Create a pool
pool_name = 'midas-dataproc-pool'
pool = Pool(pool=pool_name)
# this gives ability to override imnage tag from airflow variables
try:
    tag = Variable.get("DOCKER_IMAGE_TAG")
except:
    tag = os.environ["DOCKER_IMAGE_TAG"]

CLUSTER_CONFIG = dataproc.ClusterGenerator(
    project_id=gcp_project_id,
    image_version="2.1-debian11",
    service_account=f"composer2-worker@{gcp_project_id}.iam.gserviceaccount.com",
    master_machine_type=Variable.get("DATAPROC_MASTER_MACHINE_TYPE", "n2-standard-4"),
    worker_machine_type=Variable.get("DATAPROC_WORKER_MACHINE_TYPE", "n2-standard-2"),
    num_masters=int(Variable.get("DATAPROC_MASTER_NUM_INSTANCES", 1)),
    num_workers=int(Variable.get("DATAPROC_WORKER_NUM_INSTANCES", 2)),
    subnetwork_uri=os.getenv("SUBNETWORK_URI"),
    internal_ip_only=True,
    idle_delete_ttl=600
).make()

dag_id = "pscu_pci_dag"
args = {"owner": "airflow", "retries": Variable.get("DAG_RETRIES", 7), "retry_delay": datetime.timedelta(minutes=5)}
tags = ["midas_pipeline", "pscu_pci"]

dag = DAG(
    dag_id=dag_id,
    start_date=datetime.datetime(2023, 1, 1),
    catchup=False,
    schedule=None,
    tags=tags,
    default_args=args
)
dag.pool = pool  # Set the pool for the DAG
start = DummyOperator(task_id="Start", dag=dag)
end = DummyOperator(task_id="end_task", trigger_rule=TriggerRule.ALL_SUCCESS, dag=dag)


# download file
def copy_file(source_bucket_name, folder_path, file_format, target_bucket_name, target_file_path):
    # Initialize the GCS client
    try:
        storage_client = storage.Client()
        source_bucket = storage_client.bucket(source_bucket_name)
        target_bucket = storage_client.bucket(target_bucket_name)
        # Check if the _SUCCESS file exists in the folder
        success_blob = source_bucket.blob(f"{folder_path}/_SUCCESS")
        if not success_blob.exists():
            raise Exception("_SUCCESS file does not exist.")

        # List all objects in the folder
        blobs = list(source_bucket.list_blobs(prefix=folder_path))
        cnt = 0
        folder_path = f"{folder_path}/"
        file_extension = f".{file_format.lower()}"
        source_blob = None
        for blob in blobs:
            if blob.name == folder_path:
                continue
            elif blob.name != success_blob.name and blob.name.endswith(file_extension):
                source_blob = blob
            cnt += 1
        if cnt != 2:
            raise Exception(f"There should be only one data file in staging folder, got {cnt-1}")
        source_bucket.copy_blob(source_blob, target_bucket, target_file_path)
    except Exception as e:
        raise Exception(f"Error in copying file: {e}")


# Define a Python function to rename spark written file
def rename_and_copy_file(**kwargs):
    source_bucket_name = kwargs['dag_run'].conf.get('target_bucket_name')
    staging_file_path = kwargs['dag_run'].conf.get('staging_file_path')
    target_bucket_name = kwargs['dag_run'].conf.get('target_bucket_name')
    target_file_path = kwargs['dag_run'].conf.get('target_file_path')
    file_format = json.loads(kwargs['dag_run'].conf.get('post_process_config')).get('output_data').get('format')
    # rename and copy  file
    try:
        copy_file(source_bucket_name, staging_file_path, file_format, target_bucket_name, target_file_path)
    except Exception as e:
        raise Exception(f"Error uploading modified data: {e}")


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

preprocessor_image = f"{image_repo_location}/preprocessor:{tag}"
preprocessor_script_path = "./src/main.py"

run_preprocessor = kubernetes_pod_operator.KubernetesPodOperator(
    task_id="preprocessor_task",
    name="preprocessor_task",
    startup_timeout_seconds=300,
    namespace=namespace,
    image=preprocessor_image,
    service_account_name=service_account_name,
    image_pull_policy="Always",
    cmds=["python3", preprocessor_script_path],
    arguments=[
        "--BUCKET_NAME", "{{dag_run.conf['bucket_name']}}",
        "--LANDING_FILEPATH", "{{dag_run.conf['landing_file_path']}}",
        "--PROCESSED_FILEPATH", "{{dag_run.conf['processed_file_path']}}",
        "--PROCESSING_TASKS", "{{dag_run.conf['pre_process_config']}}"
    ],
    get_logs=True,
    in_cluster=True,
    is_delete_operator_pod=True,
    dag=dag,
    trigger_rule=TriggerRule.ALL_SUCCESS,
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
                "--post_process_config", "{{dag_run.conf['post_process_config']}}",
            ]
        }
    },
    region=cluster_region,
    dag=dag,
    project_id=gcp_project_id,
    pool=pool_name
)
rename_and_copy_file = PythonOperator(
    task_id="rename_and_copy_file",
    python_callable=rename_and_copy_file,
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
        "--TARGET_FILE_PATH", "{{dag_run.conf['target_file_path']}}",
        "--LOGGING_CONFIG", "{{dag_run.conf['logging_config']}}"
    ],
    get_logs=True,
    in_cluster=True,
    is_delete_operator_pod=True,
    dag=dag,
    trigger_rule=TriggerRule.ALL_SUCCESS,
)

start >> run_archive >> run_preprocessor >> create_dataproc_cluster >> run_dataproc_spark >> rename_and_copy_file >> pii_pci_checker >> end