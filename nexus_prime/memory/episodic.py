"""
NEXUS PRIME - Episodic Memory
"""
import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

@dataclass
class Episode:
    id: str
    event_type: str
    content: Dict[str, Any]
    timestamp: float
    importance: float = 0.5
    tags: List[str] = field(default_factory=list)

class EpisodicMemory:
    def __init__(self, storage_path: str = None, max_episodes: int = 1000):
        self._episodes: List[Episode] = []
        self._max = max_episodes
        self._path = Path(storage_path) if storage_path else None
        if self._path and self._path.exists():
            self._load()

    def record(self, event_type: str, content: Dict, importance: float = 0.5, tags: List[str] = None) -> str:
        ep = Episode(id=str(uuid.uuid4())[:8], event_type=event_type, content=content, timestamp=time.time(), importance=importance, tags=tags or [])
        self._episodes.append(ep)
        if len(self._episodes) > self._max:
            self._episodes = self._prune()
        self._save()
        return ep.id

    def search(self, event_type: str = None, tags: List[str] = None, since: float = None, limit: int = 20) -> List[Episode]:
        results = self._episodes
        if event_type:
            results = [e for e in results if e.event_type == event_type]
        if tags:
            results = [e for e in results if any(t in e.tags for t in tags)]
        if since:
            results = [e for e in results if e.timestamp >= since]
        results.sort(key=lambda e: e.importance, reverse=True)
        return results[-limit:]

    def _prune(self) -> List[Episode]:
        self._episodes.sort(key=lambda e: e.importance, reverse=True)
        return self._episodes[:self._max]

    def _save(self):
        if not self._path:
            return
        self._path.parent.mkdir(parents=True, exist_ok=True)
        data = [{"id": e.id, "type": e.event_type, "content": e.content, "timestamp": e.timestamp, "importance": e.importance, "tags": e.tags} for e in self._episodes]
        with open(self._path, "w") as f:
            json.dump(data, f, indent=2)

    def _load(self):
        try:
            with open(self._path) as f:
                data = json.load(f)
            self._episodes = [Episode(id=e["id"], event_type=e["type"], content=e["content"], timestamp=e["timestamp"], importance=e.get("importance", 0.5), tags=e.get("tags", [])) for e in data]
        except Exception:
            pass

episodic_memory = EpisodicMemory()
