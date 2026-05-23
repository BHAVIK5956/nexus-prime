"""
NEXUS PRIME - Base Agent
"""
import time
import uuid
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from nexus_prime.core.events import Event, EventType, event_bus

@dataclass
class AgentResult:
    success: bool
    output: Any
    agent_name: str
    duration: float
    confidence: float = 1.0
    metadata: Dict = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

class BaseAgent:
    name: str = "base"
    role: str = "base"

    def __init__(self):
        self.id = str(uuid.uuid4())[:8]
        self.call_count = 0
        self.total_duration = 0.0
        self.error_count = 0

    async def execute(self, task: str, context: Dict = None) -> AgentResult:
        start = time.time()
        trace_id = str(uuid.uuid4())[:8]
        await event_bus.emit(Event(
            type=EventType.AGENT_START,
            data={"agent": self.name, "task": task[:100], "trace_id": trace_id},
            source=self.name, trace_id=trace_id
        ))
        try:
            result = await self._run(task, context or {})
            duration = time.time() - start
            self.call_count += 1
            self.total_duration += duration
            agent_result = AgentResult(
                success=True, output=result, agent_name=self.name,
                duration=duration, confidence=result.get("confidence", 0.8) if isinstance(result, dict) else 0.8
            )
            await event_bus.emit(Event(
                type=EventType.AGENT_COMPLETE,
                data={"agent": self.name, "duration": duration, "trace_id": trace_id},
                source=self.name, trace_id=trace_id
            ))
            return agent_result
        except Exception as e:
            duration = time.time() - start
            self.error_count += 1
            await event_bus.emit(Event(
                type=EventType.AGENT_ERROR,
                data={"agent": self.name, "error": str(e), "trace_id": trace_id},
                source=self.name, trace_id=trace_id
            ))
            return AgentResult(
                success=False, output=None, agent_name=self.name,
                duration=duration, confidence=0.0, errors=[str(e)]
            )

    async def _run(self, task: str, context: Dict) -> Any:
        raise NotImplementedError

    def stats(self) -> Dict:
        return {
            "name": self.name, "calls": self.call_count,
            "errors": self.error_count,
            "avg_duration": self.total_duration / max(self.call_count, 1)
        }
