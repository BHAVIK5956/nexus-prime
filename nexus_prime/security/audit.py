"""
NEXUS PRIME - Audit Logger
"""
import json
import time
from pathlib import Path
from typing import Dict, List
from nexus_prime.config.settings import config

class AuditLogger:
    def __init__(self, log_dir: str = None):
        self._log_dir = Path(log_dir or config.log_dir) / "audit"
        self._log_dir.mkdir(parents=True, exist_ok=True)
        self._log_file = self._log_dir / f"audit_{int(time.time())}.jsonl"
        self._entries: List[Dict] = []

    def log(self, action: str, actor: str, resource: str, result: str = "success", details: Dict = None):
        entry = {"timestamp": time.time(), "action": action, "actor": actor, "resource": resource, "result": result, "details": details or {}}
        self._entries.append(entry)
        try:
            with open(self._log_file, "a") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass

    def get_entries(self, limit: int = 100) -> List[Dict]:
        return self._entries[-limit:]

audit = AuditLogger()
