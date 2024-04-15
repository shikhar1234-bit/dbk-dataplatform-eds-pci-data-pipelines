from google.cloud import storage
import pandas as pd


def get_response_data_fields(bucket_name: str, filepath: str):
    gcs_client = storage.Client()
    bucket = gcs_client.get_bucket(bucket_name)
    dict_data = bucket.get_blob(filepath).download_as_string().decode()
    df = pd.read_json(dict_data, orient='records', lines=True)
    field_ids = set()
    for loc in df['location']:
        for con_loc in loc['content_locations']:
            field_ids.add(con_loc['record_location']['field_id']['name'])
    return list(field_ids)
