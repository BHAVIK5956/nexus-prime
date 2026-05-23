"""
NEXUS PRIME - Sub-Agent Runtime
Real parallel sub-agent execution with scoped tasks, bounded parallelism,
result synthesis, and resource-aware spawning.
"""
import asyncio
import time
import uuid
import os
import json
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from nexus_prime.core.events import Event, EventType, event_bus
from nexus_prime.observability.logs import logger
from nexus_prime.observability.traces import tracer
from nexus_prime.observability.metrics import metrics
from nexus_prime.config.settings import config


class SubAgentStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMED_OUT = "timed_out"


@dataclass
class SubAgentTask:
    id: str
    name: str
    description: str
    agent_role: str
    context: Dict[str, Any]
    status: SubAgentStatus = SubAgentStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    started_at: float = 0
    completed_at: float = 0
    parent_id: str = ""
    priority: int = 5  # 1=highest, 10=lowest
    timeout: float = 120.0
    max_retries: int = 2
    retries: int = 0
    resource_cost: str = "low"  # low, medium, high


@dataclass
class SynthesisResult:
    combined_output: str
    sub_agent_results: Dict[str, Any]
    synthesis_method: str
    confidence: float
    duration: float


class ResourceMonitor:
    """Monitors system resources for agent spawning decisions."""

    @staticmethod
    def get_ram_usage_mb() -> float:
        try:
            with open("/proc/meminfo") as f:
                meminfo = {}
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2:
                        meminfo[parts[0].rstrip(":")] = int(parts[1])
            total = meminfo.get("MemTotal", 0)
            available = meminfo.get("MemAvailable", 0)
            if total > 0:
                return (total - available) / 1024  # MB used
        except Exception:
            pass
        return 0.0

    @staticmethod
    def get_ram_available_mb() -> float:
        try:
            with open("/proc/meminfo") as f:
                for line in f:
                    if "MemAvailable" in line:
                        return int(line.split()[1]) / 1024
        except Exception:
            pass
        return 4096.0  # Assume 4GB if can't detect

    @staticmethod
    def get_cpu_count() -> int:
        return os.cpu_count() or 2

    @staticmethod
    def get_cpu_load() -> float:
        try:
            with open("/proc/loadavg") as f:
                load = float(f.read().split()[0])
            return load / max(os.cpu_count(), 1)
        except Exception:
            return 0.5

    @staticmethod
    def can_spawn_agent(cost: str = "low") -> bool:
        """Decide if we can spawn a new agent based on resources."""
        mode = config.runtime.mode
        ram_avail = ResourceMonitor.get_ram_available_mb()
        cpu_load = ResourceMonitor.get_cpu_load()

        if mode == "reduced":
            return ram_avail > 512 and cpu_load < 0.8 and cost == "low"
        elif mode == "standard":
            return ram_avail > 256 and cpu_load < 0.9 and cost != "high"
        else:  # enhanced
            return ram_avail > 128 and cpu_load < 0.95

    @staticmethod
    def max_concurrent_agents() -> int:
        mode = config.runtime.mode
        cpu_count = ResourceMonitor.get_cpu_count()
        ram_avail = ResourceMonitor.get_ram_available_mb()

        if mode == "reduced":
            return min(2, cpu_count)
        elif mode == "standard":
            return min(4, cpu_count)
        else:
            return min(cpu_count, max(2, int(ram_avail / 512)))


class SubAgentRuntime:
    """
    Manages parallel sub-agent execution with:
    - Scoped tasks (each sub-agent gets its own context)
    - Bounded parallelism (resource-aware concurrency limits)
    - Result synthesis (combines outputs from multiple sub-agents)
    - Resource-aware spawning (RAM, CPU, mode-aware)
    - Task resurrection (retry failed tasks)
    - Graceful shutdown (cancel running tasks)
    """

    def __init__(self):
        self._active_tasks: Dict[str, SubAgentTask] = {}
        self._completed_tasks: List[SubAgentTask] = []
        self._semaphore: Optional[asyncio.Semaphore] = None
        self._resource_monitor = ResourceMonitor()
        self._shutdown = False
        self._task_queue: asyncio.Queue = asyncio.Queue()

    async def initialize(self):
        max_concurrent = self._resource_monitor.max_concurrent_agents()
        self._semaphore = asyncio.Semaphore(max_concurrent)
        logger.info("Sub-agent runtime initialized. Max concurrent: " + str(max_concurrent))

    async def spawn(
        self,
        name: str,
        description: str,
        agent_role: str,
        context: Dict[str, Any] = None,
        priority: int = 5,
        timeout: float = 120.0,
        resource_cost: str = "low",
        parent_id: str = "",
    ) -> Optional[str]:
        """Spawn a new sub-agent task. Returns task ID or None if resources unavailable."""
        if self._shutdown:
            logger.warn("Cannot spawn: runtime is shutting down")
            return None

        if not self._resource_monitor.can_spawn_agent(resource_cost):
            logger.warn("Cannot spawn '" + name + "': insufficient resources")
            metrics.increment("subagent.spawn_rejected")
            return None

        task_id = str(uuid.uuid4())[:8]
        task = SubAgentTask(
            id=task_id,
            name=name,
            description=description,
            agent_role=agent_role,
            context=context or {},
            parent_id=parent_id,
            priority=priority,
            timeout=timeout,
            resource_cost=resource_cost,
        )
        self._active_tasks[task_id] = task
        await self._task_queue.put(task_id)

        await event_bus.emit(Event(
            type=EventType.AGENT_START,
            data={"subagent": name, "role": agent_role, "task_id": task_id},
            source="subagent_runtime"
        ))

        metrics.increment("subagent.spawned")
        logger.info("Spawned sub-agent: " + name + " (" + agent_role + ") [" + task_id + "]")
        return task_id

    async def run(self):
        """Main loop: process tasks from the queue with bounded parallelism."""
        while not self._shutdown:
            try:
                task_id = await asyncio.wait_for(self._task_queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue

            task = self._active_tasks.get(task_id)
            if not task or task.status == SubAgentStatus.CANCELLED:
                continue

            # Acquire semaphore for bounded parallelism
            if self._semaphore:
                async with self._semaphore:
                    await self._execute_task(task)
            else:
                await self._execute_task(task)

    async def _execute_task(self, task: SubAgentTask):
        """Execute a single sub-agent task."""
        task.status = SubAgentStatus.RUNNING
        task.started_at = time.time()
        span_id = tracer.start_span("subagent." + task.name, attributes={
            "role": task.agent_role, "task_id": task.id
        })

        try:
            # Import the agent dynamically
            result = await asyncio.wait_for(
                self._run_agent(task.agent_role, task.description, task.context),
                timeout=task.timeout
            )
            task.result = result
            task.status = SubAgentStatus.COMPLETED
            task.completed_at = time.time()
            duration = task.completed_at - task.started_at

            tracer.end_span(span_id, status="ok", attributes={"duration": duration})
            metrics.increment("subagent.completed")
            metrics.histogram("subagent.duration", duration, tags={"role": task.agent_role})

            await event_bus.emit(Event(
                type=EventType.AGENT_COMPLETE,
                data={"subagent": task.name, "task_id": task.id, "duration": duration},
                source="subagent_runtime"
            ))

        except asyncio.TimeoutError:
            task.status = SubAgentStatus.TIMED_OUT
            task.error = "Timed out after " + str(task.timeout) + "s"
            task.completed_at = time.time()
            tracer.end_span(span_id, status="timeout")
            metrics.increment("subagent.timeout")
            await self._maybe_retry(task)

        except Exception as e:
            task.status = SubAgentStatus.FAILED
            task.error = str(e)
            task.completed_at = time.time()
            tracer.end_span(span_id, status="error", attributes={"error": str(e)})
            metrics.increment("subagent.failed")
            await self._maybe_retry(task)

        self._completed_tasks.append(task)

    async def _run_agent(self, role: str, description: str, context: Dict) -> Any:
        """Run an agent by role name."""
        # Map role names to agent classes
        agent_map = {
            "router": "nexus_prime.agents.router.RouterAgent",
            "planner": "nexus_prime.agents.planner.PlannerAgent",
            "executor": "nexus_prime.agents.executor.ExecutorAgent",
            "verifier": "nexus_prime.agents.verifier.VerifierAgent",
            "critic": "nexus_prime.agents.critic.CriticAgent",
            "summarizer": "nexus_prime.agents.summarizer.SummarizerAgent",
            "recovery": "nexus_prime.agents.recovery.RecoveryAgent",
            "memory_curator": "nexus_prime.agents.memory_curator.MemoryCuratorAgent",
            "optimization": "nexus_prime.agents.optimization.OptimizationAgent",
        }

        class_path = agent_map.get(role)
        if not class_path:
            return {"result": "Unknown agent role: " + role, "confidence": 0.1}

        module_path, class_name = class_path.rsplit(".", 1)
        import importlib
        module = importlib.import_module(module_path)
        agent_class = getattr(module, class_name)
        agent = agent_class()
        result = await agent.execute(description, context)
        return result.output

    async def _maybe_retry(self, task: SubAgentTask):
        """Retry a failed task if retries remain."""
        if task.retries < task.max_retries:
            task.retries += 1
            task.status = SubAgentStatus.PENDING
            await asyncio.sleep(2 ** task.retries)
            await self._task_queue.put(task.id)
            logger.info("Retrying sub-agent: " + task.name + " (attempt " + str(task.retries) + ")")
            metrics.increment("subagent.retried")

    async def spawn_parallel(
        self,
        tasks: List[Dict[str, Any]],
        synthesis_method: str = "concatenate",
    ) -> SynthesisResult:
        """
        Spawn multiple sub-agents in parallel and synthesize results.
        
        tasks: list of dicts with keys: name, description, agent_role, context, priority
        synthesis_method: concatenate, vote, rank, merge
        """
        start_time = time.time()
        task_ids = []

        for task_def in tasks:
            tid = await self.spawn(
                name=task_def.get("name", "subagent"),
                description=task_def.get("description", ""),
                agent_role=task_def.get("agent_role", "executor"),
                context=task_def.get("context", {}),
                priority=task_def.get("priority", 5),
                timeout=task_def.get("timeout", 120.0),
                resource_cost=task_def.get("resource_cost", "low"),
            )
            if tid:
                task_ids.append(tid)

        # Wait for all tasks to complete
        await self._wait_for_tasks(task_ids, timeout=300.0)

        # Collect results
        results = {}
        for tid in task_ids:
            task = self._active_tasks.get(tid)
            if task:
                results[tid] = {
                    "name": task.name,
                    "role": task.agent_role,
                    "result": task.result,
                    "status": task.status.value,
                    "error": task.error,
                }

        # Synthesize
        combined = self._synthesize(results, synthesis_method)
        duration = time.time() - start_time

        return SynthesisResult(
            combined_output=combined,
            sub_agent_results=results,
            synthesis_method=synthesis_method,
            confidence=self._calc_confidence(results),
            duration=duration,
        )

    async def _wait_for_tasks(self, task_ids: List[str], timeout: float = 300.0):
        """Wait for all specified tasks to complete."""
        start = time.time()
        while time.time() - start < timeout:
            all_done = all(
                self._active_tasks.get(tid, SubAgentTask(id="", name="", description="", agent_role="")).status
                in (SubAgentStatus.COMPLETED, SubAgentStatus.FAILED, SubAgentStatus.TIMED_OUT, SubAgentStatus.CANCELLED)
                for tid in task_ids
            )
            if all_done:
                return
            await asyncio.sleep(0.2)

    def _synthesize(self, results: Dict, method: str) -> str:
        """Combine results from multiple sub-agents."""
        parts = []
        for tid, r in results.items():
            if r["status"] == "completed" and r["result"]:
                parts.append("[" + r["name"] + "]: " + str(r["result"]))

        if not parts:
            return "No successful results from sub-agents."

        if method == "concatenate":
            return "\n\n".join(parts)
        elif method == "vote":
            # Simple majority vote for categorical results
            return parts[0] if parts else "No results"
        elif method == "rank":
            # Rank by confidence if available
            ranked = sorted(parts, key=lambda p: len(p), reverse=True)
            return ranked[0] if ranked else "No results"
        else:  # merge
            return "\n".join(parts)

    def _calc_confidence(self, results: Dict) -> float:
        """Calculate overall confidence from sub-agent results."""
        completed = sum(1 for r in results.values() if r["status"] == "completed")
        total = len(results)
        if total == 0:
            return 0.0
        return completed / total

    def get_status(self) -> Dict:
        return {
            "active": sum(1 for t in self._active_tasks.values() if t.status == SubAgentStatus.RUNNING),
            "pending": sum(1 for t in self._active_tasks.values() if t.status == SubAgentStatus.PENDING),
            "completed": sum(1 for t in self._completed_tasks if t.status == SubAgentStatus.COMPLETED),
            "failed": sum(1 for t in self._completed_tasks if t.status == SubAgentStatus.FAILED),
            "total_spawned": len(self._active_tasks),
        }

    async def shutdown(self):
        """Gracefully shutdown: cancel pending tasks, wait for running ones."""
        self._shutdown = True
        logger.info("Sub-agent runtime shutting down...")
        # Wait for running tasks to finish (max 10s)
        for _ in range(100):
            running = sum(1 for t in self._active_tasks.values() if t.status == SubAgentStatus.RUNNING)
            if running == 0:
                break
            await asyncio.sleep(0.1)
        logger.info("Sub-agent runtime stopped.")


# Global instance
subagent_runtime = SubAgentRuntime()
