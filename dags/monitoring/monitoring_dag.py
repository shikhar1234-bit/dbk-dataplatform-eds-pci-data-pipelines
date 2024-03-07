import datetime
import json
import os
from airflow import DAG
from airflow.operators.dummy_operator import DummyOperator
from airflow.utils.trigger_rule import TriggerRule
from airflow.models import Variable
from airflow.providers.cncf.kubernetes.operators import kubernetes_pod as kubernetes_pod_operator


# CONSTANTS
GCP_PROJECT_ID = os.environ.get('GCP_PROJECT')
DAG_SCHEDULE = "0 0 * * *"
GOOGLE_CLOUD_DEFAULT = 'google_cloud_default'
DATE = "{{ ( ( data_interval_start + macros.dateutil.relativedelta.relativedelta(days=-1) ).strftime('%Y-%m-%d') ) }}"
VENDOR_BUCKETS_INFO = [
    {
        "name": '{PROJECT_ID}-us-dna-data',
        "prefix": "landing/",
        "delimiter": "/",
        'vendor_name': 'DNA',
        'vendor_type': 'CORE',
    },
    {
        "name": '{PROJECT_ID}-us-visa-dps-data',
        "prefix": "landing/",
        "delimiter": "/",
        'vendor_name': 'VISA',
        'vendor_type': 'CARD PROCESSOR',
    },
    {
        "name": '{PROJECT_ID}-us-pscu-data',
        "prefix": "landing/",
        "delimiter": "/",
        'vendor_name': 'PSCU',
        'vendor_type': 'CARD PROCESSOR',
    }
]
namespace = os.environ["K_NAMESPACE"]
service_account_name = os.environ["KSA_NAME"]
image_repo_location = os.environ["IMAGE_REPO_LOCATION"]

# this gives ability to override image tag from airflow variables
try:
    tag = Variable.get("DOCKER_IMAGE_TAG")
except:
    tag = os.environ["DOCKER_IMAGE_TAG"]

dag_id = "monitoring_dag"
args = {"owner": "airflow", "retries": Variable.get("DAG_RETRIES", 7), "retry_delay": datetime.timedelta(minutes=5)}
tags = ["midas_pipeline", "monitoring"]
dag = DAG(
    dag_id=dag_id,
    start_date=datetime.datetime(2023, 1, 1),
    catchup=False,
    schedule=DAG_SCHEDULE,
    default_args=args,
    tags=tags,
)

start = DummyOperator(task_id="Start", dag=dag)
end = DummyOperator(task_id="End", trigger_rule=TriggerRule.ALL_SUCCESS, dag=dag)

monitoring_image = f"{image_repo_location}/data_observer:{tag}"
archive_script_path = "./src/main.py"


monitoring_task = kubernetes_pod_operator.KubernetesPodOperator(
    task_id=f"monitoring_task",
    name=f"monitoring_task",
    startup_timeout_seconds=300,
    namespace=namespace,
    image=monitoring_image,
    service_account_name=service_account_name,
    image_pull_policy="Always",
    cmds=["python3", archive_script_path],
    arguments=[
        "--PROJECT_NAME", GCP_PROJECT_ID,
        "--DATE", DATE,
        "--VENDOR_BUCKETS_INFO", json.dumps(VENDOR_BUCKETS_INFO)
    ],
    get_logs=True,
    in_cluster=True,
    is_delete_operator_pod=True,
    dag=dag,
    trigger_rule=TriggerRule.ALL_SUCCESS,
)
start >> monitoring_task >> end
