import datetime
import os
from airflow import DAG
from airflow.models import Variable
from airflow.operators.dummy_operator import DummyOperator
from airflow.providers.cncf.kubernetes.operators import kubernetes_pod as kubernetes_pod_operator
from airflow.utils.trigger_rule import TriggerRule

namespace = os.environ["K_NAMESPACE"]
service_account_name = os.environ["KSA_NAME"]
gcp_project_id = os.environ['gcp_project_id']
image_repo_location = os.environ["IMAGE_REPO_LOCATION"]


# this gives ability to override image tag from airflow variables
try:
    tag = Variable.get("DOCKER_IMAGE_TAG")
except:
    tag = os.environ["DOCKER_IMAGE_TAG"]

dag_id = "external_source_to_gcs_dag"
args = {"owner": "airflow", "retries": 7, "retry_delay": datetime.timedelta(minutes=5)}
tags = ["midas_pipeline","sftp"]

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

data_downloader_image = f"{image_repo_location}/external_source_to_gcs:{tag}"
data_downloader_script_path = "./src/main.py"

data_downloader = kubernetes_pod_operator.KubernetesPodOperator(
    task_id="data_downloader",
    name="data_downloader",
    startup_timeout_seconds=300,
    namespace=namespace,
    image=data_downloader_image,
    service_account_name=service_account_name,
    image_pull_policy="Always",
    cmds=["python3", data_downloader_script_path],
    arguments=[
        "--source", "{{dag_run.conf['source']}}",
        "--project_id", gcp_project_id,
        "--output_bucket", "{{dag_run.conf['output_bucket']}}",
        "--output_folder_path", "{{dag_run.conf['output_folder_path']}}",
        "--details", "{{dag_run.conf['details']}}"
    ],
    get_logs=True,
    in_cluster=True,
    is_delete_operator_pod=True,
    dag=dag,
    trigger_rule=TriggerRule.ALL_SUCCESS,
)

start >> data_downloader >> end
