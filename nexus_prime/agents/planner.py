from nexus_prime.agents.base import BaseAgent

class PlannerAgent(BaseAgent):
    name = "planner"
    role = "decompose_and_plan"

    async def _run(self, task: str, context: dict) -> dict:
        steps = self._decompose(task, context)
        return {
            "plan": {
                "goal": task,
                "steps": steps,
                "estimated_complexity": self._estimate_complexity(task),
                "risk_level": self._assess_risk(task),
            },
            "confidence": 0.8
        }

    def _decompose(self, task: str, context: dict) -> list:
        return [
            {"id": 1, "action": "analyze", "description": f"Analyze: {task}", "agent": "executor"},
            {"id": 2, "action": "plan", "description": "Create execution plan", "agent": "planner"},
            {"id": 3, "action": "execute", "description": "Execute plan steps", "agent": "executor"},
            {"id": 4, "action": "verify", "description": "Verify results", "agent": "verifier"},
        ]

    def _estimate_complexity(self, task: str) -> str:
        words = len(task.split())
        if words < 10: return "low"
        if words < 30: return "medium"
        return "high"

    def _assess_risk(self, task: str) -> str:
        risky = ["delete", "remove", "drop", "truncate", "overwrite", "system", "root", "admin"]
        if any(r in task.lower() for r in risky):
            return "high"
        return "low"
