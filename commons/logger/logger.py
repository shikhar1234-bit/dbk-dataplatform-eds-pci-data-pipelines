import logging
from typing import Optional
from logging.handlers import RotatingFileHandler
import sys

APP_LOGGER_NAME = 'midas-pipeline'


def setup_applogger(app_logger_name: Optional[str] = APP_LOGGER_NAME) -> None:
    """
    Configures a logger with a specified name and adds handlers to it.

    :param app_logger_name: The name of the logger to configure (default is 'simulator').
    :return: None
    """
    logger = logging.getLogger(app_logger_name)
    logger.setLevel(level=logging.INFO)
    stream_handler = logging.StreamHandler(sys.stdout)
    rotating_file_handler = RotatingFileHandler(f'logfile.log', maxBytes=500, backupCount=10)
    format = logging.Formatter('%(asctime)s %(name)s %(levelname)s:%(message)s')
    stream_handler.setFormatter(format)
    rotating_file_handler.setFormatter(format)
    logger.addHandler(stream_handler)


def get_logger(module_name: str) -> logging.Logger:
    """
    Gets a child logger with a specified name.

    :param module_name: The name of the child logger.
    :return: The child logger object.

    """
    return logging.getLogger(APP_LOGGER_NAME).getChild(module_name)


setup_applogger()
