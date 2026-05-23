"""
NEXUS PRIME - Example: Multi-Agent Workflow
Demonstrates how to use the orchestration agent for complex tasks.
"""
import asyncio
import json
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.memory.short_term import short_term
from nexus_prime.memory.semantic import semantic_memory
from nexus_prime.memory.procedural import procedural_memory
from nexus_prime.tools.registry import registry


async def main():
    print("=" * 60)
    print("  NEXUS PRIME - Multi-Agent Workflow Example")
    print("=" * 60)
    print()

    agent = OrchestrationAgent()

    # Task 1: Planning
    print("[Task 1] Planning a web application...")
    result = await agent.execute(
        "Plan a REST API for a todo application with user authentication",
        {}
    )
    if result.success:
        output = result.output
        if isinstance(output, dict) and "results" in output:
            planning = output["results"].get("planning", {})
            print("  Plan:", json.dumps(planning, indent=2, default=str)[:500])
    print()

    # Task 2: Code generation
    print("[Task 2] Writing code...")
    result = await agent.execute(
        "Write a Python function that validates an email address",
        {}
    )
    if result.success:
        print("  Result:", str(result.output)[:300])
    print()

    # Task 3: Store knowledge
    print("[Task 3] Storing knowledge...")
    semantic_memory.store(
        "NEXUS PRIME uses a multi-agent architecture with specialized roles",
        source="documentation",
        confidence=1.0,
        tags=["architecture", "core"]
    )
    semantic_memory.store(
        "Ollama is the recommended backend for NEXUS PRIME",
        source="documentation",
        confidence=0.9,
        tags=["backend", "ollama"]
    )
    results = semantic_memory.search("architecture")
    print("  Found", len(results), "facts about architecture")
    print()

    # Task 4: Store a procedure
    print("[Task 4] Storing a procedure...")
    procedural_memory.store(
        "deploy_nexus",
        [
            {"step": 1, "action": "Install Python 3.10+"},
            {"step": 2, "action": "Install Ollama"},
            {"step": 3, "action": "Pull model: ollama pull llama3.2:1b"},
            {"step": 4, "action": "pip install -r requirements.txt"},
            {"step": 5, "action": "python -m nexus_prime.main --mode cli"},
        ],
        description="Steps to deploy NEXUS PRIME",
        tags=["deployment", "setup"]
    )
    found = procedural_memory.find(tags=["deployment"])
    print("  Found", len(found), "deployment procedures")
    print()

    # Task 5: Use tools
    print("[Task 5] Using tools...")
    result = await registry.call("list_dir", path=".")
    if result.success:
        lines = result.output.split("\n")[:10]
        print("  Directory contents (first 10):")
        for line in lines:
            print("   ", line)
    print()

    # Task 6: Agent statistics
    print("[Task 6] Agent Statistics:")
    stats = agent.get_all_stats()
    for name, s in stats.items():
        print("  " + name + ": " + str(s["calls"]) + " calls, " + str(s["errors"]) + " errors")
    print()

    # Task 7: Short-term memory
    print("[Task 7] Short-term memory:")
    short_term.store("Last task: multi-agent workflow example", {"type": "workflow"})
    print("  " + short_term.summarize())
    print()

    print("=" * 60)
    print("  Example complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
