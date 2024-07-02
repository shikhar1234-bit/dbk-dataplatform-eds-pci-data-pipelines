from airflow.providers.google.cloud.operators import dataproc
from airflow.models import Variable
import os

gcp_project_id = os.getenv("GCP_PROJECT")

def get_dataproc_spark_config() -> dataproc.ClusterGenerator:
    """
    This function generates spark cluster configuration
    """
    return dataproc.ClusterGenerator(
        project_id=gcp_project_id,
        image_version="2.1-debian11",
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