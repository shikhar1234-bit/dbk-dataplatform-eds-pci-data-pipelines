import datetime
from jsonschema import ValidationError
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DateType, DoubleType


test_cases = {
    "positive_test_cases": [
        {
            "input": {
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
            "output": {
                "data": [
                    ("Tom", 20),
                    ("Joseph", 21),
                    ("Krish", 19),
                    ("John", 18),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", LongType(), True)])
            },
            "cast_columns": [
                {
                    'column_name': 'age',
                    'column_type': 'long'
                }
            ],
        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "test_dag_id", "2022-10-16"),
                    ("Joseph", 21, "test_dag_id", "2024-02-02"),
                    ("Krish", 19, "test_dag_id", "2020-10-11"),
                    ("John", 18, "test_dag_id", "2023-09-26"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("dag_id", StringType(), True),
                    StructField("report_date", StringType(), True)
                    ])
            },
            "output": {
                "data": [
                    ("Tom", 20, "test_dag_id", datetime.date(2022, 10, 16)),
                    ("Joseph", 21, "test_dag_id", datetime.date(2024, 2, 2)),
                    ("Krish", 19, "test_dag_id", datetime.date(2020, 10, 11)),
                    ("John", 18, "test_dag_id", datetime.date(2023, 9, 26)),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("dag_id", StringType(), True),
                    StructField("report_date", DateType(), True)
                    ])
            },
            "cast_columns": [
                {
                    'column_name': 'report_date',
                    'column_type': 'date',
                    'format': 'yyyy-MM-dd'
                }
            ]

        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "276.0"),
                    ("Joseph", 21, "574.05"),
                    ("Krish", 19, "675.97"),
                    ("John", 18, "876.87"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("salary", StringType(), True)
                    ])
            },
            "output": {
                "data": [
                    ("Tom", 20, 276.0),
                    ("Joseph", 21, 574.05),
                    ("Krish", 19, 675.97),
                    ("John", 18, 876.87),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("salary", DoubleType(), True)
                    ])
            },
            "cast_columns": [
                {
                    'column_name': 'salary',
                    'column_type': 'double'

                }
            ]
        },
        {
            "input": {
                "data": [
                    ("Tom", "age"),
                    ("Joseph", "21"),
                    ("Krish", "Twenty"),
                    ("John", "18"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True)])
            },
            "output": {
                "data": [
                    ("Tom", None),
                    ("Joseph", 21),
                    ("Krish", None),
                    ("John", 18),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", LongType(), True),
                    ])
            },
            "cast_columns": [
                {
                    'column_name': 'age',
                    'column_type': 'long'
                }
            ]

        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "276.0"),
                    ("Joseph", 21, "574.05"),
                    ("Krish", 19, "675.97"),
                    ("John", 18, "876.87"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("salary", StringType(), True)
                ])
            },
            "output": {
                "data": [
                    ("Tom", 20, "276.0"),
                    ("Joseph", 21, "574.05"),
                    ("Krish", 19, "675.97"),
                    ("John", 18, "876.87"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("salary", StringType(), True)
                ])
            },
            "cast_columns": [
            ]
        }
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
                    StructField("age", IntegerType(), True),
                    ])
            },
            "exception": ValueError,
            "cast_columns": [
                {
                    'column_name': 'salary',
                    'column_type': 'double',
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
                    StructField("age", IntegerType(), True),
                    ])
            },
            "exception": ValidationError,
            "cast_columns": [
                {
                    'column_name': 'salary',
                    'column_value': 'double',
                }
            ]

        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "test_dag_id", "2022-10-16"),
                    ("Joseph", 21, "test_dag_id", "2024-02-02"),
                    ("Krish", 19, "test_dag_id", "2020-10-11"),
                    ("John", 18, "test_dag_id", "2023-09-26"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("dag_id", StringType(), True),
                    StructField("report_date", DateType(), True)
                ])
            },
            "exception": TypeError,
            "cast_columns": [
                {
                    'column_name': 'report_date',
                    'column_type': 'date',
                    'format': 'yyyy-MM-dd'
                }
            ]

        }
    ]

}
