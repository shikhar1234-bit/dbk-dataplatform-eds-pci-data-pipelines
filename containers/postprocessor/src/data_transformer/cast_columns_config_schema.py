cast_columns_schema = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "column_name": {"type": ["string","number"]},
            "column_type": {"type": "string"},
            "format": {"type": "string"},
            "default_value": {"type": "string"},  
            "errors": {"type": "string"}                               
        },
        "required": ["column_name","column_type"]
    }
}
        