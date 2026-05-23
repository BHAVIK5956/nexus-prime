"""
Tests for new components: subagent runtime, vector memory, self-improvement, routing.
"""
import pytest
import asyncio


def test_subagent_runtime_init():
    from nexus_prime.agents.subagent_runtime import SubAgentRuntime, ResourceMonitor
    rt = SubAgentRuntime()
    assert rt is not None
    assert rt._semaphore is None  # Not initialized yet

def test_resource_monitor():
    from nexus_prime.agents.subagent_runtime import ResourceMonitor
    rm = ResourceMonitor()
    ram = rm.get_ram_available_mb()
    assert ram > 0
    cpu = rm.get_cpu_count()
    assert cpu > 0
    load = rm.get_cpu_load()
    assert load >= 0

def test_subagent_spawn_rejected_when_shutdown():
    from nexus_prime.agents.subagent_runtime import SubAgentRuntime
    rt = SubAgentRuntime()
    rt._shutdown = True
    result = asyncio.get_event_loop().run_until_complete(rt.spawn("test", "desc", "executor"))
    assert result is None

def test_vector_memory_store():
    from nexus_prime.memory.vector_memory import VectorMemory
    mem = VectorMemory(max_entries=100)
    mid = mem.store("test memory content", importance=0.8, tags=["test"])
    assert mid is not None
    assert len(mem._entries) >= 1

def test_vector_memory_retrieve():
    from nexus_prime.memory.vector_memory import VectorMemory
    mem = VectorMemory(max_entries=100)
    mem.store("Python is a great programming language", importance=0.9, tags=["python"])
    mem.store("JavaScript is used for web development", importance=0.7, tags=["javascript"])
    results = mem.retrieve("python programming", limit=5)
    assert len(results) >= 1
    assert results[0]["relevance"] > 0

def test_vector_memory_importance_ranked():
    from nexus_prime.memory.vector_memory import VectorMemory
    mem = VectorMemory(max_entries=100)
    mem.store("low importance", importance=0.2)
    mem.store("high importance", importance=0.9)
    mem.store("medium importance", importance=0.5)
    ranked = mem.importance_ranked_recall(limit=3)
    assert len(ranked) >= 1
    assert ranked[0]["importance"] >= ranked[-1]["importance"]

def test_vector_memory_aging():
    from nexus_prime.memory.vector_memory import VectorMemory, VectorEntry
    import time
    mem = VectorMemory(max_entries=100)
    mid = mem.store("aging test", importance=0.8)
    entry = mem._entries[mid]
    initial_factor = entry.aging_factor
    # Simulate time passing
    entry.last_accessed = time.time() - 86400 * 30  # 30 days ago
    entry.age(time.time())
    assert entry.aging_factor < initial_factor

def test_vector_memory_pruning():
    from nexus_prime.memory.vector_memory import VectorMemory
    mem = VectorMemory(max_entries=5)
    for i in range(10):
        mem.store("memory " + str(i), importance=0.1 + (i * 0.05))
    mem._prune()
    assert len(mem._entries) <= 5

def test_self_improvement_benchmark():
    from nexus_prime.agents.self_improvement import SelfImprovementLayer
    si = SelfImprovementLayer()
    result = asyncio.get_event_loop().run_until_complete(
        si.run_benchmark("test_bench", lambda: asyncio.sleep(0.01), iterations=3)
    )
    assert result.success
    assert result.accuracy == 1.0

def test_self_improvement_strategy_comparison():
    from nexus_prime.agents.self_improvement import SelfImprovementLayer
    si = SelfImprovementLayer()
    comp = si.compare_strategies("test",
        {"name": "strategy_a", "score": 0.8, "speed_weight": 1.0},
        {"name": "strategy_b", "score": 0.6, "speed_weight": 1.0})
    assert comp.winner == "A"
    assert comp.improvement_pct > 0

def test_self_improvement_failure_analysis():
    from nexus_prime.agents.self_improvement import SelfImprovementLayer
    si = SelfImprovementLayer()
    analysis = si.analyze_failures()
    assert "total" in analysis
    assert "patterns" in analysis
    assert "recommendations" in analysis

def test_self_improvement_recommendations():
    from nexus_prime.agents.self_improvement import SelfImprovementLayer
    si = SelfImprovementLayer()
    recs = si.get_optimization_recommendations()
    assert isinstance(recs, list)
    assert len(recs) > 0

def test_model_routing():
    from nexus_prime.core.models import ModelOrchestrator
    orch = ModelOrchestrator()
    decision = orch._route([{"content": "test message"}], task_type="general")
    assert decision.provider is not None

def test_model_capability_inference():
    from nexus_prime.core.models import ModelOrchestrator, ModelCapability
    orch = ModelOrchestrator()
    cap = orch._infer_capability("llama3.2:1b")
    assert cap.speed_rating >= 7
    assert cap.vram_mb <= 4000

def test_model_capability_vision():
    from nexus_prime.core.models import ModelOrchestrator
    orch = ModelOrchestrator()
    cap = orch._infer_capability("llava:13b")
    assert cap.supports_vision is True

def test_setup_wizard_exists():
    from nexus_prime.config.wizard import SetupWizard
    w = SetupWizard()
    assert w is not None

def test_orchestration_with_subagents():
    """Test that orchestration agent works with subagent runtime available."""
    from nexus_prime.agents.orchestration import OrchestrationAgent
    agent = OrchestrationAgent()
    result = asyncio.get_event_loop().run_until_complete(
        agent.execute("Plan a simple task", {})
    )
    assert result.success
