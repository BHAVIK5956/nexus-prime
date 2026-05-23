"""Tests for tool system."""
import pytest
import asyncio

def test_registry():
    from nexus_prime.tools.registry import ToolRegistry, ToolManifest
    reg = ToolRegistry()
    reg.register("test_tool", lambda x: x * 2, ToolManifest(name="test_tool", description="doubles"))
    tools = reg.list_tools()
    assert any(t["name"] == "test_tool" for t in tools)

def test_registry_call():
    from nexus_prime.tools.registry import ToolRegistry
    reg = ToolRegistry()
    reg.register("echo", lambda text: f"echo: {text}")
    result = asyncio.get_event_loop().run_until_complete(reg.call("echo", text="hello"))
    assert result.success
    assert "hello" in result.output

def test_registry_missing():
    from nexus_prime.tools.registry import ToolRegistry
    reg = ToolRegistry()
    result = asyncio.get_event_loop().run_until_complete(reg.call("nonexistent"))
    assert not result.success

def test_builtin_tools():
    from nexus_prime.tools.builtin import register_builtin_tools, summarize_text
    register_builtin_tools()
    result = summarize_text("First sentence. Second sentence. Third sentence.", max_length=50)
    assert len(result) > 0
