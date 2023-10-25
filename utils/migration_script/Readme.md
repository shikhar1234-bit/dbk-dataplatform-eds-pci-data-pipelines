# STEPS
1. Run pip install google-cloud-storage==2.7.0 in terminal
2. Add values to following user variables
- SOURCE_PROJECT_ID: project **from** where files need to be moved 
- TARGET_PROJECT_ID: project **to** where files need to be moved 
- SOURCE_BUCKET_NAME: source bucket name where historical files are present
- SOURCE_FILE_PREFIX: path prefix of common source bucket historical files
- VENDOR: vendor (currently LOAN-DIRECTOR or CFS are supported)
- START_DATE: start date 
- END_DATE: end date 
3. Run the script 