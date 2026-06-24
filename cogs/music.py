import discord
from discord.ext import commands
import wavelink


class Music(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_wavelink_node_ready(self, payload: wavelink.NodeReadyEventPayload):
        print(f"Lavalink połączony w COGu! Node: {payload.node.identifier}")

    @commands.command(name="join")
    async def join_channel(self, ctx: commands.Context):
        """
        Makes the bot join the user's current voice channel.

        The command verifies whether the user is connected to a voice channel
        and ensures the bot is not already connected to another channel before
        initializing the Wavelink player.

        Args:
            ctx (commands.Context): The context of the invoked Discord command.

        Returns:
            None
        """
        if not ctx.author.voice:
            return await ctx.send("You must join some voice channel first!")

        if ctx.voice_client:
            return await ctx.send("I am already at voice channel!")

        channel_to_join = ctx.author.voice.channel
        await channel_to_join.connect(cls=wavelink.Player)
        await ctx.send(f"I've joined to channel: {channel_to_join.name}")
        return None


async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))
