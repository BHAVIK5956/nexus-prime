"""Tests for agent system."""
import pytest
import asyncio

def test_router_agent():
    from nexus_prime.agents.router import RouterAgent
    agent = RouterAgent()
    assert agent.name == "router"
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("plan a new feature", {})
    )
    assert result.success
    assert result.output["route"] == "planner"

def test_planner_agent():
    from nexus_prime.agents.planner import PlannerAgent
    agent = PlannerAgent()
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("build a web scraper", {})
    )
    assert result.success
    assert "plan" in result.output

def test_verifier_agent():
    from nexus_prime.agents.verifier import VerifierAgent
    agent = VerifierAgent()
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("test task", {"result": "This is a valid result with enough content."})
    )
    assert result.success

def test_critic_agent():
    from nexus_prime.agents.critic import CriticAgent
    agent = CriticAgent()
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("normal task", {})
    )
    assert result.success
    assert result.output["approved"] is True

def test_critic_blocks_dangerous():
    from nexus_prime.agents.critic import CriticAgent
    agent = CriticAgent()
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("rm -rf / important", {})
    )
    assert result.success
    assert result.output["approved"] is False

def test_recovery_agent():
    from nexus_prime.agents.recovery import RecoveryAgent
    agent = RecoveryAgent()
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("recover", {"error": "connection timeout", "phase": "test"})
    )
    assert result.success
    assert result.output["auto_recoverable"] is True
