"""
NEXUS PRIME - Main Entry Point
"""
import asyncio
import sys
import os
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from nexus_prime.config.settings import config
from nexus_prime.core.runtime import runtime
from nexus_prime.core.models import orchestrator, OllamaProvider, LMStudioProvider
from nexus_prime.tools.builtin import register_builtin_tools
from nexus_prime.tools.browser import register_browser_tools
from nexus_prime.tools.computer import register_computer_tools
from nexus_prime.observability.logs import logger
from nexus_prime.observability.health import health
from nexus_prime.agents.subagent_runtime import subagent_runtime
from nexus_prime.agents.self_improvement import self_improver


async def setup_providers():
    # Ollama always uses its default port unless explicitly configured
    ollama_url = "http://localhost:11434"
    if config.model.provider == "ollama":
        ollama_url = config.model.base_url
    ollama = OllamaProvider(ollama_url)
    orchestrator.register_provider(ollama)
    lmstudio = LMStudioProvider("http://localhost:1234/v1")
    orchestrator.register_provider(lmstudio)
    discovered = await orchestrator.discover()
    if not discovered:
        logger.warn("No local AI backends detected. Install Ollama or LM Studio.")
        logger.warn("Visit: https://ollama.com/download")
    return discovered


async def run_cli():
    from nexus_prime.channels.cli import NexusCLI
    cli = NexusCLI()
    await cli.run()


async def run_web():
    from nexus_prime.ui.server import create_web_app
    from aiohttp import web
    app = await create_web_app()
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, config.channels.web_host, config.channels.web_port)
    logger.info("NEXUS PRIME Web UI: http://" + config.channels.web_host + ":" + str(config.channels.web_port))
    await site.start()
    print("\n[NEXUS] Web UI at http://" + config.channels.web_host + ":" + str(config.channels.web_port))
    print("[NEXUS] Press Ctrl+C to stop.\n")
    try:
        await runtime.wait_for_shutdown()
    finally:
        await runner.cleanup()


async def run_wizard():
    """Run the interactive setup wizard."""
    from nexus_prime.config.wizard import run_wizard
    cfg = run_wizard()
    return cfg


async def run_selftest():
    from nexus_prime.tools.registry import registry
    print("\n[NEXUS] Running self-tests...\n")
    passed = 0
    failed = 0
    tests = [
        ("Config loads", lambda: config.version == "0.1.0"),
        ("Event bus works", lambda: _test_event_bus()),
        ("Router agent routes", _test_router),
        ("Memory stores", lambda: _test_memory()),
        ("Tools register", lambda: len(registry.list_tools()) > 0),
        ("Security policies work", lambda: _test_security()),
        ("Auth works", lambda: _test_auth()),
        ("Subagent runtime init", lambda: subagent_runtime is not None),
        ("Self-improvement layer", lambda: self_improver is not None),
    ]
    for name, test_fn in tests:
        try:
            result = test_fn()
            if asyncio.iscoroutine(result):
                result = await result
            if result:
                print("  [PASS] " + name)
                passed += 1
            else:
                print("  [FAIL] " + name)
                failed += 1
        except Exception as e:
            print("  [FAIL] " + name + ": " + str(e))
            failed += 1

    # Subagent test
    try:
        await subagent_runtime.initialize()
        print("  [PASS] Subagent runtime initialized")
        passed += 1
        await subagent_runtime.shutdown()
    except Exception as e:
        print("  [FAIL] Subagent runtime: " + str(e))
        failed += 1

    # Benchmark test
    try:
        result = await self_improver.run_benchmark("selftest_bench", lambda: asyncio.sleep(0.01), iterations=3)
        if result.success:
            print("  [PASS] Benchmark runner")
            passed += 1
        else:
            print("  [FAIL] Benchmark runner")
            failed += 1
    except Exception as e:
        print("  [FAIL] Benchmark: " + str(e))
        failed += 1

    # Routing test
    try:
        decision = orchestrator._route([{"content": "test"}], task_type="general")
        if decision.provider:
            print("  [PASS] Model routing")
            passed += 1
        else:
            print("  [FAIL] Model routing (no providers)")
            failed += 1
    except Exception as e:
        print("  [FAIL] Routing: " + str(e))
        failed += 1

    print("\n[NEXUS] Self-test complete: " + str(passed) + " passed, " + str(failed) + " failed\n")
    return failed == 0


def _test_event_bus():
    from nexus_prime.core.events import EventBus, Event, EventType
    return EventBus() is not None

async def _test_router():
    from nexus_prime.agents.router import RouterAgent
    agent = RouterAgent()
    result = await agent.execute("plan a feature", {})
    return result.success and result.output.get("route") == "planner"

def _test_memory():
    from nexus_prime.memory.short_term import ShortTermMemory
    mem = ShortTermMemory()
    mem.store("test")
    return mem.size == 1

def _test_security():
    from nexus_prime.security.policies import PolicyEngine
    pol = PolicyEngine()
    ok, _ = pol.check_command("ls -la")
    return ok

def _test_auth():
    from nexus_prime.security.auth import AuthManager, Role
    auth = AuthManager()
    user, key = auth.create_user("test", Role.USER)
    return auth.authenticate(key) is not None


async def main():
    parser = argparse.ArgumentParser(description="NEXUS PRIME - Local AI Operating Layer")
    parser.add_argument("--mode", choices=["cli", "web", "api", "selftest", "wizard"], default="cli")
    parser.add_argument("--port", type=int, default=config.channels.web_port)
    parser.add_argument("--host", default=config.channels.web_host)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    if args.debug:
        config.debug = True
    config.channels.web_port = args.port
    config.channels.web_host = args.host

    # Wizard mode doesn't need full initialization
    if args.mode == "wizard":
        await run_wizard()
        return

    print("=" * 60)
    print("  NEXUS PRIME v" + config.version)
    print("  Local-First Autonomous AI Operating Layer")
    print("=" * 60)

    await runtime.initialize()
    register_builtin_tools()
    register_browser_tools()
    register_computer_tools()
    await setup_providers()
    await subagent_runtime.initialize()

    health.register_check("runtime", lambda: ("healthy", "Runtime is " + runtime.state.value))
    health.register_check("providers", lambda: ("healthy" if orchestrator.providers else "degraded", str(len(orchestrator.providers)) + " providers"))
    health.register_check("subagents", lambda: ("healthy", "Subagent runtime ready"))

    try:
        if args.mode == "selftest":
            success = await run_selftest()
            sys.exit(0 if success else 1)
        elif args.mode == "cli":
            await run_cli()
        elif args.mode in ("web", "api"):
            await run_web()
    except KeyboardInterrupt:
        pass
    finally:
        await subagent_runtime.shutdown()
        await runtime.shutdown()
        await orchestrator.close()


if __name__ == "__main__":
    asyncio.run(main())
