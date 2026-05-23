"""
NEXUS PRIME - REST API
"""
import json
from nexus_prime.core.runtime import runtime
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.tools.registry import registry
from nexus_prime.observability.health import health
from nexus_prime.observability.metrics import metrics
from nexus_prime.config.settings import config

async def create_rest_app():
    from aiohttp import web
    agent = OrchestrationAgent()

    async def handle_chat(request):
        try:
            body = await request.json()
            message = body.get("message", "")
            if not message:
                return web.json_response({"error": "message required"}, status=400)
            result = await agent.execute(message, {})
            return web.json_response({"response": result.output, "success": result.success, "confidence": result.confidence, "duration": result.duration})
        except Exception as e:
            return web.json_response({"error": str(e)}, status=500)

    async def handle_health(request):
        h = await health.run_checks()
        return web.json_response(h)

    async def handle_metrics(request):
        return web.json_response(metrics.get_summary())

    async def handle_agents(request):
        return web.json_response(agent.get_all_stats())

    async def handle_tools(request):
        return web.json_response(registry.list_tools())

    async def handle_config(request):
        return web.json_response({"version": config.version, "mode": config.runtime.mode, "model": config.model.model, "provider": config.model.provider})

    app = web.Application()
    app.router.add_post("/api/chat", handle_chat)
    app.router.add_get("/api/health", handle_health)
    app.router.add_get("/api/metrics", handle_metrics)
    app.router.add_get("/api/agents", handle_agents)
    app.router.add_get("/api/tools", handle_tools)
    app.router.add_get("/api/config", handle_config)
    return app
