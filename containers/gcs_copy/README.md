# gcs_copy

## Introduction
This is a generic container for copying file from one bucket to another bucket.

## Usage
Following are the command line arguments required for running the container 
- SOURCE_BUCKET_NAME - Source bucket from which file will be copied
- SOURCE_BLOB_NAME - Source file path
- TARGET_BUCKET_NAME - Target bucket to which file will be copied
- TARGET_BLOB_NAME - Target file path

### Local Usage
- Create virtual environment for python.
- Change Directory to project root dir (dbk-dataplatform-eds-data-pipelines)
- Install requirements.txt in the virtual environment by running command (pip install -r containers/gcs_copy/requirements.txt)
- Add commons code in python path by running following command. 
- export PYTHONPATH=`pwd`:$PYTHONPATH
- Run following sample command to run gcs_copy code
- python containers/gcs_copy/src/main.py --SOURCE_BUCKET_NAME=dbk-sre-streamingapi-1575-us-cfs --SOURCE_BLOB_NAME=landing/acct/2023-07-06/rcf_acct_07052023.txt --TARGET_BUCKET_NAME=demo-simulator --TARGET_BLOB_NAME=test-files/rcf_acct_07052023.txt



### Cloud Usage
- The gcs_copy should run as part of dag in GCP cloud composer. The dags file will be present in location <project_root>/dags
- The gcs_copy image need to be placed in the GCR and the dag has to be added in the cloud composer.
- Once added, user can manually trigger the DAG providing the arguments.

