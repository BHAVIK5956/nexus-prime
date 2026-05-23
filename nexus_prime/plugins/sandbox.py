"""
NEXUS PRIME - Plugin Sandbox
"""
import os
import sys
import resource
from typing import List, Set

class PluginSandbox:
    def __init__(self, allowed_paths: List[str] = None, max_memory_mb: int = 256, max_cpu_time: int = 30):
        self.allowed_paths = allowed_paths or []
        self.max_memory_mb = max_memory_mb
        self.max_cpu_time = max_cpu_time

    def apply_limits(self):
        try:
            resource.setrlimit(resource.RLIMIT_AS, (self.max_memory_mb * 1024 * 1024, self.max_memory_mb * 1024 * 1024))
            resource.setrlimit(resource.RLIMIT_CPU, (self.max_cpu_time, self.max_cpu_time))
        except Exception:
            pass

    def validate_path(self, path: str) -> bool:
        from pathlib import Path
        p = Path(path).resolve()
        for allowed in self.allowed_paths:
            try:
                p.relative_to(Path(allowed).resolve())
                return True
            except ValueError:
                continue
        return False
