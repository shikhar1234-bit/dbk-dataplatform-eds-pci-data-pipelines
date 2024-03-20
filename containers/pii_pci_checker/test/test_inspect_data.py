test_cases = {
    "positive_test_cases": [
        {
            "input": {
                "table_name": "pii_pci_checker_test_case1_data"
            },
            "output": {
                "clouddlp_field_id": None,
                "response_uri": False
            },
            "config": {
                'BUCKET_NAME': 'dbk-sre-streamingapi-1575-staging-data',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'TARGET_FILE_PATH': 'test_case1/data.csv',
                'CLOUDDLP_CONFIG': {
                    "file_format": "CSV",
                    "info_types": [
                        {"name": "DATE_OF_BIRTH"},
                        {"name": "GENDER"}
                    ],
                    "response_bucket_name": "{GCP_PROJECT_ID}-us-clouddlp"
                }
            }
        },
        {
            "input": {
                "table_name": "pii_pci_checker_test_case2_data"
            },
            "output": {
                "clouddlp_field_id": ["DOB", "GENDER"],
                "response_uri": True
            },
            "config": {
                'BUCKET_NAME': 'dbk-sre-streamingapi-1575-staging-data',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'TARGET_FILE_PATH': 'test_case2/data.csv',
                'CLOUDDLP_CONFIG': {
                    "file_format": "CSV",
                    "info_types": [
                        {"name": "DATE_OF_BIRTH"},
                        {"name": "GENDER"}
                    ],
                    "response_bucket_name": "{GCP_PROJECT_ID}-us-clouddlp"
                }
            }
        },
        {
            "input": {
                "table_name": "pii_pci_checker_test_case3_data"
            },
            "output": {
                "clouddlp_field_id": None,
                "response_uri": False
            },
            "config": {
                'BUCKET_NAME': 'dbk-sre-streamingapi-1575-staging-data',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'TARGET_FILE_PATH': 'test_case3/data.csv',
                'CLOUDDLP_CONFIG': {
                    "file_format": "CSV",
                    "info_types": [
                        {"name": "DATE_OF_BIRTH"},
                        {"name": "GENDER"}
                    ],
                    "response_bucket_name": "{GCP_PROJECT_ID}-us-clouddlp"
                }
            }
        },
        {
            "input": {
                "table_name": "pii_pci_checker_test_case4_data"
            },
            "output": {
                "clouddlp_field_id": None,
                "response_uri": False
            },
            "config": {
                'BUCKET_NAME': 'dbk-sre-streamingapi-1575-staging-data',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'TARGET_FILE_PATH': 'test_case4/data.csv',
                'CLOUDDLP_CONFIG': {
                    "file_format": "CSV",
                    "info_types": [
                        {"name": "DATE_OF_BIRTH"},
                        {"name": "GENDER"}
                    ],
                    "response_bucket_name": "{GCP_PROJECT_ID}-us-clouddlp"
                }
            }
        }
    ],
    "exception_test_cases": [
        {
            # If info types are incorrect
            "input": {
                "table_name": "pii_pci_checker_test_case1_data"
            },
            "exception": Exception,
            "config": {
                'BUCKET_NAME': 'dbk-sre-streamingapi-1575-staging-data',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'TARGET_FILE_PATH': 'test_case1/data.csv',
                'CLOUDDLP_CONFIG': {
                    "file_format": "CSV",
                    "info_types": [
                        {"name": "ORIENTATION"},
                        {"name": "ID"}
                    ],
                    "response_bucket_name": "{GCP_PROJECT_ID}-us-clouddlp"
                }
            }

        },
        {
            # If response bucket name is incorrect
            "input": {
                "table_name": "pii_pci_checker_test_case1_data"
            },
            "exception": Exception,
            "config": {
                'BUCKET_NAME': 'dbk-sre-streamingapi-1575-staging-da',
                'PROJECT_NAME': 'dbk-sre-streamingapi-1575',
                'TARGET_FILE_PATH': 'test_case1/data.csv',
                'CLOUDDLP_CONFIG': {
                    "file_format": "CSV",
                    "info_types": [
                        {"name": "ORIENTATION"},
                        {"name": "ID"}
                    ],
                    "response_bucket_name": "{GCP_PROJECT_ID}-us-da"
                }
            }

        }
    ]

}
