import discord
from discord.ext import commands

from .config import Config


class PsyBot(commands.Bot):
    def __init__(self, config: Config):
        super().__init__(command_prefix=commands.when_mentioned,
                         intents=discord.Intents.none())
        self.config = config

    async def setup_hook(self):
        guild = discord.Object(id=self.config.guild_id)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)


def main():
    config = Config.load()
    bot = PsyBot(config)

    @bot.tree.command(name="psybot", description="Status PsyBot")
    async def status(interaction: discord.Interaction):
        await interaction.response.send_message(
            "PsyBot: szkielet aktywny; magazyn danych jeszcze niedostępny.",
            ephemeral=True,
        )

    bot.run(config.token)


if __name__ == "__main__":
    main()
