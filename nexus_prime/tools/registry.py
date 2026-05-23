"""
NEXUS PRIME - Tool Registry
"""
import time
import uuid
import traceback
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field

@dataclass
class ToolResult:
    success: bool
    output: Any
    tool_name: str
    duration: float
    error: Optional[str] = None
    metadata: Dict = field(default_factory=dict)

@dataclass
class ToolManifest:
    name: str
    description: str
    parameters: Dict = field(default_factory=dict)
    returns: str = "str"
    permissions: List[str] = field(default_factory=list)
    safe: bool = True
    category: str = "general"

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._manifests: Dict[str, ToolManifest] = {}
        self._audit_log: List[Dict] = []

    def register(self, name: str, func: Callable, manifest: ToolManifest = None):
        self._tools[name] = func
        self._manifests[name] = manifest or ToolManifest(name=name, description="")

    async def call(self, tool_name: str, **kwargs) -> ToolResult:
        start = time.time()
        call_id = str(uuid.uuid4())[:8]
        if tool_name not in self._tools:
            return ToolResult(success=False, output=None, tool_name=tool_name, duration=0, error=f"Tool '{tool_name}' not found")
        try:
            func = self._tools[tool_name]
            import inspect
            if inspect.iscoroutinefunction(func):
                result = await func(**kwargs)
            else:
                result = func(**kwargs)
            duration = time.time() - start
            tool_result = ToolResult(success=True, output=result, tool_name=tool_name, duration=duration)
        except Exception as e:
            duration = time.time() - start
            tool_result = ToolResult(success=False, output=None, tool_name=tool_name, duration=duration, error=str(e), metadata={"traceback": traceback.format_exc()})
        self._audit_log.append({"call_id": call_id, "tool": tool_name, "success": tool_result.success, "duration": tool_result.duration, "timestamp": time.time()})
        return tool_result

    def list_tools(self) -> List[Dict]:
        return [{"name": name, "description": m.description, "category": m.category, "safe": m.safe} for name, m in self._manifests.items()]

    def get_audit_log(self, limit: int = 100) -> List[Dict]:
        return self._audit_log[-limit:]

registry = ToolRegistry()
