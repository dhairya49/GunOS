import importlib
from typing import Dict

from gun_os.tools.base import Tool
from gun_os.utils.logging import logger


class PluginLoader:
    def __init__(self) -> None:
        self.plugins: Dict[str, Tool] = {}

    def load(self, dotted_paths: list[str]) -> Dict[str, Tool]:
        for path in dotted_paths:
            try:
                module_path, attr = path.rsplit(':', 1)
                module = importlib.import_module(module_path)
                tool_cls = getattr(module, attr)
                tool: Tool = tool_cls()
                self.plugins[tool.name] = tool
                logger.info('Loaded plugin tool: %s', tool.name)
            except Exception as exc:  # pylint: disable=broad-except
                logger.exception('Failed to load plugin %s: %s', path, exc)
        return self.plugins
