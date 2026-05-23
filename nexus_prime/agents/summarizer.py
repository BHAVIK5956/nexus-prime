from nexus_prime.agents.base import BaseAgent

class SummarizerAgent(BaseAgent):
    name = "summarizer"
    role = "compress_and_summarize"

    async def _run(self, task: str, context: dict) -> dict:
        content = context.get("content", task)
        max_length = context.get("max_length", 200)
        sentences = content.replace("! ", ". ").replace("? ", ". ").split(". ")
        summary = ". ".join(sentences[:3])
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        return {
            "summary": summary,
            "original_length": len(content),
            "summary_length": len(summary),
            "compression_ratio": len(summary) / max(len(content), 1),
            "confidence": 0.8
        }
