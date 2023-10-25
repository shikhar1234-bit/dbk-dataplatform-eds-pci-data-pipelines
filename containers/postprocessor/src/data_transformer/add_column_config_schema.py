add_columns_schema = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "column_name": {"type": ["string", "number"]},
            "column_type": {"type": ["string", "number"]},
            "column_value": {"type": ["string", "number"]},
        },
        "required": ["column_name", "column_type", "column_value"]
    }

}
