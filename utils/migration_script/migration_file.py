from google.cloud import storage
from datetime import datetime, timedelta
from dateutil.parser import parse
import traceback

# USER INPUTS
'''
Below variables will be populated by the user. Please follow the steps in Readme.md
'''
SOURCE_PROJECT_ID = 'dbk-sre-streamingapi-1575'
TARGET_PROJECT_ID = 'dbk-sre-streamingapi-1575'
SOURCE_BUCKET_NAME = 'dbk-sre-streamingapi-us-dna-data'
SOURCE_FILE_PREFIX = 'landing'
START_DATE= '2023-08-01'
END_DATE= '2023-08-31'
VENDOR = 'DNA'
PRINT_INVALID_FILES = True
DRY_RUN = True #Dry run does not copy files

# CONSTANTS
vendor_files_map = {
    'LOAN-DIRECTOR': {
        'file_formats': ['.zip'],
        'destination_bucket_name': f'{TARGET_PROJECT_ID}-us-loan-director-data'
    },
    'CFS': {
        'file_formats': ['.csv', '.txt'],
        'destination_bucket_name': f'{TARGET_PROJECT_ID}-us-cfs-data'
    },
    'DIGITAL-BANKING': {
        'file_formats': ['.parquet'],
        'destination_bucket_name': f'{TARGET_PROJECT_ID}-us-digital-banking-data'
    },
    'DNA': {
        'file_formats': ['.parquet'],
        'destination_bucket_name': f'{TARGET_PROJECT_ID}-us-dna-data'
    }
}
keyword_sources_dict = {
    'acct': 'acct',
    'bal': 'bal',
    'contact': 'contact',
    'event': 'event',
    'pos': 'pos',
    'AA-10': 'transactions',
    'GLDE': 'loan-director',
    "user_banking_activity": "user_banking_activity",
    "rpt_user_profile": "rpt_user_profile",
    "rpt_bb_user_profile": "rpt_bb_user_profile",
    "dw_bp_mth_fiserv": "dw_bp_mth_fiserv",
    "dw_bp_mth_fis": "dw_bp_mth_fis",
    "cloudflare_logs": "cloudflare_logs",
    "UserBankingActivities_Details": "UserBankingActivities_Details",
    "TotalUsers": "TotalUsers",
    "Non_Active_Users": "Non_Active_Users",
    "ConsolidatedVisitMetrics": "ConsolidatedVisitMetrics",
    "ConsolidatedUserDim": "ConsolidatedUserDim",
    "ConsolidatedProductPivot": "ConsolidatedProductPivot",
    "ClickstreamPageviewAggregate": "ClickstreamPageviewAggregate",
    "BadLogin_Details": "BadLogin_Details",
    "SecuritySummaryMetrics": "SecuritySummaryMetrics",
    "SecurityIPAddressMetrics": "SecurityIPAddressMetrics",
    "SecurityFirewallRuleMetrics": "SecurityFirewallRuleMetrics",
    "FirewallSummaryMetrics": "FirewallSummaryMetrics",
    "ACCT": "acct",
    "ACCTACCTROLEORG": "acctacctroleorg",
    "ACCTACCTROLEPERS": "acctacctrolepers",
    "ACCTACCTSTATHIST": "acctacctstathist",
    "ACCTBALHIST": "acctbalhist",
    "ACCTSUBACCT": "acctsubacct",
    "ACCTUSERFIELD": "acctuserfield",
    "ADDR": "addr",
    "ADDRLINE": "addrline",
    "CASHBOX": "cashbox",
    "CLOSEREASON": "closereason",
    "EXTRTXNDESC": "extrtxndesc",
    "INTRTXNDESC": "intrtxndesc",
    "MEMBERAGREEMENT": "memberagreement",
    "MEMBERGROUP": "membergroup",
    "MJACCTTYP": "mjaccttyp",
    "MJACCTTYPCAT": "mjaccttypcat",
    "MJMIACCTTYP": "mjmiaccttyp",
    "ORG": "org",
    "ORGADDRUSE": "orgaddruse",
    "ORGPHONE": "orgphone",
    "ORGTAXID": "orgtaxid",
    "PERS": "pers",
    "PERSADDRUSE": "persaddruse",
    "PERSEMPL": "persempl",
    "PERSPHONE": "persphone",
    "RTXN": "rtxn",
    "RTXNBAL": "rtxnbal",
    "RTXNSTAT": "rtxnstat",
    "RTXNSTATHIST": "rtxnstathist",
    "RTXNTYP": "rtxntyp",
    "RTXNTYPCAT": "rtxntypcat",
    "SERVICE": "service",
    "VALIDMEMBER": "validmember"
}


def copy_file(source_bucket, source_blob, destination_bucket, destination_blob_name):
    """
    Method copy the cfs file from source bucket to destination bucket
    :param source_bucket: GCS bucket name
    :param source_blob: File object
    :param destination_bucket: GCS bucket name
    :param destination_blob_name: File name
    :return:
    """

    blob_copy = source_bucket.copy_blob(
        source_blob, destination_bucket, destination_blob_name
    )
    print(f'{source_bucket.name}/{source_blob.name} -> {destination_bucket.name}/{destination_blob_name}')
    return blob_copy


def main():
    """
    This function is used to migrate historical files from one location to another location
    """
    try:
        parameters = f"""
        SOURCE_PROJECT_ID - {SOURCE_PROJECT_ID}
        SOURCE_BUCKET_NAME - {SOURCE_BUCKET_NAME}
        SOURCE_FILE_PREFIX - {SOURCE_FILE_PREFIX}
        VENDOR = {VENDOR}
        START_DATE = {START_DATE}
        END_DATE = {END_DATE}
        TARGET_PROJECT_ID - {TARGET_PROJECT_ID}
        TARGET_BUCKET_NAME - {vendor_files_map[VENDOR]['destination_bucket_name']}
        """
        print(parameters)
        list_invalid_files = []
        copy_files_list = []
        # Get the source bucket and the file name
        storage_client = storage.Client()
        source_bucket = storage_client.bucket(bucket_name=SOURCE_BUCKET_NAME, user_project=SOURCE_PROJECT_ID)
        source_files = source_bucket.list_blobs(prefix=SOURCE_FILE_PREFIX)
        dates_list = []
        start = parse(START_DATE)
        end = parse(END_DATE)
        while start <= end:
            dates_list.append(datetime.strftime(start, '%Y-%m-%d'))
            start = start + timedelta(days=1)

        for source_file in source_files:
            # process only required files for now
            is_invalid_file = [not source_file.name.endswith(i) for i in vendor_files_map[VENDOR]['file_formats']]
            if all(is_invalid_file):
                list_invalid_files.append(source_file.name)
                continue

            file_date = source_file.name.split('/')[-2]
            if file_date not in dates_list:
                list_invalid_files.append(source_file.name)
                continue

            # Get the destination file path with 'landing/' as the prefix folder
            destination_file_path = source_file.name
            source = None
            for substring in keyword_sources_dict:
                if VENDOR in ['DIGITAL-BANKING','DNA']:
                    destination_keyword = destination_file_path.split('/')[-3]
                    if substring == destination_keyword:
                        source = keyword_sources_dict[substring]
                else:
                    destination_keyword = destination_file_path.split('/')[-1]
                    if substring in destination_keyword:
                        source = keyword_sources_dict[substring]
            if not source:
                list_invalid_files.append(source_file.name)
                continue
            destination_file_path = 'landing/{}/{}'.format(source, '/'.join(destination_file_path.split('/')[-2:]))

            # Get the Source and Destinations
            source_blob = source_bucket.blob(blob_name=source_file.name)
            destination_bucket = storage_client.bucket(bucket_name=vendor_files_map[VENDOR]['destination_bucket_name'],
                                                       user_project=TARGET_PROJECT_ID)
            # Copy file from Source to Destination
            if DRY_RUN:
                copy_file_command = f'{source_bucket.name}/{source_blob.name} -> {destination_bucket.name}/{destination_file_path}'
                copy_files_list.append(copy_file_command)
            else:
                copy_file(source_bucket, source_blob, destination_bucket, destination_file_path)

        if PRINT_INVALID_FILES:
            print("######################### Invalid Files ###########################")
            for invalid_file in list_invalid_files:
                print(invalid_file)
            print('####################################################################')
            print('\n\n')
        if DRY_RUN:
            print("####################### Copying Files ###############################")
            for copy_file_info in copy_files_list:
                print(copy_file_info)
            print('####################################################################')
    except Exception as e:
        traceback.print_exc()


if __name__ == '__main__':
    main()
