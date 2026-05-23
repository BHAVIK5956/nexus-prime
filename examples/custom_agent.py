"""
NEXUS PRIME - Example: Custom Agent
Shows how to create and register a custom agent.
"""
import asyncio
from nexus_prime.agents.base import BaseAgent


class DataAnalysisAgent(BaseAgent):
    """Custom agent for data analysis tasks."""

    name = "data_analyzer"
    role = "analyze_data"

    async def _run(self, task: str, context: dict) -> dict:
        # In production, this would use the model to analyze data
        data = context.get("data", [])
        if not data:
            return {
                "result": "No data provided. Pass data in context.",
                "confidence": 0.3
            }

        # Simple analysis
        if isinstance(data, list) and all(isinstance(x, (int, float)) for x in data):
            n = len(data)
            mean = sum(data) / n if n > 0 else 0
            sorted_data = sorted(data)
            median = sorted_data[n // 2] if n > 0 else 0
            return {
                "analysis": {
                    "count": n,
                    "mean": round(mean, 2),
                    "median": median,
                    "min": min(data) if data else None,
                    "max": max(data) if data else None,
                    "sum": sum(data),
                },
                "confidence": 0.9
            }

        return {
            "result": "Analyzed " + str(len(data)) + " items",
            "confidence": 0.7
        }


async def main():
    agent = DataAnalysisAgent()

    # Test with numeric data
    result = await agent.execute(
        "Analyze this dataset",
        {"data": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]}
    )
    print("Analysis result:", result.output)

    # Test with empty data
    result = await agent.execute("Analyze this dataset", {})
    print("Empty result:", result.output)

    # Show stats
    print("Agent stats:", agent.stats())


if __name__ == "__main__":
    asyncio.run(main())
