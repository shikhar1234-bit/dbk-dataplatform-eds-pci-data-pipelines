test_cases = {
    "positive_test_cases": [
        {
            "local_input_file_path": "test_data/cast_column_positive_test_case/test_data_with_parquet_file"
                                     "/local_input_file_path.parquet",
            "local_output_file_path": "test_data/cast_column_positive_test_case/test_data_with_parquet_file"
                                      "/local_output_file_path.parquet",
            "download_file_path": "test_data/cast_column_positive_test_case/test_data_with_parquet_file"
                                  "/transformed_local_input_file_path.parquet",
            "config_file_path": "test_data/cast_column_positive_test_case/test_data_with_parquet_file/"
                                "config.json"
        },
        {
            "local_input_file_path": "test_data/cast_column_positive_test_case/test_data_with_json_file"
                                     "/local_input_file_path.txt",
            "local_output_file_path": "test_data/cast_column_positive_test_case/test_data_with_json_file"
                                      "/local_output_file_path.txt",
            "download_file_path": "test_data/cast_column_positive_test_case/test_data_with_json_file"
                                  "/transformed_local_input_file_path.json",
            "config_file_path": "test_data/cast_column_positive_test_case/test_data_with_json_file/config.json"
        },
        {
            "local_input_file_path": "test_data/cast_column_positive_test_case/test_data_with_csv_file"
                                     "/local_input_file_path.csv",
            "local_output_file_path": "test_data/cast_column_positive_test_case/test_data_with_csv_file"
                                      "/local_output_file_path.parquet",
            "download_file_path": "test_data/cast_column_positive_test_case/test_data_with_csv_file"
                                  "/transformed_local_input_file_path.parquet",
            "config_file_path": "test_data/cast_column_positive_test_case/test_data_with_csv_file/config.json"

        },
    ],
    "exception_test_cases": [
        {
            "local_input_file_path": "test_data/cast_column_negative_test_case/test_data_csv_with_less_columns"
                                     "/local_input_file_paths.csv",
            "config_file_path": "test_data/cast_column_negative_test_case/test_data_csv_with_less_columns"
                                "/config.json"
        },
        {
            "local_input_file_path": "test_data/cast_column_negative_test_case/test_data_with_wrong_file_format"
                                     "/local_input_file_paths.txt",
            "config_file_path": "test_data/cast_column_negative_test_case/test_data_with_wrong_file_format"
                                "/config.json"
        }
    ]
}
