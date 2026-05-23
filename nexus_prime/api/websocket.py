"""
NEXUS PRIME - WebSocket API
"""
import json
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.core.events import EventType, event_bus

async def create_ws_app():
    from aiohttp import web
    agent = OrchestrationAgent()

    async def ws_handler(request):
        ws = web.WebSocketResponse()
        await ws.prepare(request)

        async def forwarder(event):
            try:
                await ws.send_json({"type": event.type.value, "data": event.data, "source": event.source, "timestamp": event.timestamp})
            except Exception:
                pass

        event_bus.on_any(forwarder)
        async for msg in ws:
            if msg.type == web.WSMsgType.TEXT:
                try:
                    data = json.loads(msg.data)
                    message = data.get("message", "")
                    if message:
                        result = await agent.execute(message, {})
                        await ws.send_json({"type": "response", "data": {"response": result.output, "success": result.success, "confidence": result.confidence}})
                except json.JSONDecodeError:
                    await ws.send_json({"type": "error", "data": {"error": "Invalid JSON"}})
                except Exception as e:
                    await ws.send_json({"type": "error", "data": {"error": str(e)}})
        return ws

    app = web.Application()
    app.router.add_get("/ws", ws_handler)
    return app
