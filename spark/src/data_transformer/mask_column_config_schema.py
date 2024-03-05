masking_columns_schema = {
    "type": "object",
    "properties": {
        "column_name": {"type": ["string", "number"]},
        "type": {"type": "string"},
        "details": {
            "type": "object",
            "properties": {
                "unmasked_characters_from_start_length": {"type": "string"},
                "unmasked_characters_from_end_length": {"type": "string"},
                "masking_character": {"type": "string"}
            },
        },
    },
    "required": ["column_name", "type", "details"]
}
