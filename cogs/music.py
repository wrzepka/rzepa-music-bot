from typing import cast

from discord.ext import commands
import wavelink


class Music(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_wavelink_node_ready(self, payload: wavelink.NodeReadyEventPayload):
        print(f"Lavalink connected! Node: {payload.node.identifier}")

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
            return await ctx.send("I am already on voice channel!")

        channel_to_join = ctx.author.voice.channel
        await channel_to_join.connect(cls=wavelink.Player)
        await ctx.send(f"I've joined to channel: {channel_to_join.name}")
        return None

    @commands.command(name="leave")
    async def leave_channel(self, ctx: commands.Context):
        """
        Makes the bot disconnect from the current voice channel.

        The command checks if the bot is connected to any voice channel
        in the guild. If connected, it casts the voice client to a Wavelink
        Player to safely disconnect and clean up resources.

        Args:
            ctx (commands.Context): The context of the invoked Discord command.

        Returns:
            None
        """
        player: wavelink.Player = cast(wavelink.Player, ctx.voice_client)

        if not player:
            return await ctx.send("I am not on any voice channel!")

        await player.disconnect()
        await ctx.send("I left voice channel!")
        return None

    @commands.command(name="play")
    async def play_track(self, ctx: commands.Context, *, search: str):
        """
        Searches for a track or playlist and plays it in the voice channel.

        The command automatically invokes the join command if the bot is not
        connected to a voice channel. It then queries the Wavelink node using
        the provided search string (supporting both raw queries and URLs),
        adds the results to the player's internal queue, and initiates playback
        if the player is currently idle.

        Args:
            ctx (commands.Context): The context of the invoked Discord command.
            search (str): The song name, search query, or URL provided by the user.

        Returns:
            None
        """

        if not ctx.voice_client:
            await ctx.invoke(self.join_channel)
            if not ctx.voice_client:
                return None

        player: wavelink.Player = cast(wavelink.Player, ctx.voice_client)
        if search.startswith("http://") or search.startswith("https://"):
            tracks: wavelink.Search = await wavelink.Playable.search(search)
        else:
            tracks: wavelink.Search = await wavelink.Playable.search(f"scsearch:{search}")

        if not tracks:
            return await ctx.send(f"No results found for `{search}`.")

        if isinstance(tracks, wavelink.Playlist):
            added: int = await player.queue.put_wait(tracks)
            await ctx.send(f"Added playlist: **{tracks.name}** by `{tracks.author}`, ({added} tracks) to the queue.")
        else:
            track: wavelink.Playable = tracks[0]
            await player.queue.put_wait(track)
            await ctx.send(f"Added to queue: **{track.title}** by `{track.author}`")

        if not player.playing:
            await player.play(player.queue.get())

        return None


async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))
