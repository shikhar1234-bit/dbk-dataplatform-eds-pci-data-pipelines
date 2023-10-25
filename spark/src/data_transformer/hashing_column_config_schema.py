hashing_columns_schema = {
    "type": "object",
    "properties": {
        "column_name": {"type": ["string", "number"]},
        "type": {"type": "string"},
        "details": {
            "type": "object",
            "properties": {
                "algorithm": {"type": "string"},
                "bit_length": {"type": ["number", "string"]}
            },
        },
    },
    "required": ["column_name", "type", "details"]
}
