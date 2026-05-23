# ADR-003: Memory System Design

## Status: Accepted

## Context
True cognitive memory is required, not just chat history.

## Decision
Implement four-tier memory system:

1. **Short-term**: Bounded deque (default 20 entries), in-memory, LRU eviction
2. **Episodic**: Timestamped events with importance scoring, JSON persistence
3. **Semantic**: Facts with confidence scores, tag-based retrieval, JSON persistence
4. **Procedural**: Reusable workflows with success rate tracking, JSON persistence

## Memory Operations
- Store with metadata and importance
- Search with query matching
- Summarize recent entries
- Prune low-importance entries
- Persist to disk for survival across restarts
