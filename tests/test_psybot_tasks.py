import unittest
from unittest.mock import AsyncMock, MagicMock

from psybot.tasks import task_group


class TestTasks(unittest.IsolatedAsyncioTestCase):
    async def test_add(self):
        store = MagicMock()
        store.create_task = AsyncMock(return_value={"id": "test-id"})
        interaction = MagicMock(guild_id=123)
        interaction.response.defer = AsyncMock()
        interaction.followup.send = AsyncMock()
        group = task_group(store, 123)
        await group.get_command("dodaj").callback(interaction, "Test", "")
        store.create_task.assert_awaited_once_with("Test", "")
        interaction.followup.send.assert_awaited_once()

    async def test_other_guild(self):
        store = MagicMock()
        interaction = MagicMock(guild_id=456)
        interaction.response.send_message = AsyncMock()
        group = task_group(store, 123)
        await group.get_command("dodaj").callback(interaction, "Test", "")
        store.create_task.assert_not_called()
