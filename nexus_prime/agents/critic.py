from nexus_prime.agents.base import BaseAgent

class CriticAgent(BaseAgent):
    name = "critic"
    role = "review_and_critique"

    async def _run(self, task: str, context: dict) -> dict:
        issues = []
        warnings = []
        dangerous_patterns = ["rm -rf", "format", "drop table", "delete all", "overwrite system"]
        for pattern in dangerous_patterns:
            if pattern in task.lower():
                issues.append(f"Dangerous pattern detected: '{pattern}'")
        if len(task) < 5:
            warnings.append("Task description is very short")
        return {
            "approved": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "confidence": 0.9 if not issues else 0.3
        }
