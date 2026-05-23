"""
NEXUS PRIME - Telegram Channel Integration
Requires: pip install python-telegram-bot
Disabled by default. Enable: channels.telegram_enabled = true
"""
import asyncio
from typing import Optional
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.config.settings import config
from nexus_prime.observability.logs import logger

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    HAS_TELEGRAM = True
except ImportError:
    HAS_TELEGRAM = False


class TelegramChannel:
    def __init__(self):
        self.agent = OrchestrationAgent()
        self.app = None

    def create_app(self):
        if not HAS_TELEGRAM:
            logger.error("python-telegram-bot not installed.")
            return None
        if not config.channels.telegram_token:
            logger.error("Telegram token not set.")
            return None
        app = Application.builder().token(config.channels.telegram_token).build()

        async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
            if update.message and update.message.text:
                result = await self.agent.execute(update.message.text, {"channel": "telegram", "user": str(update.effective_user.id)})
                response = str(result.output)[:4000] if result.success else "Error: " + str(result.errors)
                await update.message.reply_text(response)

        async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
            stats = self.agent.get_all_stats()
            lines = ["NEXUS PRIME Agent Status:"]
            for name, s in stats.items():
                lines.append("  " + name + ": " + str(s["calls"]) + " calls")
            await update.message.reply_text("\\n".join(lines))

        async def cmd_health(update: Update, context: ContextTypes.DEFAULT_TYPE):
            from nexus_prime.observability.health import health
            h = await health.run_checks()
            await update.message.reply_text("Health: " + h["overall"])

        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        app.add_handler(CommandHandler("status", cmd_status))
        app.add_handler(CommandHandler("health", cmd_health))
        self.app = app
        return app

    async def start(self):
        app = self.create_app()
        if app:
            await app.initialize()
            await app.start()
            await app.updater.start_polling()
            logger.info("Telegram bot started")

    async def stop(self):
        if self.app:
            await self.app.updater.stop()
            await self.app.stop()
            await self.app.shutdown()


telegram_channel = TelegramChannel()
