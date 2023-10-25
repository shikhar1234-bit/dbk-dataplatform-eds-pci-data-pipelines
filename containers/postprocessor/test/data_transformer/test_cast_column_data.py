import datetime

test_cases = {
    "positive_test_cases": [
        {
            "input": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': ['8', '9', '10', '6'],
                'joining_date': ['2000/11/06', '1999/12/06', '1998/10/07', '2002/10/09']
            },
            "output": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': [8, 9, 10, 6],
                'joining_date': [datetime.date(2000, 11, 6),
                                 datetime.date(1999, 12, 6),
                                 datetime.date(1998, 10, 7),
                                 datetime.date(2002, 10, 9)]
            },
            'cast_columns': [
                {
                    'column_name': 'student_name',
                    'column_type': 'str'
                },
                {
                    'column_name': 'sclass',
                    'column_type': 'int'
                },
                {
                    'column_name': 'joining_date',
                    'column_type': 'date',
                    'format': '%Y/%m/%d',
                    'default_value': '2020-12-09'
                }
            ]
        },
        {
            "input": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': ['8.00', '-9', '10e7', '-6'],
                'joining_date': ['1999/12/06', '1999/12/06', '1998/10/07', '2002/10/09']
            },
            "output": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': [8, -9, 10e7, -6],
                'joining_date': [datetime.date(1999, 12, 6),
                                 datetime.date(1999, 12, 6),
                                 datetime.date(1998, 10, 7),
                                 datetime.date(2002, 10, 9)]
            },
            'cast_columns': [
                {
                    'column_name': 'student_name',
                    'column_type': 'str'
                },
                {
                    'column_name': 'sclass',
                    'column_type': 'int'
                },
                {
                    'column_name': 'joining_date',
                    'column_type': 'date',
                    'format': '%Y/%m/%d',
                    'default_value': '2020-12-09'
                }
            ]
        },
        {
            "input": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': [8, -9, 10, -6],
                'joining_date': ['1999/12/06', '', '1998/10/07', '2002/10/09'],
            },
            "output": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': [8, -9, 10, -6],
                'joining_date': [datetime.date(1999, 12, 6),
                                 datetime.date(2020, 12, 9),
                                 datetime.date(1998, 10, 7),
                                 datetime.date(2002, 10, 9)],
            },
            'cast_columns': [
                {
                    'column_name': 'student_name',
                    'column_type': 'str'
                },
                {
                    'column_name': 'sclass',
                    'column_type': 'int'
                },
                {
                    'column_name': 'joining_date',
                    'column_type': 'date',
                    'format': '%Y/%m/%d',
                    'default_value': '2020-12-09'
                },
            ]
        }
    ],
    "exception_test_cases": [
        {
            "input": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': [8, 9, '-10c', '-6'],
                'joining_date': ['2000/11/06', '1999/12/06', '1998/10/07', '2002/10/09']
            },
            "exception": ValueError,
            'cast_columns': [
                {
                    'column_name': 'student_name',
                    'column_type': 'str'
                },
                {
                    'column_name': 'sclass',
                    'column_type': 'int'
                },
                {
                    'column_name': 'joining_date',
                    'column_type': 'date',
                    'format': '%Y/%m/%d',
                    'default_value': '2020-12-09'
                }
            ]
        },
        {
            "input": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': ['8', '9', '10', '6'],
                'joining_date': ['2000/11/06', '1999/12/06', '1998/10/07', '2002/10/09']
            },
            "exception": ValueError,
            'cast_columns': [
                {
                    'column_name': 'student_n',
                    'column_type': 'str'
                },
                {
                    'column_name': 'sclass',
                    'column_type': 'int'
                },
                {
                    'column_name': 'joining_date',
                    'column_type': 'date',
                    'format': '%Y/%m/%d',
                    'default_value': '2020-12-09'
                }
            ]
        },
        {
            "input": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': ['', '6', '10', '-6'],
                'joining_date': ['2000/11/06', '1999/12/06', '1998/10/07', '2002/10/09'],
            },
            "exception": ValueError,
            'cast_columns': [
                {
                    'column_name': 'student_name',
                    'column_type': 'str'
                },
                {
                    'column_name': 'sclass',
                    'column_type': 'int'
                },
                {
                    'column_name': 'joining_date',
                    'column_type': 'timestamp',
                    'format': '%Y/%m/%d',
                    'default_value': '2020-12-09'
                },
            ]
        },
        {
            "input": {
                'student_name': ['ayushi', 'rohan', 'lokesh', 'shaswat'],
                'sclass': ['10', '6.09', '10.8', '-6'],
                'joining_date': ['2000/11/06', '1999/12/06', '1998/10/07', '2002/10/09'],
            },
            "exception": TypeError,
            'cast_columns': [
                {
                    'column_name': 'student_name',
                    'column_type': 'str'
                },
                {
                    'column_name': 'sclass',
                    'column_type': 'int'
                },
                {
                    'column_name': 'joining_date',
                    'column_type': 'timestamp',
                    'format': '%Y/%m/%d',
                    'default_value': '2020-12-09'
                }
            ]
        }
    ]
}
