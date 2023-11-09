data_format_conversion_config = {
    "type": "object",
    "properties": {
        "task_name": {"type": ["string"]},
        "input_data": {
            "type": "object",
            "properties": {
                "format": {"type": ["string"]}
            }
        },
        "conversion_strategy": {
            "type": "object",
            "properties": {
                "xml_attributes": {"type": ["string"]}
            }
        },
        "output_data": {
            "type": "object",
            "properties": {
                "format": {"type": ["string"]}
            }
        },
    },
    "required": ["task_name", "input_data", "output_data"]
}
