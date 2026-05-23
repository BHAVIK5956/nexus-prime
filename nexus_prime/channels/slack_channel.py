"""
NEXUS PRIME - Slack Channel Integration
Requires: pip install slack-bolt
Disabled by default. Enable: channels.slack_enabled = true
"""
import asyncio
from typing import Optional
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.config.settings import config
from nexus_prime.observability.logs import logger

try:
    from slack_bolt.async_app import AsyncApp
    HAS_SLACK = True
except ImportError:
    HAS_SLACK = False


class SlackChannel:
    def __init__(self):
        self.agent = OrchestrationAgent()
        self.app = None

    def create_app(self):
        if not HAS_SLACK:
            logger.error("slack-bolt not installed.")
            return None
        if not config.channels.slack_token:
            logger.error("Slack token not set.")
            return None
        app = AsyncApp(token=config.channels.slack_token)

        @app.event("app_mention")
        async def handle_mention(event, say):
            text = event.get("text", "").strip()
            if text:
                result = await self.agent.execute(text, {"channel": "slack", "user": event.get("user", "")})
                response = str(result.output)[:3000] if result.success else "Error: " + str(result.errors)
                await say(response)

        @app.event("message")
        async def handle_dm(event, say):
            if event.get("channel_type") == "im" and not event.get("bot_id"):
                text = event.get("text", "").strip()
                if text:
                    result = await self.agent.execute(text, {"channel": "slack", "user": event.get("user", "")})
                    response = str(result.output)[:3000] if result.success else "Error: " + str(result.errors)
                    await say(response)

        self.app = app
        return app

    async def start(self):
        app = self.create_app()
        if app:
            asyncio.create_task(app.start(port=3000))
            logger.info("Slack bot started on port 3000")

    async def stop(self):
        if self.app:
            await self.app.stop()


slack_channel = SlackChannel()
