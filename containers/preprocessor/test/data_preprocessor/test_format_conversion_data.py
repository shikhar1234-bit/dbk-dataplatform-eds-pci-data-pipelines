from xml.parsers.expat import ExpatError

test_cases = {
    "positive_test_cases": [
        {
            "input": [
                {
                    'file_name': 'file1.XML',
                    'file_path': 'files_for_positive_cases/files_for_formatconversion/positive_test_case_1/input_file.xml'
                }
            ],
            "output": [
                {
                    'file_name': 'file1.JSON',
                    'file_path': 'files_for_positive_cases/files_for_formatconversion/positive_test_case_1/output_file.json'
                }
            ],
            'config': {
                "task_name": "DATA_FORMAT_CONVERSION",
                "input_data": {
                    "format": "XML"
                },
                "output_data": {
                    "format": "JSON"
                },
                "conversion_strategy": {
                    "xml_attributes": "IGNORE"
                }
            }

        },
        {
            "input": [
                {
                    'file_name': 'file1.XML',
                    'file_path': 'files_for_positive_cases/files_for_formatconversion/positive_test_case_2/input_file.xml',
                }
            ],
            "output": [
                {
                    'file_name': 'file1.JSON',
                    'file_path': 'files_for_positive_cases/files_for_formatconversion/positive_test_case_2/output_file.json',
                }
            ],
            'config': {
                "task_name": "DATA_FORMAT_CONVERSION",
                "input_data": {
                    "format": "XML"
                },
                "output_data": {
                    "format": "JSON"
                },
                "conversion_strategy": {
                    "xml_attributes": "IGNORE"
                }
            }

        }
    ],
    "exception_test_cases": [
        {
            "input": [
                {
                    'file_name': 'file1.XML',
                    'file_path': 'files_for_exception_cases/files_for_formatconversion/exception_test_case_1/exception_input_file_1.xml'
                }
            ],
            "exception": ExpatError,
            'config': {
                "task_name": "DATA_FORMAT_CONVERSION",
                "input_data": {
                    "format": "XML"
                },
                "output_data": {
                    "format": "JSON"
                },
                "conversion_strategy": {
                }
            }
        },
        {
            "input": [
                {
                    'file_name': 'file1.XML',
                    'file_path': 'files_for_exception_cases/files_for_formatconversion/execption_test_case_2/exception_input_file_2.xml',
                }
            ],
            "exception": AttributeError,
            'config': {
                "task_name": "DATA_FORMAT_CONVERSION",
                "input_data": {
                    "format": "XML"
                },
                "output_data": {
                    "format": "JSON"
                }
            }

        }
    ]

}
