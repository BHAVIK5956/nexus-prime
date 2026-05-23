"""
NEXUS PRIME - Metrics Collection
"""
import time
from typing import Any, Dict, List, Optional
from collections import defaultdict

class MetricsCollector:
    def __init__(self):
        self._counters: Dict[str, int] = defaultdict(int)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, List[float]] = defaultdict(list)
        self._start_time = time.time()

    def increment(self, name: str, value: int = 1, tags: Dict[str, str] = None):
        self._counters[self._key(name, tags)] += value

    def gauge(self, name: str, value: float, tags: Dict[str, str] = None):
        self._gauges[self._key(name, tags)] = value

    def histogram(self, name: str, value: float, tags: Dict[str, str] = None):
        key = self._key(name, tags)
        self._histograms[key].append(value)
        if len(self._histograms[key]) > 1000:
            self._histograms[key] = self._histograms[key][-1000:]

    def _key(self, name: str, tags: Dict[str, str] = None) -> str:
        if not tags:
            return name
        return f"{name}{{{','.join(f'{k}={v}' for k, v in sorted(tags.items()))}}}"

    def get_summary(self) -> Dict:
        summary = {"uptime_seconds": time.time() - self._start_time, "counters": dict(self._counters), "gauges": dict(self._gauges), "histograms": {}}
        for key, values in self._histograms.items():
            if values:
                sv = sorted(values)
                summary["histograms"][key] = {"count": len(values), "min": sv[0], "max": sv[-1], "avg": sum(values) / len(values), "p50": sv[len(sv) // 2], "p95": sv[int(len(sv) * 0.95)] if len(sv) > 20 else sv[-1]}
        return summary

metrics = MetricsCollector()
