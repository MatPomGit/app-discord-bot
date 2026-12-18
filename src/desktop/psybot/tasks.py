"""Discord task and project commands."""
import discord
from discord import app_commands

from .commands import CommandUI


def task_group(ui: CommandUI):
    group = app_commands.Group(name="zadanie", description="Zarządzanie zadaniami")

    @group.command(name="dodaj", description="Utwórz zadanie")
    async def add(interaction: discord.Interaction, nazwa: str, opis: str = "",
                  projekt: str = "", wykonawca: discord.Member | None = None,
                  termin: str = "", priorytet: str = "normal"):
        await ui.create(interaction, "Tasks", {"title": nazwa, "description": opis,
                        "project_id": projekt, "assignee_id": str(wykonawca.id) if wykonawca else "",
                        "deadline": termin, "priority": priorytet})

    @group.command(name="lista", description="Wyświetl zadania z opcjonalnymi filtrami")
    async def list_tasks(interaction: discord.Interaction, strona: int = 1,
                         projekt: str = "", status: str = "",
                         moje: bool = False):
        filters = {k: v for k, v in {"project_id": projekt, "status": status,
                   "assignee_id": str(interaction.user.id) if moje else ""}.items() if v}
        await ui.list(interaction, "Tasks", strona, filters)

    @group.command(name="edytuj", description="Edytuj tytuł, opis, projekt, termin lub priorytet")
    async def edit(interaction: discord.Interaction, identyfikator: str,
                   nazwa: str | None = None, opis: str | None = None,
                   projekt: str | None = None, termin: str | None = None,
                   priorytet: str | None = None):
        fields = {k: v for k, v in {"title": nazwa, "description": opis,
                  "project_id": projekt, "deadline": termin, "priority": priorytet}.items()
                  if v is not None}
        await ui.edit(interaction, "Tasks", identyfikator, fields)

    @group.command(name="przypisz", description="Przypisz lub odłącz wykonawcę zadania")
    async def assign(interaction: discord.Interaction, identyfikator: str,
                     wykonawca: discord.Member | None = None):
        await ui.edit(interaction, "Tasks", identyfikator,
                      {"assignee_id": str(wykonawca.id) if wykonawca else ""})

    @group.command(name="podejmij", description="Przypisz wolne zadanie sobie")
    async def claim(interaction: discord.Interaction, identyfikator: str):
        await ui.claim(interaction, identyfikator)

    @group.command(name="status", description="Zmień status: open, in_progress, done, cancelled, archived")
    async def status(interaction: discord.Interaction, identyfikator: str,
                     stan: str):
        await ui.edit(interaction, "Tasks", identyfikator, {"status": stan})

    ui.add_details(group, "Tasks")
    return group


def project_group(ui: CommandUI):
    group = app_commands.Group(name="projekt", description="Zarządzanie projektami")

    @group.command(name="dodaj", description="Utwórz projekt")
    async def add(interaction: discord.Interaction, nazwa: str, opis: str = "",
                  koordynator: discord.Member | None = None):
        await ui.create(interaction, "Projects", {"title": nazwa, "description": opis,
                         "coordinator_id": str(koordynator.id) if koordynator else ""})

    @group.command(name="edytuj", description="Edytuj nazwę, opis lub stan projektu")
    async def edit(interaction: discord.Interaction, identyfikator: str,
                   nazwa: str | None = None, opis: str | None = None,
                   stan: str | None = None):
        fields = {k: v for k, v in {"title": nazwa, "description": opis,
                  "status": stan}.items() if v is not None}
        await ui.edit(interaction, "Projects", identyfikator, fields)

    @group.command(name="koordynator", description="Zmień lub odłącz koordynatora")
    async def coordinator(interaction: discord.Interaction, identyfikator: str,
                          osoba: discord.Member | None = None):
        await ui.edit(interaction, "Projects", identyfikator,
                      {"coordinator_id": str(osoba.id) if osoba else ""})

    @group.command(name="postep", description="Pokaż postęp projektu na podstawie zadań")
    async def progress(interaction: discord.Interaction, identyfikator: str):
        async def action(actor):
            done, total = await ui.service.progress(actor, identyfikator)
            return f"Ukończono {done}/{total} ({done / total:.0%})." if total else "Brak zadań."
        await ui.execute(interaction, action)

    ui.add_list(group, "Projects")
    ui.add_details(group, "Projects")
    return group
