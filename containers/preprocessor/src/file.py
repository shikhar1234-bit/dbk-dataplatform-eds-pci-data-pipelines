from io import BytesIO


class File:
    """
    File object containing information about a file
    """

    def __init__(self, file_name: str, file_content: BytesIO):
        self.file_name = file_name
        self.file_content = file_content
