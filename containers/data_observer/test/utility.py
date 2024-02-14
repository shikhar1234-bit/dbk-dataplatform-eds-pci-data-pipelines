from google.cloud import bigquery


def get_failed_logs(datasource_name: str):
    bq_client = bigquery.Client()
    query = f"""
    SELECT distinct jsonPayload.details.table_name as table, jsonPayload.details.file_date as file_date, jsonPayload.error.message as message,
    FROM (
    SELECT *, rank() over (PARTITION BY jsonPayload.details.table_name,jsonPayload.status,jsonPayload.processing_state ORDER BY timestamp desc) as r FROM dbk-sre-streamingapi-1575.midas_cloud_logging.midas_cloud_logging 
    )
    WHERE jsonPayload.status = 'FAILURE' and jsonPayload.processing_state = 'DATA_INGESTION' and jsonPayload.datasource_name = '{datasource_name}' and r = 1;
    """
    df_bq = bq_client.query(query).result().to_dataframe()
    return df_bq

