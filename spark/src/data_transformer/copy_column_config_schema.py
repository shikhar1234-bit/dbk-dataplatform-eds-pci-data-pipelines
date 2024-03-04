copy_columns_schema = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "column_name": {"type": ["string", "number"]},
            "reference_column_name": {"type": ["string", "number"]}
        },
        "required": ["column_name", "reference_column_name"]
    }

}
