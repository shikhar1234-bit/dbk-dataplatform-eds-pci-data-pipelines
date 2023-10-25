# bigquery_loader

## Introduction
This container is for loading data to target table from gcs to bigquery as per different load_strategy
- merge - Update an existing row if a specified value already exists in a table, and insert a new row if the specified value doesn't already exist
- overwrite - Delete everything and write the new data
- append - Insert the new data
It uses a staging table in between for loading data to target table.

## Usage
Following are the command line arguments required for running the container 
- STAGING_DETAILS - staging table details
- TARGET_DETAILS - target table details
- BUCKET_NAME - Bucket for staging data
- STAGING_FILE_PATH - Staging file path
- PROJECT_NAME - GCP project name which has the above bucket and the file.
For more information about above arguments, check config in file config/firestore/eds-loan-director.json


### Local Usage
- Create virtual environment for python.
- Change Directory to project root dir (dbk-dataplatform-eds-data-pipelines)
- Install requirements.txt in the virtual environment by running command (pip install -r containers/bigquery_loader/requirements.txt)
- Add commons code in python path by running following command. 
- export PYTHONPATH=`pwd`:$PYTHONPATH
- Run following sample command to run bigquery_loader code
- python containers/bigquery_loader/src/main.py
- Provide the arguments required by bigquery_loader

### Cloud Usage
- The bigquery_loader should run as part of dag in GCP cloud composer. The dags file will be present in location <project_root>/dags
- The bigquery_loader image need to be placed in the GCR and the dag has to be added in the cloud composer.
- Once added, user can manually trigger the DAG providing the arguments.


