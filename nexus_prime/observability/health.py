"""
NEXUS PRIME - Health Checks
"""
import time
import platform
import os
from typing import Dict, List
from dataclasses import dataclass

@dataclass
class HealthStatus:
    component: str
    status: str
    message: str
    last_check: float
    latency_ms: float = 0

class HealthChecker:
    def __init__(self):
        self._checks: Dict[str, callable] = {}

    def register_check(self, name: str, check_fn):
        self._checks[name] = check_fn

    async def run_checks(self) -> Dict:
        results = {}
        overall = "healthy"
        for name, check_fn in self._checks.items():
            start = time.time()
            try:
                import inspect
                if inspect.iscoroutinefunction(check_fn):
                    status, message = await check_fn()
                else:
                    status, message = check_fn()
                latency = (time.time() - start) * 1000
            except Exception as e:
                status, message = "unhealthy", str(e)
                latency = (time.time() - start) * 1000
            results[name] = {"status": status, "message": message, "latency_ms": latency}
            if status == "unhealthy":
                overall = "unhealthy"
            elif status == "degraded" and overall == "healthy":
                overall = "degraded"
        return {"overall": overall, "checks": results, "timestamp": time.time()}

    def get_system_info(self) -> Dict:
        mem_info = {}
        try:
            with open("/proc/meminfo") as f:
                for line in f:
                    if "MemTotal" in line or "MemFree" in line or "MemAvailable" in line:
                        parts = line.split()
                        mem_info[parts[0].rstrip(":")] = int(parts[1])
        except Exception:
            pass
        return {"platform": platform.platform(), "python": platform.python_version(), "cpu_count": os.cpu_count(), "memory": mem_info, "pid": os.getpid()}

health = HealthChecker()
