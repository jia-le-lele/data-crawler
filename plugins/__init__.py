import importlib
import os
import pkgutil
from typing import Dict

from plugins.base import BasePlugin

_registry: Dict[str, BasePlugin] = {}


def _discover_plugins():
    """自动扫描 plugins/ 目录，注册所有 BasePlugin 子类"""
    package_dir = os.path.dirname(__file__)
    for finder, module_name, is_pkg in pkgutil.iter_modules([package_dir]):
        if module_name == "base":
            continue
        module = importlib.import_module(f"plugins.{module_name}")
        for attr_name in dir(module):
            obj = getattr(module, attr_name)
            if (
                isinstance(obj, type)
                and issubclass(obj, BasePlugin)
                and obj is not BasePlugin
            ):
                instance = obj()
                _registry[instance.name] = instance


def get_all_plugins() -> Dict[str, BasePlugin]:
    if not _registry:
        _discover_plugins()
    return _registry


def get_plugin(name: str) -> BasePlugin | None:
    return get_all_plugins().get(name)
