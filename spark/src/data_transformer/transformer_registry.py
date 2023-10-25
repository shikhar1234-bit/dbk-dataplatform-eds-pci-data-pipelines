from data_transformer.add_columns import AddColumnsTransformer
from data_transformer.cast_columns import CastColumnsTransformer
from data_transformer.obfuscate_columns import ObfuscateColumnsTransformer
from data_transformer.replace_characters import ReplaceCharactersTransformer
from commons.logger import logger
from typing import Any

log = logger.get_logger(__name__)


class TransformerRegistry:
    def __init__(self):
        self.registry = {
            AddColumnsTransformer.get_name(): AddColumnsTransformer,
            CastColumnsTransformer.get_name(): CastColumnsTransformer,
            ObfuscateColumnsTransformer.get_name(): ObfuscateColumnsTransformer,
            ReplaceCharactersTransformer.get_name(): ReplaceCharactersTransformer

        }

    def get_transformer(self, name) -> Any:
        """
        :param name: name of transformer
        :return: type of transformer
        """
        transformer = self.registry.get(name)
        if transformer is None:
            raise ValueError(f"{name} data transformer is not defined")
        log.info("returning data transformer %s", name)
        return transformer
