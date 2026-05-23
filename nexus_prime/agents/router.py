from nexus_prime.agents.base import BaseAgent

class RouterAgent(BaseAgent):
    name = "router"
    role = "classify_and_route"

    async def _run(self, task: str, context: dict) -> dict:
        task_lower = task.lower()
        if any(w in task_lower for w in ["plan", "strategy", "roadmap", "design", "architect"]):
            return {"route": "planner", "confidence": 0.9, "reason": "planning task detected"}
        elif any(w in task_lower for w in ["code", "implement", "build", "write", "create", "fix", "debug"]):
            return {"route": "executor", "confidence": 0.85, "reason": "implementation task"}
        elif any(w in task_lower for w in ["search", "find", "look up", "research", "fetch"]):
            return {"route": "executor", "confidence": 0.8, "reason": "research task"}
        elif any(w in task_lower for w in ["verify", "check", "validate", "test", "review"]):
            return {"route": "verifier", "confidence": 0.85, "reason": "verification task"}
        elif any(w in task_lower for w in ["summarize", "compress", "condense", "brief"]):
            return {"route": "summarizer", "confidence": 0.9, "reason": "summarization task"}
        elif any(w in task_lower for w in ["remember", "memory", "recall", "store"]):
            return {"route": "memory_curator", "confidence": 0.85, "reason": "memory task"}
        elif any(w in task_lower for w in ["recover", "fix error", "rollback", "repair"]):
            return {"route": "recovery", "confidence": 0.9, "reason": "recovery task"}
        else:
            return {"route": "executor", "confidence": 0.6, "reason": "default route"}
