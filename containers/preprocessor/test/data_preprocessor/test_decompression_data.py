import re

test_cases = {
    "positive_test_cases": [
        {
            "input": [
                {
                    'file_name': 'Archive.zip',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_1/input_file_1.zip',
                }
            ],
            "output": [

                {
                    'file_name': 'file1.json',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_1/out_file_1.json',

                },
                {
                    'file_name': 'file1.csv',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_1/out_file_2.csv',
                },
            ],
            'config': {
                "task_name": "DATA_DECOMPRESSION",
                "compression": "ZIP"
            }

        },
        {
            "input": [
                {
                    'file_name': 'Archive.zip',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_2/input_file.zip',
                }
            ],
            "output": [
                {
                    'file_name': 'file1.txt',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_2/output_file.txt'
                }
            ],
            'config': {
                "task_name": "DATA_DECOMPRESSION",
                "compression": "ZIP",
                "files_filter": [".*txt"]
            }

        },
        {
            "input": [
                {
                    'file_name': 'Archive.zip',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_3/input_file.zip'
                }
            ],
            "output": [
                {
                    'file_name': 'file1.json',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_3/output_file.json'
                },
                {
                    'file_name': 'file1.csv',
                    'file_path': 'files_for_positive_cases/files_for_decompression/positive_test_case_3/output_file.csv'
                }
            ],
            'config': {
                "task_name": "DATA_DECOMPRESSION",
                "compression": "ZIP",
                "files_filter": [".*csv", ".*json"]
            }
        }
    ],
    "exception_test_cases": [
        {
            "input": [
                {
                    'file_name': 'Archive.zip',
                    'file_path': 'files_for_exception_cases/files_for_decompression/exception_test_case_1/exception_test_file_1.txt'
                }
            ],
            'exception': ValueError,
            'config': {
                "task_name": "DATA_DECOMPRESSION",
                "compression": "GZIP"
            }

        },
        {
            "input": [
                {
                    'file_name': 'Archive.zip',
                    'file_path': 'files_for_exception_cases/files_for_decompression/exception_test_case_2/exception_test_file_2.txt'
                }
            ],
            "exception": re.error,
            'config': {
                "task_name": "DATA_DECOMPRESSION",
                "compression": "ZIP",
                "files_filter": ["*"]
            }

        }
    ]

}
