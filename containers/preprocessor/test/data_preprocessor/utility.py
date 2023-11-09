from io import BytesIO


def read_file_as_bytesio(file_path: str) -> BytesIO:
    """
    This function writes BytesIO object to specified filepath
    :param file_path: File to read
    :return: BytesIO file object
    """
    with open(file_path, 'rb') as file:
        file_bytes = file.read()
    bytesio_object = BytesIO(file_bytes)
    return bytesio_object
