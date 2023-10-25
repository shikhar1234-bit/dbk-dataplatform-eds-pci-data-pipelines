# preprocessor

## Introduction
This container is used to perform preprocessing tasks.
Preprocessing inscludes any task which can bring data into tabular structure.
This can include
- Unzipping files
- Removing unnecessary rows


## Usage
Following are the command line arguments required for running the container 
- PROCESSING_TASKS - List of tasks which needs to be performed. This need to be in JSON structure. For more details check firestore config file for loan director in location config/firestore/eds-loan-director.json
- BUCKETNAME - bucket name where landing file will be read and processed file will be written
- LANDING_FILEPATH - Input file path
- PROCESSED_FILEPATH - Output file path


### Local Usage
- Create virtual environment for python.
- Change Directory to project root dir (dbk-dataplatform-eds-data-pipelines)
- Install requirements.txt in the virtual environment by running command (pip install -r containers/preprocessor/requirements.txt)
- Add commons code in python path by running following command. 
- export PYTHONPATH=`pwd`:$PYTHONPATH
- Run following sample command to run preprocessor code
- python containers/preprocessor/src/main.py
- Provide the arguments required by preprocessor

### Cloud Usage
- The preprocessor should run as part of dag in GCP cloud composer. The dags file will be present in location <project_root>/dags
- The preprocessor image need to be placed in the GCR and the dag has to be added in the cloud composer.
- Once added, user can manually trigger the DAG providing the arguments.

