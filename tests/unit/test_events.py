"""Tests for event system."""
import pytest
import asyncio

def test_event_creation():
    from nexus_prime.core.events import Event, EventType
    e = Event(type=EventType.SYSTEM_STARTUP, data={"test": True}, source="test")
    assert e.type == EventType.SYSTEM_STARTUP
    assert e.data["test"] is True
    assert e.source == "test"

def test_event_bus():
    from nexus_prime.core.events import EventBus, Event, EventType
    bus = EventBus()
    received = []
    bus.on(EventType.SYSTEM_STARTUP, lambda e: received.append(e))
    asyncio.get_event_loop().run_until_complete(
        bus.emit(Event(type=EventType.SYSTEM_STARTUP, source="test"))
    )
    assert len(received) == 1

def test_event_history():
    from nexus_prime.core.events import EventBus, Event, EventType
    bus = EventBus()
    asyncio.get_event_loop().run_until_complete(
        bus.emit(Event(type=EventType.TASK_CREATED, source="test"))
    )
    history = bus.get_history(EventType.TASK_CREATED)
    assert len(history) >= 1
