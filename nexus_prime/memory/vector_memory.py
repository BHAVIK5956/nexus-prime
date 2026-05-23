"""
NEXUS PRIME - Vector Memory with Importance-Ranked Recall
Provides long-term vector storage with embedding-based retrieval,
importance scoring, memory aging, and automatic pruning.
"""
import time
import uuid
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field

from nexus_prime.config.settings import config
from nexus_prime.observability.logs import logger


@dataclass
class VectorEntry:
    id: str
    content: str
    embedding: Optional[List[float]] = None
    importance: float = 0.5
    created: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)
    access_count: int = 0
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    aging_factor: float = 1.0  # Decays over time if not accessed

    def touch(self):
        self.last_accessed = time.time()
        self.access_count += 1
        self.aging_factor = min(1.0, self.aging_factor + 0.1)

    def age(self, current_time: float):
        """Decay importance over time if not accessed."""
        days_since_access = (current_time - self.last_accessed) / 86400
        self.aging_factor = max(0.1, math.exp(-0.05 * days_since_access))
        self.importance = self.importance * self.aging_factor


try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False


class VectorMemory:
    """
    Long-term vector memory with:
    - Embedding-based semantic search
    - Importance-ranked recall
    - Memory aging and decay
    - Automatic pruning of low-importance entries
    - Persistence across restarts
    """

    def __init__(self, storage_path: str = None, max_entries: int = 10000):
        from nexus_prime.config.settings import config as cfg
        self._path = Path(storage_path or Path(cfg.data_dir) / "memory" / "vector_db.json")
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._entries: Dict[str, VectorEntry] = {}
        self._max_entries = max_entries
        self._load()

    def _embed(self, text: str) -> List[float]:
        """
        Create a simple embedding for text.
        In production, this would use a real embedding model via Ollama or sentence-transformers.
        This is a fallback TF-IDF-style hashing embedding.
        """
        # Simple hash-based embedding (384 dimensions, same as all-MiniLM-L6-v2)
        dim = 384
        vec = [0.0] * dim
        words = text.lower().split()
        for word in words:
            h = hash(word)
            for i in range(min(5, len(word))):
                idx = (h + i * 31) % dim
                vec[idx] += 1.0
        # Normalize
        if HAS_NUMPY:
            arr = np.array(vec)
            norm = np.linalg.norm(arr)
            if norm > 0:
                arr = arr / norm
            return arr.tolist()
        else:
            norm = sum(x * x for x in vec) ** 0.5
            if norm > 0:
                vec = [x / norm for x in vec]
            return vec

    def store(self, content: str, importance: float = 0.5,
              tags: List[str] = None, metadata: Dict = None) -> str:
        """Store a new memory with embedding."""
        mid = str(uuid.uuid4())[:8]
        entry = VectorEntry(
            id=mid,
            content=content,
            embedding=self._embed(content),
            importance=importance,
            tags=tags or [],
            metadata=metadata or {},
        )
        self._entries[mid] = entry

        if len(self._entries) > self._max_entries:
            self._prune()

        self._save()
        return mid

    def retrieve(self, query: str, limit: int = 10,
                 importance_threshold: float = 0.0) -> List[Dict]:
        """
        Retrieve memories by semantic similarity, ranked by combined score
        of relevance and importance.
        """
        query_emb = self._embed(query)
        current_time = time.time()
        results = []

        for eid, entry in self._entries.items():
            # Age the entry
            entry.age(current_time)

            if entry.importance < importance_threshold:
                continue

            # Calculate similarity
            score = self._similarity(query_emb, entry.embedding)
            # Combined score: relevance * importance * aging
            combined = score * entry.importance * entry.aging_factor

            results.append({
                "id": eid,
                "content": entry.content,
                "relevance": score,
                "importance": entry.importance,
                "aging_factor": entry.aging_factor,
                "combined_score": combined,
                "tags": entry.tags,
                "access_count": entry.access_count,
                "created": entry.created,
                "last_accessed": entry.last_accessed,
            })

        # Sort by combined score
        results.sort(key=lambda r: r["combined_score"], reverse=True)

        # Mark top results as accessed
        for r in results[:limit]:
            entry = self._entries.get(r["id"])
            if entry:
                entry.touch()

        self._save()
        return results[:limit]

    def search_by_tag(self, tags: List[str], limit: int = 20) -> List[Dict]:
        """Search by tags, ranked by importance."""
        results = []
        for eid, entry in self._entries.items():
            if any(t in entry.tags for t in tags):
                entry.touch()
                results.append({
                    "id": eid,
                    "content": entry.content,
                    "importance": entry.importance,
                    "tags": entry.tags,
                })
        results.sort(key=lambda r: r["importance"], reverse=True)
        return results[:limit]

    def _similarity(self, a: List[float], b: List[float]) -> float:
        """Cosine similarity between two vectors."""
        if not a or not b:
            return 0.0
        if HAS_NUMPY:
            return float(np.dot(np.array(a), np.array(b)))
        dot = sum(x * y for x, y in zip(a, b))
        return max(0.0, min(1.0, dot))

    def importance_ranked_recall(self, limit: int = 20) -> List[Dict]:
        """Get the most important memories regardless of query."""
        entries = sorted(
            self._entries.values(),
            key=lambda e: e.importance * e.aging_factor,
            reverse=True,
        )
        return [{
            "id": e.id,
            "content": e.content[:200],
            "importance": e.importance * e.aging_factor,
            "access_count": e.access_count,
        } for e in entries[:limit]]

    def _prune(self):
        """Remove low-importance entries when over capacity."""
        if len(self._entries) <= self._max_entries:
            return
        current_time = time.time()
        for entry in self._entries.values():
            entry.age(current_time)
        sorted_entries = sorted(
            self._entries.items(),
            key=lambda x: x[1].importance * x[1].aging_factor,
            reverse=True,
        )
        self._entries = dict(sorted_entries[:self._max_entries])
        pruned = len(sorted_entries) - len(self._entries)
        if pruned > 0:
            logger.info("Pruned " + str(pruned) + " low-importance memories")

    def summarize(self) -> str:
        total = len(self._entries)
        if total == 0:
            return "Vector memory is empty."
        avg_importance = sum(e.importance for e in self._entries.values()) / total
        recent = sorted(self._entries.values(), key=lambda e: e.created, reverse=True)[:5]
        parts = [
            "Vector Memory: " + str(total) + " entries, avg importance: " + str(round(avg_importance, 2)),
            "Top memories by importance:"
        ]
        for e in self.importance_ranked_recall(5):
            parts.append("  [" + str(round(e["importance"], 2)) + "] " + e["content"][:80])
        return "\n".join(parts)

    def _save(self):
        try:
            data = {
                eid: {
                    "id": e.id, "content": e.content,
                    "embedding": e.embedding, "importance": e.importance,
                    "created": e.created, "last_accessed": e.last_accessed,
                    "access_count": e.access_count, "tags": e.tags,
                    "metadata": e.metadata, "aging_factor": e.aging_factor,
                }
                for eid, e in self._entries.items()
            }
            with open(self._path, "w") as f:
                json.dump(data, f)
        except Exception as ex:
            logger.error("Vector memory save error: " + str(ex))

    def _load(self):
        if not self._path.exists():
            return
        try:
            with open(self._path) as f:
                data = json.load(f)
            for eid, d in data.items():
                self._entries[eid] = VectorEntry(
                    id=d["id"], content=d["content"],
                    embedding=d.get("embedding"),
                    importance=d.get("importance", 0.5),
                    created=d.get("created", time.time()),
                    last_accessed=d.get("last_accessed", time.time()),
                    access_count=d.get("access_count", 0),
                    tags=d.get("tags", []),
                    metadata=d.get("metadata", {}),
                    aging_factor=d.get("aging_factor", 1.0),
                )
        except Exception as ex:
            logger.error("Vector memory load error: " + str(ex))


# Global instance
vector_memory = VectorMemory()
