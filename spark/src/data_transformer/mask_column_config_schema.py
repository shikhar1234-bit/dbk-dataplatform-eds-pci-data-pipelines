masking_columns_schema = {
    "type": "object",
    "properties": {
        "column_name": {"type": ["string", "number"]},
        "type": {"type": "string"},
        "details": {
            "type": "object",
            "properties": {
                "regexp": {"type": "string"},
                "replace_char": {"type": "string"}
            },
        },
    },
    "required": ["column_name", "type", "details"]
}
