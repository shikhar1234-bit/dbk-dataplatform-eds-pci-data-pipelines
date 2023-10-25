import datetime
from dateutil.parser import parse
from jsonschema import ValidationError

test_cases = {
    "positive_test_cases": [
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "output": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18],
                'dag_id': ['test_dag_id', 'test_dag_id', 'test_dag_id', 'test_dag_id'],
                'report_date': [datetime.date(2022, 10, 21),
                                datetime.date(2022, 10, 21),
                                datetime.date(2022, 10, 21),
                                datetime.date(2022, 10, 21), ],
                'internal_snapshot_date': [
                    parse('2022-10-21 08:20:47.745596'),
                    parse('2022-10-21 08:20:47.745596'),
                    parse('2022-10-21 08:20:47.745596'),
                    parse('2022-10-21 08:20:47.745596')
                ]
            },
            "add_columns": [
                {
                    'column_name': 'dag_id',
                    'column_type': 'str',
                    'column_value': 'test_dag_id'
                },
                {
                    'column_name': 'report_date',
                    'column_type': 'date',
                    'column_value': '2022-10-21'
                },
                {
                    'column_name': 'internal_snapshot_date',
                    'column_type': 'timestamp',
                    'column_value': '2022-10-21 08:20:47.745596'
                }
            ],
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "output": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18],
            },
            "add_columns": []
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "output": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18],
                'id': [1, 1, 1, 1],
            },
            "add_columns": [
                {
                    'column_name': 'id',
                    'column_type': 'int',
                    'column_value': "1",
                },
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "output": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18],
                'height': [166.0, 166.0, 166.0, 166.0]
            },
            "add_columns": [
                {
                    'column_name': 'height',
                    'column_type': 'float',
                    'column_value': 166.0,
                },
            ]
        }
    ],
    "exception_test_cases": [
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValueError,
            "add_columns": [
                {
                    'column_name': 'name',
                    'column_type': 'str',
                    'column_value': 'test_name'
                },
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValueError,
            "add_columns": [
                {
                    'column_name': 'age',
                    'column_type': 'int',
                    'column_value': '20'
                },
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValueError,
            "add_columns": [
                {
                    'column_name': 'department',
                    'column_type': 'integer',
                    'column_value': 'Mathematics',
                },
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValueError,
            "add_columns": [
                {
                    'column_name': 'joining_date',
                    'column_type': 'date',
                    'column_value': '2022-30-30',
                },
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValueError,
            "add_columns": [
                {
                    'column_name': 'joining_date',
                    'column_type': 'timestamp',
                    'column_value': '2022-30-30 08:20:47.745596',
                },
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValueError,
            "add_columns": [
                {
                    'column_name': 'branch',
                    'column_type': 'category',
                    'column_value': 'NaN',
                }
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValidationError,
            "add_columns": [
                {
                    'column_name': 'subject',
                    'column_value': 'Mathematics',
                }
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValidationError,
            "add_columns": [
                {
                    'column_name': 'joining_date',
                    'column_type': None,
                    'column_value': 2022 - 10 - 12,
                },
            ]
        },
        {
            "input": {
                'name': ['Tom', 'Joseph', 'Krish', 'John'],
                'age': [20, 21, 19, 18]
            },
            "exception": ValidationError,
            "add_columns": [
                {
                    'column_name': 'country',
                    'column_type': 'str',
                    'column_value': None,
                }
            ]
        }
    ]
}