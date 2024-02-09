import re
from google.cloud.exceptions import NotFound

test_cases = {
    "positive_test_cases": [
        {
            "input": {"path": "data_observer/positive_test_case1"},
            "output": {
                    "failure_log_table_names": ["hourlysource1","source2"],
                    "failure_log_date": ["2023-10-11","2023-10-11"]
            },
            "config": {
                'DATE': '2023-10-11',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'VENDOR_BUCKETS_INFO': [
                    {
                        "name": "{PROJECT_ID}-us-test-data",
                        "hourly_datasources": ['hourlysource1'],
                        "hours": ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13',
                                  '14', '15', '16', '17',
                                  '18', '19', '20', '21', '22', '23'],
                        "prefix": "data_observer/positive_test_case1/",
                        "delimiter": "/",
                        'vendor_name': 'RANDOM_TEST1',
                        'vendor_type': 'RANDOM_TEST1',
                    }
                ]
            }
        },
        {
            "input": {"path": "data_observer/positive_test_case2"},
            "output": {
                        "failure_log_table_names": ["source1","source2"],
                        "failure_log_date": ["2023-09-10","2023-09-10"]
            },
            "config": {
                'DATE': '2023-09-10',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'VENDOR_BUCKETS_INFO': [
                    {
                        "name": "{PROJECT_ID}-us-test-data",
                        "prefix": "data_observer/positive_test_case2/",
                        "delimiter": "/",
                        'vendor_name': 'RANDOM_TEST2',
                        'vendor_type': 'RANDOM_TEST2',
                    }
                ]
            }
        }
    ],
    "exception_test_cases": [
        {
            # If config keys are incorrect
            "input": {"path": "data_observer/positive_test_case1"},
            "exception": KeyError,
            "config": {
                'DATE': '2023-10-11',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'VENDOR_BUCKETS_INFO': [
                    {
                        "name": "{PROJECT_ID}-us-test-data",
                        "hourly_datasources": ['hourlysource1'],
                        "hours": ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13',
                                  '14', '15', '16', '17',
                                  '18', '19', '20', '21', '22', '23'],
                        "prefx": "data_observer/positive_test_case1/",
                        "delimiter": "/",
                        'vendor_name': 'RANDOM_TEST1',
                        'vendor_type': 'RANDOM_TEST1',
                    }
                ]
            }

        },
        {
            # If bucket name is incorrect
            "input": {"path": "data_observer/positive_test_case1"},
            "exception": NotFound,
            "config": {
                'DATE': '2023-10-11',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'VENDOR_BUCKETS_INFO': [
                    {
                        "name": "{PROJECT_ID}-us-test",
                        "hourly_datasources": ['hourlysource1'],
                        "hours": ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13',
                                  '14', '15', '16', '17',
                                  '18', '19', '20', '21', '22', '23'],
                        "prefix": "data_observer/positive_test_case1/",
                        "delimiter": "/",
                        'vendor_name': 'RANDOM_TEST1',
                        'vendor_type': 'RANDOM_TEST1',
                    }
                ]
            }

        },
        {
            # If hourly datasources is provided incorrectly
            "input": {"path": "data_observer/positive_test_case1"},
            "exception": ValueError,
            "config": {
                'DATE': '2023-10-11',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'VENDOR_BUCKETS_INFO': [
                    {
                        "name": "{PROJECT_ID}-us-test-data",
                        "hourly_datasources": ['hourlysource2'],
                        "hours": ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13',
                                  '14', '15', '16', '17',
                                  '18', '19', '20', '21', '22', '23'],
                        "prefix": "data_observer/positive_test_case1/",
                        "delimiter": "/",
                        'vendor_name': 'RANDOM_TEST1',
                        'vendor_type': 'RANDOM_TEST1',
                    }
                ]
            }

        }
    ]

}
