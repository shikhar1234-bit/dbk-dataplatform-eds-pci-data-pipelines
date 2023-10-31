replace_characters_schema = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "column_name": {"type": ["string", "number"]},
            "replace_config": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "actual_char": {"type": "string"},
                        "replace_char": {"type": "string"},

                    },
                    "required": ["actual_char"]
                }
            }
        },
        "required": ["column_name", "replace_config"]
    }

}
