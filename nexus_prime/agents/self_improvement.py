"""
NEXUS PRIME - Self-Improving Layer
Runs benchmarks, compares strategies, analyzes failures.
"""
import asyncio
import time
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from nexus_prime.config.settings import config
from nexus_prime.observability.logs import logger
from nexus_prime.observability.metrics import metrics
from nexus_prime.core.runtime import runtime


@dataclass
class BenchmarkResult:
    name: str
    duration: float
    success: bool
    tokens_used: int = 0
    accuracy: float = 0.0
    timestamp: float = field(default_factory=time.time)
    notes: str = ""


@dataclass
class StrategyComparison:
    strategy_a: str
    strategy_b: str
    winner: str
    improvement_pct: float
    details: Dict[str, Any]


class SelfImprovementLayer:
    """
    Practical controlled self-improvement:
    - Benchmark runs for common tasks
    - Strategy comparison (different approaches)
    - Failure analysis and pattern detection
    - Performance reporting
    - Routing optimization based on history
    """

    def __init__(self):
        self._benchmarks: List[BenchmarkResult] = []
        self._strategies: List[StrategyComparison] = []
        self._failure_log: List[Dict] = []
        self._benchmark_dir = Path(config.data_dir) / "benchmarks"
        self._benchmark_dir.mkdir(parents=True, exist_ok=True)

    async def run_benchmark(self, name: str, task_fn, iterations: int = 3) -> BenchmarkResult:
        """Run a benchmark task multiple times and record results."""
        times = []
        successes = 0
        for i in range(iterations):
            start = time.time()
            try:
                await task_fn()
                successes += 1
                times.append(time.time() - start)
            except Exception as e:
                times.append(time.time() - start)
                logger.warn("Benchmark '" + name + "' iteration " + str(i) + " failed: " + str(e))

        avg_time = sum(times) / len(times) if times else 0
        result = BenchmarkResult(
            name=name,
            duration=avg_time,
            success=(successes == iterations),
            accuracy=successes / iterations,
            notes=str(successes) + "/" + str(iterations) + " passed"
        )
        self._benchmarks.append(result)
        metrics.histogram("benchmark.duration", avg_time, tags={"name": name})
        logger.info("Benchmark '" + name + "': " + str(round(avg_time, 2)) + "s avg, " + str(round(result.accuracy * 100)) + "% success")
        return result

    def compare_strategies(self, name: str, strategy_a_result: Dict,
                           strategy_b_result: Dict) -> StrategyComparison:
        """Compare two strategies and determine the winner."""
        score_a = strategy_a_result.get("score", 0) * strategy_a_result.get("speed_weight", 1.0)
        score_b = strategy_b_result.get("score", 0) * strategy_b_result.get("speed_weight", 1.0)

        if score_a > score_b:
            winner = "A"
            improvement = ((score_a - score_b) / max(score_b, 0.01)) * 100
        else:
            winner = "B"
            improvement = ((score_b - score_a) / max(score_a, 0.01)) * 100

        comparison = StrategyComparison(
            strategy_a=strategy_a_result.get("name", "A"),
            strategy_b=strategy_b_result.get("name", "B"),
            winner=winner,
            improvement_pct=improvement,
            details={"a": strategy_a_result, "b": strategy_b_result}
        )
        self._strategies.append(comparison)
        logger.info("Strategy comparison '" + name + "': " + winner + " wins by " + str(round(improvement, 1)) + "%")
        return comparison

    def analyze_failures(self) -> Dict:
        """Analyze failure patterns from the error log."""
        from nexus_prime.core.runtime import runtime as rt
        errors = rt.errors

        if not errors:
            return {"total": 0, "patterns": {}, "recommendations": []}

        patterns = {}
        for e in errors[-100:]:
            src = e.get("source", "unknown")
            patterns[src] = patterns.get(src, 0) + 1

        recommendations = []
        total = len(errors)
        for src, count in sorted(patterns.items(), key=lambda x: x[1], reverse=True):
            pct = (count / total) * 100
            if pct > 30:
                recommendations.append("High error rate from '" + src + "' (" + str(round(pct)) + "%) - investigate")
            if src == "model" and pct > 20:
                recommendations.append("Model errors are high - consider switching provider or model")
            if src == "memory" and pct > 10:
                recommendations.append("Memory errors detected - check disk space and permissions")

        analysis = {"total": total, "patterns": patterns, "recommendations": recommendations}
        self._failure_log.append(analysis)
        return analysis

    def get_performance_report(self) -> Dict:
        """Generate a comprehensive performance report."""
        report = {
            "timestamp": time.time(),
            "uptime": time.time() - runtime.start_time,
            "total_benchmarks": len(self._benchmarks),
            "total_comparisons": len(self._strategies),
            "total_errors": len(runtime.errors),
            "benchmarks": [],
            "strategies": [],
            "failure_analysis": self.analyze_failures(),
            "routing_stats": {},
        }

        # Benchmark summary
        for b in self._benchmarks[-20:]:
            report["benchmarks"].append({
                "name": b.name, "duration": round(b.duration, 2),
                "accuracy": round(b.accuracy, 2), "notes": b.notes
            })

        # Strategy summary
        for s in self._strategies[-10:]:
            report["strategies"].append({
                "a": s.strategy_a, "b": s.strategy_b,
                "winner": s.winner, "improvement": round(s.improvement_pct, 1)
            })

        # Routing stats
        from nexus_prime.core.models import orchestrator
        report["routing_stats"] = orchestrator.get_routing_stats()

        return report

    def get_optimization_recommendations(self) -> List[str]:
        """Generate optimization recommendations based on observed performance."""
        recs = []

        # Check benchmark trends
        if self._benchmarks:
            recent = self._benchmarks[-5:]
            avg_time = sum(b.duration for b in recent) / len(recent)
            if avg_time > 10:
                recs.append("Average task time is high (" + str(round(avg_time, 1)) + "s) - consider a lighter model for routing")

            avg_accuracy = sum(b.accuracy for b in recent) / len(recent)
            if avg_accuracy < 0.8:
                recs.append("Accuracy is low (" + str(round(avg_accuracy * 100)) + "%) - try a stronger model or adjust prompts")

        # Check resource usage
        try:
            import psutil
            mem = psutil.virtual_memory()
            if mem.percent > 85:
                recs.append("Memory usage is high (" + str(mem.percent) + "%) - enable memory pruning or reduce concurrency")
            cpu = psutil.cpu_percent(interval=0.1)
            if cpu > 90:
                recs.append("CPU usage is high (" + str(cpu) + "%) - reduce max_concurrent_tasks")
        except Exception:
            pass

        # Check failure patterns
        failure_analysis = self.analyze_failures()
        recs.extend(failure_analysis.get("recommendations", []))

        # Check routing
        from nexus_prime.core.models import orchestrator
        routing = orchestrator.get_routing_stats()
        if routing:
            for key, stats in routing.items():
                if stats.get("avg_latency", 0) > 5000:
                    recs.append("High latency for " + key + " (" + str(round(stats["avg_latency"])) + "ms) - consider a faster provider")

        if not recs:
            recs.append("System is performing well - no optimizations needed")

        return recs


# Global instance
self_improver = SelfImprovementLayer()
