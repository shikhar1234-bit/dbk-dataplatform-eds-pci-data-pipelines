# data_match_tester

## Introduction
This container is used to test data equality based on the configuration provided.
It can support following kind of data matching
- match data between source and destination bigquery table
- match data between source cloud storage file and destination bigquery table

### Usage
Following are the command line arguments required for running the container
- DAG_ID 
- EXCLUDE_COLUMNS
- TEST_STRATEGY
- START_DATE
- END_DATE
- DAYS_GAP
- SOURCE_DETAILS
- TARGET_DETAILS
- FILTERS

### Local Usage
- Create virtual environment for python.
- Change Directory to project root dir (dbk-dataplatform-eds-data-pipelines)
- Install requirements.txt in the virtual environment by running command (pip install -r containers/data_equality_tester/requirements.txt)
- Add commons code in python path by running following command. 
- export PYTHONPATH=`pwd`:$PYTHONPATH
- Run following sample command to run data_equality_tester code
- python containers/data_equality_tester/src/main.py
- Provide the arguments required by data_equality_tester

### Cloud Usage
- The data_equality_tester should run as part of dag in GCP cloud composer. The dags file will be present in location <project_root>/dags
- The data_equality_tester image need to be placed in the GCR and the dag has to be added in the cloud composer.
- Once added, user can manually trigger the DAG providing the arguments.
