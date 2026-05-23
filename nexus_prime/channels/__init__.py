from nexus_prime.channels.cli import NexusCLI

discord_channel = None
telegram_channel = None
slack_channel = None

try:
    from nexus_prime.channels.discord import discord_channel as _dc
    discord_channel = _dc
except Exception:
    pass

try:
    from nexus_prime.channels.telegram import telegram_channel as _tc
    telegram_channel = _tc
except Exception:
    pass

try:
    from nexus_prime.channels.slack_channel import slack_channel as _sc
    slack_channel = _sc
except Exception:
    pass
