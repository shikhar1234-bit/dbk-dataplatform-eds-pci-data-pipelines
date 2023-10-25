# postprocessor

## Introduction
This container modifies the input tabular data in a format which can be loaded into the final Bigquery Table. This includes
- Casting columns types
- Adding metadata columns like (archive_file_path)
- Adding any other static columns
- Reading data from one format and writing into another format suitable to load into Bigquery

## Usage
Following are the command line arguments required for running the container 
- input_bucket - Bucket where input file is present
- input_file_path - Input file path
- output_bucket - Bucket where output file will be written
- output_file_path - Output file path
- post_process_config - post process config. For more information check file (config/firestore/eds-digital-banking.json)


### Local Usage
- Create virtual environment for python.
- Change Directory to project root dir (dbk-dataplatform-eds-data-pipelines)
- Install requirements.txt in the virtual environment by running command (pip install -r containers/postprocessor/requirements.txt)
- Add commons code in python path by running following command. 
- export PYTHONPATH=`pwd`:$PYTHONPATH
- Run following sample command to run postprocessor code
- python containers/postprocessor/src/main.py
- Provide the arguments required by postprocessor

### Cloud Usage
- The postprocessor should run as part of dag in GCP cloud composer. The dags file will be present in location <project_root>/dags
- The postprocessor image need to be placed in the GCR and the dag has to be added in the cloud composer.
- Once added, user can manually trigger the DAG providing the arguments.


