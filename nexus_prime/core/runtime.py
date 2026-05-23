"""
NEXUS PRIME - Core Runtime
"""
import asyncio
import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum

from nexus_prime.core.events import EventBus, Event, EventType, event_bus
from nexus_prime.config.settings import config, NexusConfig

class RuntimeState(Enum):
    INITIALIZING = "initializing"
    RUNNING = "running"
    DEGRADED = "degraded"
    PAUSED = "paused"
    SHUTTING_DOWN = "shutting_down"
    STOPPED = "stopped"

@dataclass
class Checkpoint:
    id: str
    phase: str
    timestamp: float
    state: Dict[str, Any]
    completed: List[str]
    pending: List[str]
    errors: List[str]

class NexusRuntime:
    def __init__(self):
        self.state = RuntimeState.INITIALIZING
        self.event_bus = event_bus
        self.config = config
        self.start_time = time.time()
        self.checkpoints: List[Checkpoint] = []
        self.active_tasks: Dict[str, Any] = {}
        self.errors: List[Dict[str, Any]] = []
        self._shutdown_event = asyncio.Event()
        self._state_file = Path(config.data_dir) / "runtime_state.json"
        self._state_file.parent.mkdir(parents=True, exist_ok=True)

    async def initialize(self):
        print("[NEXUS] Initializing runtime...")
        self.state = RuntimeState.INITIALIZING
        await self.event_bus.emit(Event(
            type=EventType.SYSTEM_STARTUP,
            data={"mode": self.config.runtime.mode, "version": self.config.version},
            source="runtime"
        ))
        if self._state_file.exists():
            try:
                with open(self._state_file) as f:
                    saved = json.load(f)
                print(f"[NEXUS] Resumed from previous state: {saved.get('last_phase', 'unknown')}")
            except Exception:
                pass
        self.state = RuntimeState.RUNNING
        print(f"[NEXUS] Runtime ready. Mode: {self.config.runtime.mode}")

    async def shutdown(self):
        print("[NEXUS] Shutting down...")
        self.state = RuntimeState.SHUTTING_DOWN
        await self.event_bus.emit(Event(
            type=EventType.SYSTEM_SHUTDOWN,
            data={"uptime": time.time() - self.start_time},
            source="runtime"
        ))
        self._save_state()
        self.state = RuntimeState.STOPPED
        print("[NEXUS] Shutdown complete.")

    def _save_state(self):
        state = {
            "state": self.state.value,
            "uptime": time.time() - self.start_time,
            "active_tasks": list(self.active_tasks.keys()),
            "error_count": len(self.errors),
            "last_phase": self.checkpoints[-1].phase if self.checkpoints else "none",
            "timestamp": time.time()
        }
        try:
            with open(self._state_file, "w") as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            print(f"[NEXUS] State save error: {e}")

    def create_checkpoint(self, phase: str, completed: List[str], pending: List[str], errors: List[str] = None):
        cp = Checkpoint(
            id=str(uuid.uuid4())[:8],
            phase=phase,
            timestamp=time.time(),
            state={"active_tasks": list(self.active_tasks.keys())},
            completed=completed,
            pending=pending,
            errors=errors or []
        )
        self.checkpoints.append(cp)
        self._save_state()
        return cp

    def record_error(self, source: str, error: Exception, context: Dict = None):
        import traceback
        entry = {
            "source": source,
            "error": str(error),
            "traceback": traceback.format_exc(),
            "context": context or {},
            "timestamp": time.time()
        }
        self.errors.append(entry)
        if len(self.errors) > 1000:
            self.errors = self.errors[-1000:]

    async def wait_for_shutdown(self):
        await self._shutdown_event.wait()

    def trigger_shutdown(self):
        self._shutdown_event.set()

runtime = NexusRuntime()
