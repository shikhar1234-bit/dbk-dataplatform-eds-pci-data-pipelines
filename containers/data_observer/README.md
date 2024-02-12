# data_observer

## Introduction
This container is used for loading failure logs into midas-cloud-logging table while monitoring vendor data. We have following failure loggers:
Missing_Files - Used to find any missing file for a particular date in vendor bucket

## Parameters
Following are the command line arguments passed to run the container 
-PROJECT_NAME - name of the project
-DATE - file date
-VENDOR_BUCKET - name of the vendor bucket
-HOURLY_DATA_SOURCES - hourly data sources in a bucket
-FAILURE_LOGGERS - list of failure loggers to process.


### Local Usage
- Create virtual environment for python.
- Change Directory to project root dir (dbk-dataplatform-eds-data-pipelines)
- Install requirements.txt in the virtual environment by running command (pip install -r containers/bigquery_loader/requirements.txt)
- Add commons code in python path by running following command. 
- export PYTHONPATH=`pwd`:$PYTHONPATH
- Run following sample command to run data_observer code
- python containers/data_observer/src/main.py
- Provide the arguments required by data_observer

### Cloud Usage
- The data_observer should run as part of dag in GCP cloud composer. The dags file will be present in location <project_root>/dags
- The data_observer image need to be placed in the GCR and the dag has to be added in the cloud composer.
- Once added, user can manually trigger the DAG providing the arguments.


