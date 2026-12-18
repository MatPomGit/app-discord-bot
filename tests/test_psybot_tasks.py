import unittest
from unittest.mock import AsyncMock, MagicMock

import discord
from psybot.commands import CommandUI, context_menus, workspace_groups
from psybot.service import Actor, UserError
from psybot.tasks import project_group, task_group


def interaction_for(guild_id=123):
    interaction = MagicMock(guild_id=guild_id)
    interaction.user.id = 42
    interaction.permissions.administrator = False
    interaction.response.defer = AsyncMock()
    interaction.response.send_message = AsyncMock()
    interaction.response.send_modal = AsyncMock()
    interaction.followup.send = AsyncMock()
    return interaction


class TestTasks(unittest.IsolatedAsyncioTestCase):
    async def test_add(self):
        service = MagicMock()
        service.create = AsyncMock(return_value={"id": "test-id"})
        interaction = interaction_for()
        group = task_group(CommandUI(service, 123))
        await group.get_command("dodaj").callback(interaction, "Test", "")
        service.create.assert_awaited_once_with(Actor("42"), "Tasks", {
            "title": "Test", "description": "", "project_id": "", "assignee_id": "",
            "deadline": "", "priority": "normal"})
        self.assertTrue(interaction.followup.send.call_args.kwargs["ephemeral"])

    async def test_other_guild_and_dm(self):
        service = MagicMock()
        service.create = AsyncMock()
        group = task_group(CommandUI(service, 123))
        for guild_id in (456, None):
            interaction = interaction_for(guild_id)
            await group.get_command("dodaj").callback(interaction, "Test", "")
            interaction.response.send_message.assert_awaited_once()
        service.create.assert_not_awaited()

    async def test_permission_error(self):
        service = MagicMock()
        service.create = AsyncMock(side_effect=UserError("Brak uprawnień"))
        interaction = interaction_for()
        group = task_group(CommandUI(service, 123))
        await group.get_command("dodaj").callback(interaction, "Test", "")
        self.assertEqual(interaction.followup.send.call_args.args[0], "Brak uprawnień")

    async def test_context_message_and_confirmation(self):
        service = MagicMock()
        service.create = AsyncMock(return_value={"id": "test-id"})
        interaction = interaction_for()
        menu = context_menus(CommandUI(service, 123))[0]
        message = MagicMock(content="Przykład", jump_url="https://discord.com/channels/123/5/6")
        message.guild.id = 123
        await menu.callback(interaction, message)
        modal = interaction.response.send_modal.call_args.args[0]
        self.assertEqual(modal.source_url, message.jump_url)
        service.create.assert_not_awaited()
        # Discord fills input values before dispatching on_submit.
        modal.name._value = "Przykład"
        modal.content._value = "Treść"
        modal.project._value = ""
        submission = interaction_for()
        await modal.on_submit(submission)
        submission.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
        self.assertEqual(service.create.call_args.args[2]["source_url"], message.jump_url)
        self.assertEqual(service.create.call_args.args[2]["description"], "Treść")

    async def test_context_wrong_guild(self):
        menu = context_menus(CommandUI(MagicMock(), 123))[0]
        interaction = interaction_for()
        message = MagicMock(content="Example")
        message.guild.id = 456
        await menu.callback(interaction, message)
        interaction.response.send_modal.assert_not_awaited()
        interaction.response.send_message.assert_awaited_once()

    async def test_registration(self):
        # Build every payload using the installed discord.py command API, without login.
        ui = CommandUI(MagicMock(), 123)
        client = discord.Client(intents=discord.Intents.none())
        tree = discord.app_commands.CommandTree(client)
        guild = discord.Object(id=123)
        commands = [task_group(ui), project_group(ui), *workspace_groups(ui), *context_menus(ui)]
        for command in commands:
            tree.add_command(command, guild=guild)
            self.assertTrue(command.to_dict(tree)["name"])
        self.assertEqual(len(tree.get_commands(guild=guild)), 14)
        self.assertEqual(tree.get_commands(), [])
        await client.close()
