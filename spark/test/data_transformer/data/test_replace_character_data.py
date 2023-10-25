from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DateType, TimestampType
from jsonschema import ValidationError

test_cases = {
    "positive_test_cases": [
        {
            "input": {
                "data": [
                    ("To$m", "20 Year"),
                    ("Joseph", "21 Year"),
                    ("@Krish", "19 Year"),
                    ("@John", "18 Year"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True)])
            },
            "output": {
                "data": [
                    ("Tom", "20"),
                    ("Joseph", "21"),
                    ("Krish", "19"),
                    ("John", "18"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True)])
            },
            "replace_characters": [
                {
                    'column_name': 'name',
                    'replace_config': [
                        {
                            'actual_char': '\$',
                            'replace_char': '',
                        },
                        {
                            'actual_char': ',',
                            'replace_char': '',
                        },
                        {
                            'actual_char': '@',
                            'replace_char': '',
                        }
                    ]
                },
                {
                    'column_name': 'age',
                    'replace_config': [
                        {
                            'actual_char': 'Year',
                            'replace_char': '',
                        }
                    ]
                }
            ],
        },
        {
            "input": {
                "data": [
                    ("Tom", 20),
                    ("Joseph", 21),
                    ("Krish", 19),
                    ("John", 18),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True)])
            },
            "output": {
                "data": [
                    ("Tom", 20),
                    ("Joseph", 21),
                    ("Krish", 19),
                    ("John", 18),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True)])
            },
            "replace_characters": []

        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "$234.76"),
                    ("Joseph", 21, "-$654.96"),
                    ("Krish", 19, "$905,76.87"),
                    ("John", 18, "-$672,67"),
                    ("Kyle", 28, "$149,67")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("Salary", StringType(), True)
                ])
            },
            "output": {
                "data": [
                    ("Tom", 20, "234.76"),
                    ("Joseph", 21, "-654.96"),
                    ("Krish", 19, "90576.87"),
                    ("John", 18, "-67267"),
                    ("Kyle", 28, "14967")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("Salary", StringType(), True)
                ])
            },
            "replace_characters": [
                {
                    'column_name': 'Salary',
                    'replace_config': [
                        {
                            'actual_char': '\$',
                            'replace_char': '',
                        },
                        {
                            'actual_char': ',',
                            'replace_char': '',
                        }
                    ]
                }
            ],
        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "36 King Rd"),
                    ("Joseph", 21, "39 Kinder St"),
                    ("Krish", 19, "2 Downing St"),
                    ("John", 18, "25 Mark Rd"),
                    ("Kyle", 28, "54 Heisenberg Road")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("Address", StringType(), True)
                ])
            },
            "output": {
                "data": [
                    ("Tom", 20, "36 King Road"),
                    ("Joseph", 21, "39 Kinder Street"),
                    ("Krish", 19, "2 Downing Street"),
                    ("John", 18, "25 Mark Road"),
                    ("Kyle", 28, "54 Heisenberg Road")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("Address", StringType(), True)
                ])
            },
            "replace_characters": [
                {
                    'column_name': 'Address',
                    'replace_config': [
                        {
                            'actual_char': 'Rd$',
                            'replace_char': 'Road',
                        },
                        {
                            'actual_char': 'St$',
                            'replace_char': 'Street',
                        }
                    ]
                }
            ],
        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "$234.76"),
                    ("Joseph", 21, "-$654.96"),
                    ("Krish", 19, "$905,76.87"),
                    ("John", 18, "-$672,67"),
                    ("Kyle", 28, "$149,67")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("Salary", StringType(), True)
                ])
            },
            "output": {
                "data": [
                    ("Tom", 20, "$234.76"),
                    ("Joseph", 21, "-$654.96"),
                    ("Krish", 19, "$90576.87"),
                    ("John", 18, "-$67267"),
                    ("Kyle", 28, "$14967")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("Salary", StringType(), True)
                ])
            },
            "replace_characters": [
                {
                    'column_name': 'Salary',
                    'replace_config': [
                        {
                            'actual_char': '$',
                            'replace_char': '',
                        },
                        {
                            'actual_char': ',',
                            'replace_char': '',
                        }
                    ]
                }
            ],
        },
    ],
    "exception_test_cases": [
        {
            "input": {
                "data": [
                    ("Tom", 20),
                    ("Joseph", 21),
                    ("Krish", 19),
                    ("John", 18),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True)])
            },
            "exception": ValidationError,
            "replace_characters": [
                {
                    'column_name': 'name',
                    'replace_config': {}
                },
                {
                    'column_name': 'age',
                    'column_type': 'int',
                    'column_value': '20'
                }
            ]

        },
        {
            "input": {
                "data": [
                    ("Tom", 20),
                    ("Joseph", 21),
                    ("Krish", 19),
                    ("John", 18),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True)])
            },
            "exception": ValueError,
            "replace_characters": [
                {
                    'column_name': 'subject',
                    'replace_config': []
                }
            ]

        }
    ]

}
