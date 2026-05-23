"""
NEXUS PRIME - Plugin Loader
"""
import importlib.util
import sys
from pathlib import Path
from typing import Any, Dict, Optional
from nexus_prime.plugins.registry import plugin_registry

class PluginLoader:
    def __init__(self):
        self._loaded: Dict[str, Any] = {}

    def load(self, plugin_name: str) -> Optional[Any]:
        manifest = plugin_registry.get(plugin_name)
        if not manifest or not manifest.enabled:
            return None
        if plugin_name in self._loaded:
            return self._loaded[plugin_name]
        plugin_path = plugin_registry._plugin_dir / plugin_name / manifest.entry_point
        if not plugin_path.exists():
            return None
        try:
            spec = importlib.util.spec_from_file_location(f"nexus_plugin_{plugin_name}", plugin_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self._loaded[plugin_name] = module
            return module
        except Exception as e:
            print(f"[Plugins] Failed to load {plugin_name}: {e}")
            return None

    def unload(self, plugin_name: str):
        if plugin_name in self._loaded:
            del self._loaded[plugin_name]

    def reload(self, plugin_name: str) -> Optional[Any]:
        self.unload(plugin_name)
        return self.load(plugin_name)
