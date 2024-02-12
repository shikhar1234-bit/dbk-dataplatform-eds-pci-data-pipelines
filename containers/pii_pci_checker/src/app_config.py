import os
import tempfile

"""
The root directory of the project.

This variable contains the absolute path to the root directory of the project. 
It is calculated using the `os.path` module to join the absolute path of the current file's directory with the parent 
directory.
"""
ROOT_DIR: str = os.path.realpath(os.path.join(os.path.dirname(__file__), '..'))
DATASET:str = "clouddlp_dataset"
