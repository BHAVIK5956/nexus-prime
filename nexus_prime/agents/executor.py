"""
NEXUS PRIME - Executor Agent
Uses the model to execute tasks and produce useful output.
"""
from nexus_prime.agents.base import BaseAgent
from nexus_prime.core.models import orchestrator


class ExecutorAgent(BaseAgent):
    name = "executor"
    role = "execute_tasks"

    async def _run(self, task: str, context: dict) -> dict:
        system_prompt = """You are the Executor agent of NEXUS PRIME, a local AI operating system.

Your job is to directly respond to the user's request with a helpful, complete answer.
- If the user says hello, respond warmly and tell them what NEXUS PRIME is.
- If the user asks a question, answer it fully.
- If the user gives a task, describe what you would do or have done.
- Always provide a substantive response. Never return empty or one-word answers.

Be concise but helpful. Aim for 2-5 sentences minimum."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": task}
        ]

        try:
            result = await orchestrator.chat(messages, temperature=0.7, task_type="general")
            # Ensure we always have some response text
            if not result or not result.strip():
                result = "I understand your request: '" + task + "'. I'm ready to help but my AI backend returned an empty response. This may indicate the model needs adjustment."
            return {"result": result, "confidence": 0.85, "method": "llm"}
        except Exception as e:
            return {
                "result": "I encountered an issue processing your request: " + str(e) + "\n\nNEXUS PRIME is still operational. Try rephrasing your request or check your AI backend connection.",
                "confidence": 0.3, "method": "error_fallback",
                "error": str(e)
            }
