from jsonschema import ValidationError
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DateType, TimestampType
from pyspark.errors.exceptions.captured import AnalysisException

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
                    ("Tom", 'f5ca38f748a1d6eaf726b8a42fb575c3c71f1864a8143301782de13da2d9202b'),
                    ("Joseph", '6f4b6612125fb3a0daecd2799dfd6c9c299424fd920f9b308110a2c1fbd8f443'),
                    ("Krish", '9400f1b21cb527d7fa3d3eabba93557a18ebe7a2ca4e471cfe5e4c5b4ca7f767'),
                    ("John", '4ec9599fc203d176a301536c2e091a19bc852759b255bd6818810a42c5fed14a'),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True)
                ])
            },
            "obfuscate_columns": [
                {
                    'column_name': 'age',
                    'details': {
                        'algorithm': 'SHA-2',
                        'bit_length': 256
                    },
                    'type': 'Hashing'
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
            "obfuscate_columns": []

        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "993456"),
                    ("Joseph", 21, "876543"),
                    ("Krish", 19, None),
                    ("John", 18, "450245"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("phone_no", StringType(), True)])
            },
            "output": {
                "data": [
                    ("Tom", 20, '7abf980ad558e0477af354b0dda24a4d96ed19930e2eb53dbd6ed177d74193da'),
                    ("Joseph", 21, '8a84d8b172e48772627a10b2702013f80412c848eef812333beda0ae51deb590'),
                    ("Krish", 19, None),
                    ("John", 18, '376f909f8c9363098a1d7d8f14b25a9b344a102d6e2090d13f913dce518d64c2'),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("phone_no", StringType(), True)])
            },
            "obfuscate_columns": [
                {
                    'column_name': 'phone_no',
                    'type': 'HASHING',
                    'details': {
                        'algorithm': 'SHA-2',
                        'bit_length': 256
                    }
                }
            ]

        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "6432 5687 1398 5432"),
                    ("Joseph", 21, "7633 6543 9876 0032"),
                    ("Krish", 19, "4634 1871 8742 3400"),
                    ("John", 18, "2341 1975 0000 1230"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("card_no", StringType(), True)])
            },
            "output": {
                "data": [
                    ("Tom", 20,
                     "14a59d1a3747b60e6204a65ea6c977c2a930b149c737b2e837cb9afc85c1a92acc3894e7e054342bc6c8e63f9c7a9068"),
                    ("Joseph", 21,
                     "eaa6c5809a4e78c37b84ca9cfb3bbfa1d39a5ed5e724a8a32f6c9eae7e9b597ca765a60012e5d6fba400356694d08ff7"),
                    ("Krish", 19,
                     "38e761c8830bda6925a1053179b2c6761a7f6da472ebdd14c833cc8b845be056356a378c52862f80f5d03b46c47c00e0"),
                    ("John", 18,
                     "c7b83334cd186cd9bd30b032d2f5560d75901f735cd230ca416f28da5703704f74a580a3d76b6a651a9a234207199641"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("card_no", StringType(), True)])
            },
            "obfuscate_columns": [
                {
                    'column_name': 'card_no',
                    'type': 'HASHING',
                    'details': {
                        'algorithm': 'SHA-2',
                        'bit_length': 384
                    }
                }
            ]

        },
        {
            "input": {
                "data": [
                    ("Tom", 20, "6432 5687 1398 5432"),
                    ("Joseph", 21, "7633 6543 9876 0032"),
                    ("Krish", 19, "4634 1871 8742 3400"),
                    ("John", 18, "2341 1975 0000 1230"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("card_no", StringType(), True)])
            },
            "output": {
                "data": [
                    ("Tom", 20, "6ef52886307d0bd2a81054cc11e14133"),
                    ("Joseph", 21, "3c23a37628c2ed3bcb0a3153e44981bd"),
                    ("Krish", 19, "ae93bd1b23b638c3db9ac7f47a8fdb18"),
                    ("John", 18, "e0e48dea3c8e4115b2ef486673cc96d4"),

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", IntegerType(), True),
                    StructField("card_no", StringType(), True)])
            },
            "obfuscate_columns": [
                {
                    'column_name': 'card_no',
                    'type': 'HASHING',
                    'details': {
                        'algorithm': 'MD5'
                    }
                }
            ]

        },
        {
            "input": {
                "data": [
                    ("Tom", "20", "tom7654@gmail.com"),
                    ("Joseph", "21", "Joseph876h@gmail.com"),
                    ("Krish", "19", "Krish7gf5@gmail.com"),
                    ("John", "18", "John12@gmail.com")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True),
                    StructField("email", StringType(), True)
                ])
            },
            "output": {
                "data": [
                    ("Tom", "20", "*******@gmail.com"),
                    ("Joseph", "21", "**********@gmail.com"),
                    ("Krish", "19", "*********@gmail.com"),
                    ("John", "18", "******@gmail.com")
                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True),
                    StructField("email", StringType(), True)
                ])
            },
            "obfuscate_columns": [
                {
                    'column_name': 'email',
                    'details': {

                        'unmasked_characters_from_start_length': 0,
                        'unmasked_characters_from_end_length': 10,
                        'masking_character': '*'
                    },
                    'type': 'MASKING'
                }
            ],
        },
        {
            "input": {
                "data": [
                    ("Tom", "20", "tom7654@gmail.com"),
                    ("Joseph", "21", "joseph876h@gmail.com"),
                    ("Krish", "19", "krish7gf5@gmail.com"),
                    ("John", "18", "john12@gmail.com")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True),
                    StructField("email", StringType(), True)
                ])
            },
            "output": {
                "data": [
                    ("Tom", "20", "tom****@gmail.com"),
                    ("Joseph", "21", "jos*******@gmail.com"),
                    ("Krish", "19", "kri******@gmail.com"),
                    ("John", "18", "joh***@gmail.com")
                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True),
                    StructField("email", StringType(), True)
                ])
            },
            "obfuscate_columns": [
                {
                    'column_name': 'email',
                    'details': {

                        'unmasked_characters_from_start_length': 3,
                        'unmasked_characters_from_end_length': 10,
                        'masking_character': '*'
                    },
                    'type': 'MASKING'
                }
            ],
        },
        {
            "input": {
                "data": [
                    ("Tom", "20", "tom7654@gmail.com"),
                    ("Joseph", "21", "joseph876h@gmail.com"),
                    ("Krish", "19", "krish7gf5@gmail.com"),
                    ("John", "18", "john12@gmail.com"),
                    (None, "18", "vic_rocks404@gmail.com")

                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True),
                    StructField("email", StringType(), True)
                ])
            },
            "output": {
                "data": [
                    ("Tom", "20", "tom7654@gmail.com"),
                    ("**seph", "21", "joseph876h@gmail.com"),
                    ("*rish", "19", "krish7gf5@gmail.com"),
                    ("John", "18", "john12@gmail.com"),
                    (None, "18", "vic_rocks404@gmail.com")
                ],
                "schema": StructType([
                    StructField("name", StringType(), True),
                    StructField("age", StringType(), True),
                    StructField("email", StringType(), True)
                ])
            },
            "obfuscate_columns": [
                {
                    'column_name': 'name',
                    'details': {
                        'unmasked_characters_from_end_length': 4,
                        'masking_character': '*'
                    },
                    'type': 'MASKING'
                }
            ],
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
            "exception": AnalysisException,
            "obfuscate_columns": [
                {
                    'column_name': 'age',
                    'details': {
                        'algorithm': 'SHA-2',
                        'bit_length': 256
                    },
                    'type': 'Hashing'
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
            "exception": ValidationError,
            "obfuscate_columns": [
                {
                    'column_name': 'age',
                    'type': 'HASHING'
                }
            ]
        }
    ]

}
