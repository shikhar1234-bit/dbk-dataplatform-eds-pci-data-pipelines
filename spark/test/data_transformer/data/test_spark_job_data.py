import datetime
from dateutil.parser import parse
from jsonschema import ValidationError
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DateType, TimestampType

test_cases = {
    "positive_test_cases": [
        {
            "input_file_path": "/test/data_transformer/data/pers.parquet",
            "output_file_path": "/test/data_transformer/data/output_pers.parquet",
            "post_process_config": [
                {
                    "add_columns": [
                        {
                            "column_name": "archive_file_path",
                            "column_type": "str",
                            "column_value": "NCR/dbk-dataplatform-eds-data-pipelines/spark/test/data_transformer/data/pers.parquet"
                        }
                    ]
                },
                {
                    "cast_columns": [
                        {
                            "column_name": "TAXID",
                            "column_type": "str"
                        }
                    ]
                },
                {
                    "obfuscate_columns": [
                        {
                            "column_name": "TAXID",
                            "type": "HASHING",
                            "details": {
                                "algorithm": "SHA-2",
                                "bit_length": 256
                            }
                        }
                    ]
                },
                {
                    "input_data": {
                        "format": "PARQUET",
                        "schema": {
                            'fields': [
                                {'metadata': {}, 'name': 'PERSNBR', 'nullable': True, 'type': 'long'},
                                {'metadata': {}, 'name': 'SPOUSEPERSNBR', 'nullable': True,
                                 'type': 'long'},
                                {'metadata': {}, 'name': 'RESTAXCTRYCD', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'CRCD', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'SALUCD', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'LASTNAME', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'LASTNAMESNDX', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'FIRSTNAME', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'FIRSTNAMESNDX', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'MDLINIT', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'MDLNAME', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'NICKNAME', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'SUFFIX', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'TAXID', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'ADDDATE', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'DATEBIRTH', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'DATEDEATH', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'DATETAXIDAPPLY', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'DATETAXCERT', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'EDUCLEVCD', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'INCOMELEVCD', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'NBRDEPND', 'nullable': True, 'type': 'long'},
                                {'metadata': {}, 'name': 'OCCPTNCD', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'MAILTYPCD', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'OWNRENT', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'CUSTKEYWORD', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'VALIDYN', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'DATELASTMAINT', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'FRGNCERTEXPDATE', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'LASTNAMEUPPER', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'FIRSTNAMEUPPER', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'RPT1042SYN', 'nullable': True,
                                 'type': 'string'}, {'metadata': {}, 'name': 'GRADDATE', 'nullable': True,
                                                     'type': 'timestamp'},
                                {'metadata': {}, 'name': 'CREDITREPORTCONSINFOCD', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'PRIVACYYN', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'PURGEYN', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'SHORTNAME', 'nullable': True, 'type': 'string'},
                                {'metadata': {}, 'name': 'PREFCULTURECD', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'SECONDSURNAME', 'nullable': True,
                                 'type': 'string'},
                                {'metadata': {}, 'name': 'LASTUPDATED', 'nullable': True,
                                 'type': 'timestamp'},
                                {'metadata': {}, 'name': 'DELETED', 'nullable': True, 'type': 'boolean'}
                            ],
                            'type': 'struct'
                        }

                    }
                },
                {
                    "output_data": {
                        "format": "PARQUET",
                        "compression": "PARQUET",
                    }
                }

            ],
        }
    ],
    "exception_test_cases": [
    ]

}
