from nexus_prime.agents.base import BaseAgent

class RecoveryAgent(BaseAgent):
    name = "recovery"
    role = "recover_from_failures"

    async def _run(self, task: str, context: dict) -> dict:
        error = context.get("error", "unknown")
        phase = context.get("phase", "unknown")
        strategies = self._classify_and_plan(error, phase)
        return {
            "strategies": strategies,
            "auto_recoverable": any(s["auto"] for s in strategies),
            "confidence": 0.75
        }

    def _classify_and_plan(self, error: str, phase: str) -> list:
        strategies = []
        error_lower = error.lower()
        if "connection" in error_lower or "timeout" in error_lower:
            strategies.append({"action": "retry_with_backoff", "auto": True, "delay": 5})
            strategies.append({"action": "switch_provider", "auto": True})
        if "memory" in error_lower or "oom" in error_lower:
            strategies.append({"action": "reduce_concurrency", "auto": True})
            strategies.append({"action": "clear_cache", "auto": True})
            strategies.append({"action": "switch_to_reduced_mode", "auto": True})
        if "not found" in error_lower or "404" in error_lower:
            strategies.append({"action": "check_configuration", "auto": False})
        if not strategies:
            strategies.append({"action": "log_and_continue", "auto": True})
            strategies.append({"action": "checkpoint_state", "auto": True})
        return strategies
