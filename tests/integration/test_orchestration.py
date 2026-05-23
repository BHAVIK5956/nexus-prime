"""Integration tests for orchestration."""
import pytest
import asyncio

def test_full_pipeline():
    from nexus_prime.agents.orchestration import OrchestrationAgent
    agent = OrchestrationAgent()
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("summarize the benefits of local AI", {})
    )
    assert result.success
    assert result.output["status"] == "complete"

def test_agent_stats():
    from nexus_prime.agents.orchestration import OrchestrationAgent
    agent = OrchestrationAgent()
    asyncio.get_event_loop().run_until_complete(
        agent.execute("test task", {})
    )
    stats = agent.get_all_stats()
    assert "router" in stats
    assert "executor" in stats
