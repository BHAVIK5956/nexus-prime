"""
NEXUS PRIME - Task Scheduler
"""
import asyncio
import time
import uuid
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

class TaskPriority(Enum):
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3
    BACKGROUND = 4

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

@dataclass
class Task:
    id: str
    name: str
    coro: Any
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    retries: int = 0
    max_retries: int = 3
    created_at: float = field(default_factory=time.time)
    started_at: float = 0
    completed_at: float = 0
    timeout: float = 300.0
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

class TaskScheduler:
    def __init__(self, max_concurrent: int = 2):
        self.max_concurrent = max_concurrent
        self._queue: asyncio.PriorityQueue = asyncio.PriorityQueue()
        self._tasks: Dict[str, Task] = {}
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._completed: List[Task] = []

    async def submit(self, name: str, coro_factory: Callable, priority: TaskPriority = TaskPriority.NORMAL,
                     max_retries: int = 3, timeout: float = 300.0, dependencies: List[str] = None,
                     metadata: Dict = None) -> str:
        task_id = str(uuid.uuid4())[:8]
        task = Task(
            id=task_id, name=name, coro=coro_factory, priority=priority,
            max_retries=max_retries, timeout=timeout,
            dependencies=dependencies or [], metadata=metadata or {}
        )
        self._tasks[task_id] = task
        await self._queue.put((priority.value, task.created_at, task_id))
        return task_id

    async def run(self):
        while True:
            try:
                _, _, task_id = await asyncio.wait_for(self._queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            task = self._tasks.get(task_id)
            if not task or task.status == TaskStatus.CANCELLED:
                continue
            if task.dependencies:
                deps_done = all(
                    self._tasks.get(d, Task(id=d, name="", coro=None)).status == TaskStatus.COMPLETED
                    for d in task.dependencies
                )
                if not deps_done:
                    await self._queue.put((task.priority.value, task.created_at, task_id))
                    await asyncio.sleep(0.5)
                    continue
            asyncio.create_task(self._execute(task))

    async def _execute(self, task: Task):
        async with self._semaphore:
            task.status = TaskStatus.RUNNING
            task.started_at = time.time()
            try:
                result = await asyncio.wait_for(task.coro(), timeout=task.timeout)
                task.result = result
                task.status = TaskStatus.COMPLETED
                task.completed_at = time.time()
            except asyncio.TimeoutError:
                task.error = "Task timed out"
                await self._handle_failure(task)
            except Exception as e:
                task.error = str(e)
                await self._handle_failure(task)
            self._completed.append(task)

    async def _handle_failure(self, task: Task):
        if task.retries < task.max_retries:
            task.retries += 1
            task.status = TaskStatus.RETRYING
            await asyncio.sleep(2 ** task.retries)
            await self._queue.put((task.priority.value, task.created_at, task.id))
        else:
            task.status = TaskStatus.FAILED
            task.completed_at = time.time()

    def get_status(self) -> Dict:
        return {
            "total": len(self._tasks),
            "pending": sum(1 for t in self._tasks.values() if t.status == TaskStatus.PENDING),
            "running": sum(1 for t in self._tasks.values() if t.status == TaskStatus.RUNNING),
            "completed": sum(1 for t in self._tasks.values() if t.status == TaskStatus.COMPLETED),
            "failed": sum(1 for t in self._tasks.values() if t.status == TaskStatus.FAILED),
        }

scheduler = TaskScheduler()
