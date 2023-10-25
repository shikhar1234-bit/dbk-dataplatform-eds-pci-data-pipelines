remove_rows_config = {
    "type": "object",
    "properties": {
        "task_name": {"type": ["string"]},
        "rows": {
            "type": "object",
            "properties": {
                "top": {
                    "type": "integer"
                },
                "bottom": {
                    "type": "integer"
                }
            },
            "anyOf": [
                {
                    "required": ["top"]
                },
                {
                    "required": ["bottom"]
                },
                {
                    "required": ["top", "bottom"]
                }
            ]
        },
        "row_indexes": {"type": "array", "items": {"type": ["integer"]}},
    },
    "oneOf": [
        {
            "required": [
                "rows"
            ]
        },
        {
            "required": [
                "row_indexes"
            ]
        }
    ]
}