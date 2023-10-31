import datetime
from jsonschema import ValidationError
from xml.parsers.expat import ExpatError
from io import BytesIO

test_cases = {
    "positive_test_cases": [
        {
            "input": [
                {
                    'file_name': 'file1.txt',
                    'file_path': 'files_for_positive_cases/files_for_merge/positive_test_case_1/input_file_1.txt',
                },
                {
                    'file_name': 'file2.txt',
                    'file_path': 'files_for_positive_cases/files_for_merge/positive_test_case_1/input_file_2.txt',
                }
            ],
            "output": [
                {
                    'file_name': 'merge_file.json',
                    'file_path': 'files_for_positive_cases/files_for_merge/positive_test_case_1/ouput_file_2.json',
                }
            ],
            'config': {
                "task_name": "MERGE_DATA",
                "data_format": "NEWLINE_DELIMITED_JSON"
            }

        },
        {
            "input": [
                {
                    'file_name': 'file1.txt',
                    'file_path': 'files_for_positive_cases/files_for_merge/positive_test_case_2/input_file.txt'
                 }
            ],
            "output": [
                {
                    'file_name': 'merge_file.json',
                    'file_path': 'files_for_positive_cases/files_for_merge/positive_test_case_2/output_file.json'
                }
            ],
            'config': {
                "task_name": "MERGE_DATA",
                "data_format": "NEWLINE_DELIMITED_JSON"
            }
        }
    ],
    "exception_test_cases": [
        {
            "input": [
                {
                    'file_name': 'file1.txt',
                    'file_path': 'files_for_exception_cases/files_for_merge/exception_test_case_1/exception_input_file.txt'
                }
            ],
            "exception": ValueError,
            'config': {
                "task_name": "MERGE_DATA",
                "data_format": "JSON"
            }
        }
    ]

}
