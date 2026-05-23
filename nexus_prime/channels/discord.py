"""
NEXUS PRIME - Discord Channel Integration
Requires: pip install discord.py
Disabled by default. Enable: channels.discord_enabled = true
"""
import asyncio
from typing import Optional, TYPE_CHECKING
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.config.settings import config
from nexus_prime.observability.logs import logger

try:
    import discord
    from discord.ext import commands as _commands
    HAS_DISCORD = True
except ImportError:
    HAS_DISCORD = False
    _commands = None  # type: ignore


class DiscordChannel:
    def __init__(self):
        self.agent = OrchestrationAgent()
        self.bot = None
        self._running = False

    def create_bot(self):
        if not HAS_DISCORD:
            logger.error("discord.py not installed. Run: pip install discord.py")
            return None
        if not config.channels.discord_token:
            logger.error("Discord token not set.")
            return None
        intents = discord.Intents.default()
        intents.message_content = True
        bot = _commands.Bot(command_prefix="!nexus ", intents=intents)

        @bot.event
        async def on_ready():
            logger.info("Discord bot ready: " + str(bot.user))

        @bot.event
        async def on_message(message):
            if message.author == bot.user:
                return
            if bot.user.mentioned_in(message) or message.content.startswith("!nexus"):
                async with message.channel.typing():
                    task = message.content.replace("<@" + str(bot.user.id) + ">", "").replace("!nexus", "").strip()
                    if task:
                        result = await self.agent.execute(task, {"channel": "discord", "user": str(message.author)})
                        response = str(result.output)[:2000] if result.success else "Error: " + str(result.errors)
                        await message.channel.send(response)
            await bot.process_commands(message)

        @bot.command()
        async def status(ctx):
            stats = self.agent.get_all_stats()
            lines = ["**NEXUS PRIME Agent Status**"]
            for name, s in stats.items():
                lines.append("  " + name + ": " + str(s["calls"]) + " calls, " + str(s["errors"]) + " errors")
            await ctx.send("\\n".join(lines))

        self.bot = bot
        return bot

    async def start(self):
        bot = self.create_bot()
        if bot:
            self._running = True
            await bot.start(config.channels.discord_token)

    async def stop(self):
        if self.bot:
            await self.bot.close()
            self._running = False


discord_channel = DiscordChannel()
