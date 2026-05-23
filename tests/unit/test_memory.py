"""Tests for memory system."""
import pytest

def test_short_term_store():
    from nexus_prime.memory.short_term import ShortTermMemory
    mem = ShortTermMemory(max_entries=5)
    mid = mem.store("test content", {"tag": "test"})
    assert mid is not None
    assert mem.size == 1

def test_short_term_search():
    from nexus_prime.memory.short_term import ShortTermMemory
    mem = ShortTermMemory()
    mem.store("hello world test")
    results = mem.search("hello")
    assert len(results) >= 1

def test_short_term_bounded():
    from nexus_prime.memory.short_term import ShortTermMemory
    mem = ShortTermMemory(max_entries=3)
    for i in range(10):
        mem.store(f"content {i}")
    assert mem.size <= 3

def test_semantic_memory():
    from nexus_prime.memory.semantic import SemanticMemory
    mem = SemanticMemory()
    fid = mem.store("Python is a programming language", confidence=0.9)
    results = mem.search("python")
    assert len(results) >= 1

def test_episodic_memory():
    from nexus_prime.memory.episodic import EpisodicMemory
    mem = EpisodicMemory()
    eid = mem.record("test_event", {"key": "value"}, importance=0.8)
    results = mem.search(event_type="test_event")
    assert len(results) >= 1

def test_procedural_memory():
    from nexus_prime.memory.procedural import ProceduralMemory
    mem = ProceduralMemory()
    pid = mem.store("deploy", [{"step": 1, "action": "build"}], tags=["devops"])
    found = mem.find(tags=["devops"])
    assert len(found) >= 1
