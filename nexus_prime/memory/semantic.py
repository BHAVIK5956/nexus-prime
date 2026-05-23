"""
NEXUS PRIME - Semantic Memory
"""
import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

class SemanticMemory:
    def __init__(self, storage_path: str = None, max_entries: int = 5000):
        self._facts: Dict[str, Dict] = {}
        self._max = max_entries
        self._path = Path(storage_path) if storage_path else None
        if self._path and self._path.exists():
            self._load()

    def store(self, fact: str, source: str = "", confidence: float = 0.8, tags: List[str] = None) -> str:
        fid = str(uuid.uuid4())[:8]
        self._facts[fid] = {"id": fid, "fact": fact, "source": source, "confidence": confidence, "tags": tags or [], "created": time.time(), "access_count": 0}
        if len(self._facts) > self._max:
            self._prune()
        self._save()
        return fid

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        results = []
        query_lower = query.lower()
        for fid, fact in self._facts.items():
            if query_lower in fact["fact"].lower():
                fact["access_count"] += 1
                results.append(fact)
        results.sort(key=lambda f: f["confidence"], reverse=True)
        return results[:limit]

    def _prune(self):
        sorted_facts = sorted(self._facts.items(), key=lambda x: x[1]["confidence"], reverse=True)
        self._facts = dict(sorted_facts[:self._max])

    def _save(self):
        if not self._path:
            return
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._path, "w") as f:
            json.dump(list(self._facts.values()), f, indent=2)

    def _load(self):
        try:
            with open(self._path) as f:
                data = json.load(f)
            self._facts = {e["id"]: e for e in data}
        except Exception:
            pass

semantic_memory = SemanticMemory()
