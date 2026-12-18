"""Shared Discord command handling and workspace modules."""
import io
import logging

import discord
from discord import app_commands

from .service import Actor, UserError


def safe_text(value):
    return discord.utils.escape_markdown(discord.utils.escape_mentions(str(value)))


class CommandUI:
    def __init__(self, service, guild_id):
        self.service = service
        self.guild_id = guild_id

    async def execute(self, interaction, action):
        if interaction.guild_id != self.guild_id:
            await interaction.response.send_message("Niedostępne na tym serwerze.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        actor = Actor(str(interaction.user.id), interaction.permissions.administrator)
        try:
            result = await action(actor)
        except UserError as error:
            result = str(error)
        if len(result) > 1900:
            await interaction.followup.send(
                "Wynik operacji:", file=discord.File(
                    io.BytesIO(result.encode("utf-8")), filename="rekord.txt"),
                ephemeral=True, allowed_mentions=discord.AllowedMentions.none())
        else:
            await interaction.followup.send(result, ephemeral=True,
                                            allowed_mentions=discord.AllowedMentions.none(), suppress_embeds=True)

    async def create(self, interaction, table, fields):
        async def action(actor):
            record = await self.service.create(actor, table, fields)
            return f"Utworzono: `{record['id']}`"
        await self.execute(interaction, action)

    async def edit(self, interaction, table, record_id, fields):
        async def action(actor):
            record = await self.service.edit(actor, table, record_id, fields)
            return f"Zaktualizowano: `{record['id']}`"
        await self.execute(interaction, action)

    async def claim(self, interaction, record_id):
        async def action(actor):
            record = await self.service.claim(actor, record_id)
            return f"Podjęto zadanie: `{record['id']}`"
        await self.execute(interaction, action)

    async def list(self, interaction, table, page, filters=None):
        async def action(actor):
            rows, total = await self.service.list(actor, table, page=page, filters=filters)
            lines = []
            for row in rows:
                summary = " | ".join(safe_text(v)[:70] for k, v in row.items()
                                     if k in ("title", "text", "agenda", "discord_id", "role",
                                              "status", "priority", "date", "operation", "timestamp",
                                              "actor_id", "record_id"))
                lines.append(f"`{row['id']}` | {summary[:260]}")
            return f"Strona {page} / {max(1, (total + 4) // 5)} · {total} rekordów\n" + (
                "\n".join(lines) or "Brak rekordów.")
        await self.execute(interaction, action)

    def add_list(self, group, table):
        @group.command(name="lista", description="Wyświetl listę rekordów")
        async def list_records(interaction: discord.Interaction, strona: int = 1):
            await self.list(interaction, table, strona)

    def add_details(self, group, table):
        @group.command(name="pokaz", description="Wyświetl szczegóły rekordu")
        async def details(interaction: discord.Interaction, identyfikator: str):
            async def action(actor):
                record = await self.service.get(actor, table, identyfikator)
                return "\n".join(f"**{key}**: {safe_text(value)}" for key, value in record.items())
            await self.execute(interaction, action)

    def add_field_edit(self, group, table):
        @group.command(name="edytuj", description="Zmień wskazane pole rekordu")
        async def edit(interaction: discord.Interaction, identyfikator: str, pole: str, wartosc: str):
            await self.edit(interaction, table, identyfikator, {pole: wartosc})


def workspace_groups(ui):
    members = app_commands.Group(name="czlonek", description="Role i członkowie zespołu")

    @members.command(name="dodaj", description="Zarejestruj członka i jego rolę")
    async def member_add(interaction: discord.Interaction, osoba: discord.Member, rola: str = "member"):
        await ui.create(interaction, "Members", {"discord_id": str(osoba.id), "role": rola})

    @members.command(name="rola", description="Zmień rolę członka; disabled odbiera dostęp")
    async def member_role(interaction: discord.Interaction, identyfikator: str, rola: str):
        await ui.edit(interaction, "Members", identyfikator, {"role": rola})

    resources = app_commands.Group(name="zasob", description="Zasoby zespołu")

    @resources.command(name="dodaj", description="Dodaj zasób lub odnośnik")
    async def resource_add(interaction: discord.Interaction, nazwa: str, url: str, typ: str = "link"):
        await ui.create(interaction, "Resources", {"title": nazwa, "url": url, "type": typ})

    meetings = app_commands.Group(name="spotkanie", description="Spotkania zespołu")

    @meetings.command(name="dodaj", description="Zaplanuj spotkanie (RRRR-MM-DD)")
    async def meeting_add(interaction: discord.Interaction, data: str, agenda: str, uczestnicy: str = ""):
        await ui.create(interaction, "Meetings", {"date": data, "agenda": agenda, "participants": uczestnicy})

    decisions = app_commands.Group(name="ustalenie", description="Ustalenia zespołu")

    @decisions.command(name="dodaj", description="Zapisz ustalenie")
    async def decision_add(interaction: discord.Interaction, tresc: str, projekt: str = ""):
        await ui.create(interaction, "Decisions", {"text": tresc, "project_id": projekt})

    notes = app_commands.Group(name="notatka", description="Notatki zespołu")

    @notes.command(name="dodaj", description="Zapisz notatkę")
    async def note_add(interaction: discord.Interaction, tresc: str, projekt: str = ""):
        await ui.create(interaction, "Notes", {"text": tresc, "project_id": projekt})

    archive = app_commands.Group(name="archiwum", description="Archiwum informacji zespołu")

    @archive.command(name="dodaj", description="Zapisz informację w archiwum")
    async def archive_add(interaction: discord.Interaction, tresc: str, url: str = ""):
        await ui.create(interaction, "Archive", {"text": tresc, "source_url": url})

    audit = app_commands.Group(name="audyt", description="Dziennik operacji administratora")
    pairs = [(members, "Members"), (resources, "Resources"), (meetings, "Meetings"),
             (decisions, "Decisions"), (notes, "Notes"), (archive, "Archive"),
             (audit, "AuditLog")]
    for group, table in pairs:
        ui.add_list(group, table)
        ui.add_details(group, table)
        if table in ("Resources", "Meetings", "Decisions", "Notes"):
            ui.add_field_edit(group, table)
    return [group for group, _ in pairs]


class MessageModal(discord.ui.Modal):
    def __init__(self, ui, table, message):
        super().__init__(title="Zapis do wspólnego arkusza")
        self.ui, self.table, self.source_url = ui, table, message.jump_url
        self.content = discord.ui.TextInput(
            label="Treść widoczna dla członków PsyBot",
            style=discord.TextStyle.paragraph, default=message.content,
            max_length=4000, required=True)
        if table != "Resources":
            self.add_item(self.content)
        if table in ("Tasks", "Resources"):
            self.name = discord.ui.TextInput(label="Nazwa", max_length=200,
                                             default=message.content.strip().splitlines()[0][:200])
            self.add_item(self.name)
        if table in ("Tasks", "Notes", "Decisions"):
            self.project = discord.ui.TextInput(label="ID projektu (opcjonalne)",
                                                max_length=36, required=False)
            self.add_item(self.project)
        if table == "Resources":
            self.url = discord.ui.TextInput(label="URL zasobu", max_length=1000)
            self.add_item(self.url)

    async def on_submit(self, interaction):
        fields = {"source_url": self.source_url}
        if self.table in ("Tasks", "Notes", "Decisions"):
            fields["project_id"] = self.project.value
        if self.table == "Tasks":
            fields.update(title=self.name.value, description=self.content.value)
        elif self.table == "Resources":
            fields.update(title=self.name.value, url=self.url.value, type="link")
        else:
            fields["text"] = self.content.value
        await self.ui.create(interaction, self.table, fields)

    async def on_error(self, interaction, error):
        # Modal errors do not reach the application command tree handler.
        logging.getLogger(__name__).error("Modal failed: %s", type(error).__name__)
        message = "Operacja nie powiodła się. Sprawdź konfigurację."
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)


def context_menus(ui):
    def menu_for(name, table):
        async def callback(interaction: discord.Interaction, message: discord.Message):
            if (interaction.guild_id != ui.guild_id or message.guild is None
                    or message.guild.id != ui.guild_id):
                await interaction.response.send_message("Niedostępne na tym serwerze.", ephemeral=True)
                return
            if not message.content.strip() or len(message.content) > 4000:
                await interaction.response.send_message(
                    "Wiadomość musi zawierać 1–4000 znaków tekstu.", ephemeral=True)
                return
            await interaction.response.send_modal(MessageModal(ui, table, message))
        return app_commands.ContextMenu(name=name, callback=callback)

    return [menu_for("Utwórz zadanie PsyBot", "Tasks"),
            menu_for("Zapisz notatkę PsyBot", "Notes"),
            menu_for("Zapisz ustalenie PsyBot", "Decisions"),
            menu_for("Archiwizuj w PsyBot", "Archive"),
            menu_for("Dodaj zasób PsyBot", "Resources")]
