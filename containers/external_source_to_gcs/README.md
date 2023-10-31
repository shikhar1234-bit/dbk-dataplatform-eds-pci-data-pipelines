# extrnal_source_to_gcs

## Introduction
This container can download data from any external source and store it in google cloud storage

## Usage
Following are the command line arguments required for running the container 
- output_bucket - Bucket where output file will be written
- output_file_path - Output file path
- source - SFTP or AWS or Azure etc
- project_id - gcp project id where secret keys are stored in secret manager
- details - details about remote input file path, authentication strategy and authentication details to download data from external source

### Cloud Usage
- The extrnal_source_to_gcs should run as part of dag in GCP cloud composer. The dags file will be present in location <project_root>/dags/digital_banking/*.py
- The extrnal_source_to_gcs image need to be placed in the GCR and the dag has to be added in the cloud composer.
- Once added, user can manually trigger the DAG providing the arguments.

## Project Structure
### containers
The `containers/extrnal_source_to_gcs` folder contains source code of extrnal_source_to_gcs.

### dags
The `/dags/digital_banking` folder contain the dag which when ran in Google Cloud Composer will copy the file from one bucket to another.
