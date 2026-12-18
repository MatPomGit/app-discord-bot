import asyncio
import unittest

from psybot.service import Actor, Service, UserError
from psybot.sheets import SheetsStore
from test_psybot_sheets import FakeSpreadsheet


class TestService(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.sheet = FakeSpreadsheet()
        self.service = Service(SheetsStore(self.sheet))
        self.admin = Actor("1", True)
        self.member = Actor("2")
        self.coordinator = Actor("3")
        self.viewer = Actor("4")
        self.unregistered = Actor("5")
        for actor, role in [(self.member, "member"), (self.coordinator, "coordinator"),
                            (self.viewer, "viewer")]:
            await self.service.create(self.admin, "Members", {"discord_id": actor.id, "role": role})

    async def test_roles_and_revocation(self):
        for actor in (self.unregistered, self.viewer):
            with self.assertRaises(UserError):
                await self.service.create(actor, "Tasks", {"title": "Task"})
        with self.assertRaises(UserError):
            await self.service.list(self.unregistered, "Tasks")
        self.assertEqual(await self.service.list(self.viewer, "Tasks"), ([], 0))
        for actor in (self.member, self.coordinator, self.viewer):
            with self.assertRaises(UserError):
                await self.service.list(actor, "AuditLog")
            with self.assertRaises(UserError):
                await self.service.create(actor, "Members", {"discord_id": "10", "role": "admin"})
        rows, _ = await self.service.list(self.admin, "Members")
        member_id = next(r["id"] for r in rows if r["discord_id"] == self.member.id)
        await self.service.edit(self.admin, "Members", member_id, {"role": "disabled"})
        with self.assertRaises(UserError):
            await self.service.list(self.member, "Tasks")

    async def test_task_flow_and_progress(self):
        project = await self.service.create(self.coordinator, "Projects", {
            "title": "Study", "coordinator_id": "3"})
        task = await self.service.create(self.member, "Tasks", {
            "title": "Task", "project_id": project["id"], "assignee_id": "2", "deadline": "2027-01-30"})
        with self.assertRaises(UserError):
            await self.service.edit(self.member, "Tasks", task["id"], {"assignee_id": "3"})
        with self.assertRaises(UserError):
            await self.service.create(self.member, "Tasks", {"title": "Task", "assignee_id": "3"})
        with self.assertRaises(UserError):
            await self.service.edit(self.viewer, "Tasks", task["id"], {"status": "done"})
        self.assertEqual(await self.service.progress(self.viewer, project["id"]), (0, 1))
        await self.service.edit(self.member, "Tasks", task["id"], {"status": "done"})
        self.assertEqual(await self.service.progress(self.viewer, project["id"]), (1, 1))
        await self.service.edit(self.coordinator, "Tasks", task["id"], {"status": "archived"})
        self.assertEqual(await self.service.progress(self.viewer, project["id"]), (0, 0))
        with self.assertRaises(UserError):
            await self.service.edit(self.member, "Tasks", task["id"], {"status": "open"})

    async def test_all_modules_and_references(self):
        project = await self.service.create(self.coordinator, "Projects", {"title": "P"})
        for table, fields in [
            ("Resources", {"title": "Paper", "type": "link", "url": "https://example.org/paper"}),
            ("Meetings", {"date": "2027-01-01", "agenda": "Discuss"}),
            ("Decisions", {"text": "Decision", "project_id": project["id"]}),
            ("Notes", {"text": "Note"}),
            ("Archive", {"text": "Archived", "source_url": "https://example.org/source"}),
        ]:
            with self.subTest(table=table):
                record = await self.service.create(self.coordinator, table, fields)
                self.assertEqual((await self.service.get(self.viewer, table, record["id"]))["id"],
                                 record["id"])
                rows, count = await self.service.list(self.viewer, table)
                self.assertEqual(count, 1)
                self.assertEqual(rows[0]["id"], record["id"])
        for table, fields in [
            ("Resources", {"title": "Bad", "type": "link", "url": "javascript:alert(1)"}),
            ("Meetings", {"date": "2027-02-30", "agenda": "Invalid"}),
            ("Notes", {"text": "Bad", "project_id": "missing"}),
            ("Tasks", {"title": "Bad", "priority": "invalid"}),
        ]:
            with self.subTest(table=table), self.assertRaises(UserError):
                await self.service.create(self.coordinator, table, fields)

    async def test_admin_cannot_grant_admin(self):
        record = await self.service.create(self.admin, "Members", {"discord_id": "6", "role": "admin"})
        app_admin = Actor("6")
        with self.assertRaises(UserError):
            await self.service.create(app_admin, "Members", {"discord_id": "7", "role": "admin"})
        with self.assertRaises(UserError):
            await self.service.edit(app_admin, "Members", record["id"], {"role": "member"})

    async def test_duplicate_members_serialized(self):
        results = await asyncio.gather(*[
            self.service.create(self.admin, "Members", {"discord_id": "7", "role": "member"})
            for _ in range(2)], return_exceptions=True)
        self.assertEqual(sum(isinstance(result, dict) for result in results), 1)
        self.assertEqual(sum(isinstance(result, UserError) for result in results), 1)

    async def test_pagination_blank_rows_and_filter(self):
        for index in range(7):
            await self.service.create(self.member, "Tasks", {"title": str(index)})
        self.sheet.worksheet("Tasks").values.insert(2, [])
        first, total = await self.service.list(self.viewer, "Tasks", filters={"status": "open"})
        second, _ = await self.service.list(self.viewer, "Tasks", page=2)
        self.assertEqual((len(first), len(second), total), (5, 2, 7))
        await self.service.edit(self.coordinator, "Tasks", second[0]["id"], {"title": "Changed"})
        self.assertEqual((await self.service.get(self.viewer, "Tasks", second[0]["id"]))["title"],
                         "Changed")

    async def test_message_source_requires_coordinator(self):
        with self.assertRaises(UserError):
            await self.service.create(self.member, "Notes", {
                "text": "example", "source_url": "https://discord.com/channels/1/2/3"})
        record = await self.service.create(self.coordinator, "Notes", {
            "text": "example", "source_url": "https://discord.com/channels/1/2/3"})
        self.assertEqual(record["source_url"], "https://discord.com/channels/1/2/3")

    async def test_first_claim_wins(self):
        another = Actor("8")
        await self.service.create(self.admin, "Members", {"discord_id": "8", "role": "member"})
        task = await self.service.create(self.coordinator, "Tasks", {"title": "Open"})
        results = await asyncio.gather(*[
            self.service.claim(actor, task["id"])
            for actor in (self.member, another)], return_exceptions=True)
        self.assertEqual(sum(isinstance(result, dict) for result in results), 1)
        self.assertEqual(sum(isinstance(result, UserError) for result in results), 1)

    async def test_coordinator_claim_cannot_take_assigned_or_archived_task(self):
        assigned = await self.service.create(self.coordinator, "Tasks",
                                             {"title": "Assigned", "assignee_id": self.member.id})
        archived = await self.service.create(self.coordinator, "Tasks", {"title": "Archived"})
        await self.service.edit(self.coordinator, "Tasks", archived["id"], {"status": "archived"})
        for task in (assigned, archived):
            with self.assertRaises(UserError):
                await self.service.claim(self.coordinator, task["id"])
