"""
NEXUS PRIME - Plugin Registry
"""
import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

@dataclass
class PluginManifest:
    name: str
    version: str = "0.1.0"
    description: str = ""
    author: str = ""
    entry_point: str = "main.py"
    permissions: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    enabled: bool = True
    category: str = "general"

class PluginRegistry:
    def __init__(self, plugin_dir: str = None):
        from nexus_prime.config.settings import config
        self._plugin_dir = Path(plugin_dir or Path(config.data_dir) / "plugins")
        self._plugin_dir.mkdir(parents=True, exist_ok=True)
        self._plugins: Dict[str, PluginManifest] = {}
        self._load_manifests()

    def _load_manifests(self):
        for plugin_path in self._plugin_dir.iterdir():
            manifest_file = plugin_path / "plugin.json"
            if manifest_file.exists():
                try:
                    with open(manifest_file) as f:
                        data = json.load(f)
                    manifest = PluginManifest(**{k: v for k, v in data.items() if hasattr(PluginManifest, k)})
                    self._plugins[manifest.name] = manifest
                except Exception:
                    pass

    def register(self, manifest: PluginManifest):
        self._plugins[manifest.name] = manifest
        plugin_path = self._plugin_dir / manifest.name
        plugin_path.mkdir(parents=True, exist_ok=True)
        with open(plugin_path / "plugin.json", "w") as f:
            json.dump({"name": manifest.name, "version": manifest.version, "description": manifest.description, "author": manifest.author, "entry_point": manifest.entry_point, "permissions": manifest.permissions, "dependencies": manifest.dependencies, "enabled": manifest.enabled, "category": manifest.category}, f, indent=2)

    def list_plugins(self) -> List[Dict]:
        return [{"name": m.name, "version": m.version, "description": m.description, "enabled": m.enabled, "category": m.category} for m in self._plugins.values()]

    def get(self, name: str) -> Optional[PluginManifest]:
        return self._plugins.get(name)

    def enable(self, name: str) -> bool:
        if name in self._plugins:
            self._plugins[name].enabled = True
            return True
        return False

    def disable(self, name: str) -> bool:
        if name in self._plugins:
            self._plugins[name].enabled = False
            return True
        return False

plugin_registry = PluginRegistry()
