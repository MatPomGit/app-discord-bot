"""Guild-scoped task commands."""
import discord
from discord import app_commands


def task_group(store, guild_id):
    group = app_commands.Group(name="zadanie", description="Zarządzanie zadaniami")

    async def allowed(interaction):
        if interaction.guild_id != guild_id:
            await interaction.response.send_message("Niedostępne na tym serwerze.", ephemeral=True)
            return False
        return True

    @group.command(name="dodaj", description="Utwórz zadanie")
    async def add(interaction: discord.Interaction, nazwa: str, opis: str = ""):
        if not await allowed(interaction):
            return
        await interaction.response.defer(ephemeral=True)
        try:
            record = await store.create_task(nazwa, opis)
        except ValueError:
            await interaction.followup.send("Nieprawidłowa nazwa lub struktura arkusza.")
            return
        await interaction.followup.send(f"Utworzono zadanie: `{record['id']}`",
                                        allowed_mentions=discord.AllowedMentions.none())

    @group.command(name="lista", description="Wyświetl ostatnie zadania")
    async def list_tasks(interaction: discord.Interaction):
        if not await allowed(interaction):
            return
        await interaction.response.defer(ephemeral=True)
        records = await store.list("Tasks")
        lines = [f"{r['id']} | {str(r['title'])[:80]} | {r['status']}"
                 for r in records[-10:]]
        await interaction.followup.send("\n".join(lines)[:1900] or "Brak zadań.",
                                        allowed_mentions=discord.AllowedMentions.none())

    return group
