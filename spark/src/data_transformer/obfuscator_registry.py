from data_transformer.hashing_obfuscator import HashingColumnsObfuscator
from data_transformer.masking_obfuscator import MaskingColumnsObfuscator
from commons.logger import logger
from typing import Any

log = logger.get_logger(__name__)


class ObfuscatorRegistry:
    def __init__(self):
        self.registry = {
            HashingColumnsObfuscator.get_name(): HashingColumnsObfuscator,
            MaskingColumnsObfuscator.get_name(): MaskingColumnsObfuscator
        }

    def get_obfuscator(self, name) -> Any:
        """
        :param name: name of obfuscator
        :return: type of obfuscator
        """
        obfuscator = self.registry.get(name)
        if obfuscator is None:
            raise ValueError(f"{name} obfuscator is not defined")
        return obfuscator
