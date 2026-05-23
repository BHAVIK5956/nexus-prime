from nexus_prime.agents.base import BaseAgent

class OptimizationAgent(BaseAgent):
    name = "optimization"
    role = "optimize_performance"

    async def _run(self, task: str, context: dict) -> dict:
        metrics = context.get("metrics", {})
        recommendations = []
        if metrics.get("avg_latency", 0) > 5000:
            recommendations.append("Consider using a lighter model for routing tasks")
        if metrics.get("error_rate", 0) > 0.1:
            recommendations.append("Error rate is high - enable more aggressive retries")
        if metrics.get("memory_usage_pct", 0) > 80:
            recommendations.append("Memory usage high - enable memory pruning")
        return {
            "recommendations": recommendations,
            "current_metrics": metrics,
            "confidence": 0.8 if recommendations else 0.5
        }
