"""
NEXUS PRIME - Execution Traces
"""
import time
import uuid
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

@dataclass
class Span:
    id: str
    name: str
    start_time: float
    end_time: float = 0
    parent_id: str = ""
    attributes: Dict[str, Any] = field(default_factory=dict)
    status: str = "running"
    children: List["Span"] = field(default_factory=list)

class Tracer:
    def __init__(self):
        self._spans: List[Span] = []
        self._active: Dict[str, Span] = {}

    def start_span(self, name: str, parent_id: str = "", attributes: Dict = None) -> str:
        span_id = str(uuid.uuid4())[:8]
        span = Span(id=span_id, name=name, start_time=time.time(), parent_id=parent_id, attributes=attributes or {})
        self._active[span_id] = span
        if parent_id and parent_id in self._active:
            self._active[parent_id].children.append(span)
        return span_id

    def end_span(self, span_id: str, status: str = "ok", attributes: Dict = None):
        if span_id in self._active:
            span = self._active.pop(span_id)
            span.end_time = time.time()
            span.status = status
            if attributes:
                span.attributes.update(attributes)
            self._spans.append(span)

    def get_all_traces(self, limit: int = 50) -> List[Dict]:
        def to_dict(s):
            return {"id": s.id, "name": s.name, "duration_ms": (s.end_time - s.start_time) * 1000 if s.end_time else None, "status": s.status, "attributes": s.attributes, "children": [to_dict(c) for c in s.children]}
        return [to_dict(s) for s in self._spans[-limit:]]

tracer = Tracer()
