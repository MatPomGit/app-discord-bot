import logging

import discord
from discord.ext import commands

from .commands import CommandUI, context_menus, workspace_groups
from .config import Config
from .service import Service
from .sheets import SheetsStore
from .tasks import project_group, task_group


class PsyBot(commands.Bot):
    def __init__(self, config: Config):
        super().__init__(command_prefix=commands.when_mentioned,
                         intents=discord.Intents(guilds=True))
        self.config = config

    async def setup_hook(self):
        guild = discord.Object(id=self.config.guild_id)
        store = await SheetsStore.connect(self.config)
        await store.initialize(guild.id)
        ui = CommandUI(Service(store), guild.id)
        for command in [task_group(ui), project_group(ui), *workspace_groups(ui), *context_menus(ui)]:
            self.tree.add_command(command, guild=guild)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)


def main():
    config = Config.load()
    bot = PsyBot(config)

    @bot.tree.command(name="psybot", description="Status PsyBot")
    async def status(interaction: discord.Interaction):
        await interaction.response.send_message(
            "PsyBot: aktywny; magazyn danych zainicjalizowany.", ephemeral=True)

    @bot.tree.error
    async def on_error(interaction, error):
        logging.getLogger(__name__).error("Command failed: %s", type(error).__name__)
        message = "Operacja nie powiodła się. Sprawdź konfigurację lub spróbuj później."
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)

    bot.run(config.token)


if __name__ == "__main__":
    main()

