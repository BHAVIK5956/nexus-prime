"""
NEXUS PRIME - Procedural Memory
"""
import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

class ProceduralMemory:
    def __init__(self, storage_path: str = None):
        self._procedures: Dict[str, Dict] = {}
        self._path = Path(storage_path) if storage_path else None
        if self._path and self._path.exists():
            self._load()

    def store(self, name: str, steps: List[Dict], description: str = "", tags: List[str] = None, success_rate: float = 1.0) -> str:
        pid = str(uuid.uuid4())[:8]
        self._procedures[pid] = {"id": pid, "name": name, "steps": steps, "description": description, "tags": tags or [], "success_rate": success_rate, "use_count": 0, "created": time.time(), "last_used": None}
        self._save()
        return pid

    def find(self, name: str = None, tags: List[str] = None, limit: int = 5) -> List[Dict]:
        results = list(self._procedures.values())
        if name:
            results = [p for p in results if name.lower() in p["name"].lower()]
        if tags:
            results = [p for p in results if any(t in p["tags"] for t in tags)]
        results.sort(key=lambda p: p["success_rate"], reverse=True)
        return results[:limit]

    def record_use(self, proc_id: str, success: bool):
        if proc_id in self._procedures:
            p = self._procedures[proc_id]
            p["use_count"] += 1
            p["last_used"] = time.time()
            alpha = 0.1
            p["success_rate"] = (1 - alpha) * p["success_rate"] + alpha * (1.0 if success else 0.0)
            self._save()

    def _save(self):
        if not self._path:
            return
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._path, "w") as f:
            json.dump(list(self._procedures.values()), f, indent=2)

    def _load(self):
        try:
            with open(self._path) as f:
                data = json.load(f)
            self._procedures = {e["id"]: e for e in data}
        except Exception:
            pass

procedural_memory = ProceduralMemory()
