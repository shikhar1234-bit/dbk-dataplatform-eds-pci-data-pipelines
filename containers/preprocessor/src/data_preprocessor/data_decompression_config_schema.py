data_decompression_config = {
    "type": "object",
    "properties": {
        "task_name": {"type": ["string"]},
        "compression": {"type": ["string"]},
        "files_filter": {"type": "array", "items": {"type": ["string"]}}
    },
    "required": ["task_name", "compression"]
}
