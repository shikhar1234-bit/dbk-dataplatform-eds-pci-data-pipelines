import datetime
from dateutil.parser import parse
from jsonschema import ValidationError
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DateType, TimestampType

test_cases = {
    "positive_test_cases": [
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
                    ("Tom", 20, "test_dag_id", datetime.date(2022, 10, 21), parse('2022-10-21 08:20:47.745596')),
                    ("Joseph", 21, "test_dag_id", datetime.date(2022, 10, 21), parse('2022-10-21 08:20:47.745596')),
                    ("Krish", 19, "test_dag_id", datetime.date(2022, 10, 21), parse('2022-10-21 08:20:47.745596')),
                    ("John", 18, "test_dag_id", datetime.date(2022, 10, 21), parse('2022-10-21 08:20:47.745596')),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("dag_id", StringType(), True),
                    StructField("report_date", DateType(), True),
                    StructField("internal_snapshot_date", TimestampType(), True),
                ])
            },
            "add_columns": [
                {
                    'column_name': 'dag_id',
                    'column_type': 'string',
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
            "add_columns": []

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
                    ("Tom", 20, 1),
                    ("Joseph", 21, 1),
                    ("Krish", 19, 1),
                    ("John", 18, 1),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("id", LongType(), True)])
            },
            "add_columns": [
                {
                    'column_name': 'id',
                    'column_type': 'long',
                    'column_value': 1,
                },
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
            "output": {
                "data": [
                    ("Tom", 20, None),
                    ("Joseph", 21, None),
                    ("Krish", 19, None),
                    ("John", 18, None),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("subject", IntegerType(), True)])
            },
            "add_columns": [
                {
                    'column_name': 'subject',
                    'column_type': 'int',
                    'column_value': 'Math'
                }
            ]

        },
        {
            "input": {
                "data": [],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True)])
            },
            "output": {
                "data": [],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("subject", StringType(), True)])
            },
            "add_columns": [
                {
                    'column_name': 'subject',
                    'column_type': 'str',
                    'column_value': 'Math'
                }
            ]

        },
        {
            "input": {
                "data": [],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True)])
            },
            "output": {
                "data": [],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True)])
            },
            "add_columns": []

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
                    StructField("age", IntegerType(), True)])
            },
            "exception": ValueError,
            "add_columns": [
                {
                    'column_name': 'name',
                    'column_type': 'string',
                    'column_value': 'test_name'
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
            "add_columns": [
                {
                    'column_value': 'Delhi',
                }
            ]
        }
    ]

}
