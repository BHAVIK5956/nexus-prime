"""
NEXUS PRIME - Short-Term Memory
"""
import time
import uuid
from typing import Any, Dict, List, Optional
from collections import deque
from dataclasses import dataclass, field

@dataclass
class MemoryEntry:
    id: str
    content: Any
    timestamp: float
    importance: float = 0.5
    metadata: Dict = field(default_factory=dict)
    access_count: int = 0

class ShortTermMemory:
    def __init__(self, max_entries: int = 20):
        self._entries: deque = deque(maxlen=max_entries)
        self._index: Dict[str, MemoryEntry] = {}

    def store(self, content: Any, metadata: Dict = None, importance: float = 0.5) -> str:
        entry = MemoryEntry(id=str(uuid.uuid4())[:8], content=content, timestamp=time.time(), importance=importance, metadata=metadata or {})
        self._entries.append(entry)
        self._index[entry.id] = entry
        return entry.id

    def get(self, memory_id: str) -> Optional[MemoryEntry]:
        entry = self._index.get(memory_id)
        if entry:
            entry.access_count += 1
        return entry

    def search(self, query: str, limit: int = 5) -> List[MemoryEntry]:
        results = []
        query_lower = query.lower()
        for entry in self._entries:
            if query_lower in str(entry.content).lower():
                entry.access_count += 1
                results.append(entry)
        return results[-limit:]

    def get_recent(self, count: int = 10) -> List[MemoryEntry]:
        return list(self._entries)[-count:]

    def summarize(self) -> str:
        if not self._entries:
            return "No memories stored."
        total = len(self._entries)
        recent = list(self._entries)[-5:]
        parts = [f"Short-term memory: {total} entries."]
        for e in recent:
            preview = str(e.content)[:80]
            parts.append(f"  [{e.id}] {preview}...")
        return "\n".join(parts)

    def clear(self):
        self._entries.clear()
        self._index.clear()

    @property
    def size(self) -> int:
        return len(self._entries)

short_term = ShortTermMemory()
