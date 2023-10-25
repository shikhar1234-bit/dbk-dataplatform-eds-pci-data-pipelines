test_cases = {
    "test_single_file": [
        {
            "local_file_path": "test_data/test_merge_file/employee1.parquet",
            "cloud_file_path": "bigquery/test-merge/employee1.parquet",
            "output_file_path": "test_data/test_merge_file/employee1.parquet",
        },
        {
            "local_file_path": "test_data/test_merge_file/employee2.parquet",
            "cloud_file_path": "bigquery/test-merge/employee2.parquet",
            "output_file_path": "test_data/test_merge_file/employee2.parquet",
        }
    ],

    "test_same_file": [
        {
            "local_file_path1": "test_data/test_merge_file/employee1.parquet",
            "cloud_file_path1": "bigquery/test-merge/employee1.parquet",
            "local_file_path2": "test_data/test_merge_file/employee1.parquet",
            "cloud_file_path2": "bigquery/test-merge/employee1.parquet",
            "output_file_path": "test_data/test_merge_file/employee1.parquet",
        }
    ],

    "test_different_file": [
        {
            "local_file_path1": "test_data/test_merge_file/employee1.parquet",
            "cloud_file_path1": "bigquery/test-merge/employee1.parquet",
            "local_file_path2": "test_data/test_merge_file/employee2.parquet",
            "cloud_file_path2": "bigquery/test-merge/employee2.parquet",
            "output_file_path": "test_data/test_merge_file/employee_output.parquet",
        }
    ]
}
