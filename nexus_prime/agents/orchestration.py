from nexus_prime.agents.base import BaseAgent, AgentResult
from nexus_prime.agents.router import RouterAgent
from nexus_prime.agents.planner import PlannerAgent
from nexus_prime.agents.executor import ExecutorAgent
from nexus_prime.agents.verifier import VerifierAgent
from nexus_prime.agents.critic import CriticAgent
from nexus_prime.agents.memory_curator import MemoryCuratorAgent
from nexus_prime.agents.summarizer import SummarizerAgent
from nexus_prime.agents.recovery import RecoveryAgent
from nexus_prime.agents.optimization import OptimizationAgent

class OrchestrationAgent(BaseAgent):
    name = "orchestrator"
    role = "coordinate_all_agents"

    def __init__(self):
        super().__init__()
        self.router = RouterAgent()
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.verifier = VerifierAgent()
        self.critic = CriticAgent()
        self.memory_curator = MemoryCuratorAgent()
        self.summarizer = SummarizerAgent()
        self.recovery = RecoveryAgent()
        self.optimization = OptimizationAgent()
        self._agents = {
            "router": self.router, "planner": self.planner,
            "executor": self.executor, "verifier": self.verifier,
            "critic": self.critic, "memory_curator": self.memory_curator,
            "summarizer": self.summarizer, "recovery": self.recovery,
            "optimization": self.optimization,
        }

    async def _run(self, task: str, context: dict) -> dict:
        results = {}
        route_result = await self.router.execute(task, context)
        results["routing"] = route_result.output
        plan_result = await self.planner.execute(task, context)
        results["planning"] = plan_result.output
        critique_result = await self.critic.execute(task, {**context, "plan": plan_result.output})
        results["critique"] = critique_result.output
        if not critique_result.output.get("approved", True):
            return {"status": "rejected", "reason": critique_result.output.get("issues", []), "results": results, "confidence": 0.3}
        exec_result = await self.executor.execute(task, context)
        results["execution"] = exec_result.output
        verify_result = await self.verifier.execute(task, {**context, "result": exec_result.output})
        results["verification"] = verify_result.output
        mem_result = await self.memory_curator.execute(task, {"action": "store", "content": str(exec_result.output), "metadata": {"task": task, "verified": verify_result.output.get("verified", False)}})
        results["memory"] = mem_result.output
        return {"status": "complete", "results": results, "confidence": min(route_result.confidence, plan_result.confidence, exec_result.confidence, verify_result.confidence)}

    def get_all_stats(self) -> dict:
        return {name: agent.stats() for name, agent in self._agents.items()}
