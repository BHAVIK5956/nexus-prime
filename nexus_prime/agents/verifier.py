from nexus_prime.agents.base import BaseAgent

class VerifierAgent(BaseAgent):
    name = "verifier"
    role = "verify_results"

    async def _run(self, task: str, context: dict) -> dict:
        result = context.get("result", "")
        checks = self._run_checks(task, result)
        all_passed = all(c["passed"] for c in checks)
        return {
            "verified": all_passed,
            "checks": checks,
            "confidence": 0.9 if all_passed else 0.4,
            "recommendation": "pass" if all_passed else "retry"
        }

    def _run_checks(self, task: str, result: str) -> list:
        checks = []
        checks.append({"name": "output_exists", "passed": bool(result), "detail": "Result is non-empty"})
        checks.append({"name": "no_error_keywords", "passed": not any(
            w in str(result).lower() for w in ["error", "traceback", "exception", "failed"]
        ), "detail": "No error keywords in output"})
        checks.append({"name": "relevant_length", "passed": len(str(result)) > 10,
                       "detail": "Output has meaningful length"})
        return checks
