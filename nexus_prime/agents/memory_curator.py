from nexus_prime.agents.base import BaseAgent
from nexus_prime.memory.short_term import short_term

class MemoryCuratorAgent(BaseAgent):
    name = "memory_curator"
    role = "manage_memory"

    async def _run(self, task: str, context: dict) -> dict:
        action = context.get("action", "store")
        if action == "store":
            content = context.get("content", task)
            memory_id = short_term.store(content, context.get("metadata", {}))
            return {"action": "stored", "memory_id": memory_id, "confidence": 0.95}
        elif action == "retrieve":
            query = context.get("query", task)
            results = short_term.search(query)
            return {"action": "retrieved", "results": results, "confidence": 0.9}
        elif action == "summarize":
            summary = short_term.summarize()
            return {"action": "summarized", "summary": summary, "confidence": 0.85}
        else:
            return {"action": "unknown", "confidence": 0.3, "error": f"Unknown action: {action}"}
