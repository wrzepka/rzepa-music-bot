import logging
import os

import discord
import wavelink
from discord.ext import commands
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
LAVALINK_PASSWORD = os.getenv("LAVALINK_PASSWORD", "youshallnotpass")
LAVALINK_URI = os.getenv("LAVALINK_URI", "http://localhost:2333")

intents = discord.Intents.default()
intents.message_content = True


class RzepaBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        node = wavelink.Node(uri=LAVALINK_URI, password=LAVALINK_PASSWORD)
        await wavelink.Pool.connect(nodes=[node], client=self)

        await self.load_extension("cogs.music")


bot = RzepaBot()


@bot.command()
async def ping(ctx):
    await ctx.send(f"Pong! Bot latency: {round(bot.latency * 1000)}ms")


if __name__ == "__main__":
    if not TOKEN:
        print("[ERROR]: lack of DISCORD_TOKEN inside of .env file")
    else:
        bot.run(TOKEN)
