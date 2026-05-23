"""
NEXUS PRIME - Web UI Server
Serves the web UI and API together.
"""
import os
from pathlib import Path

UI_DIR = Path(__file__).parent

async def create_web_app():
    from aiohttp import web
    from nexus_prime.api.rest import create_rest_app
    
    # Create REST API app
    rest_app = await create_rest_app()
    
    # Create main app that serves both UI and API
    app = web.Application()
    
    # Add API routes
    for resource in rest_app.router.resources():
        app.router.add_routes(rest_app.router.resources())
    
    # Serve static files
    static_dir = UI_DIR / "static"
    if static_dir.exists():
        app.router.add_static("/static/", static_dir, name="static")
    
    # Serve index.html for root
    async def index(request):
        index_file = UI_DIR / "templates" / "index.html"
        if index_file.exists():
            return web.FileResponse(index_file)
        return web.Response(text="NEXUS PRIME Web UI - index.html not found", status=404)
    
    app.router.add_get("/", index)
    
    return app
