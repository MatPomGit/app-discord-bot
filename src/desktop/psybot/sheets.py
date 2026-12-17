"""Single-process, serialized Google Sheets access."""
import asyncio
from collections.abc import Mapping
from datetime import datetime, timezone
from uuid import uuid4

import gspread

HEADERS = {
    "Tasks": ("id", "title", "description", "project_id", "assignee_id", "priority",
              "status", "deadline", "created_at", "updated_at", "source_url"),
    "Projects": ("id", "title", "description", "coordinator_id", "status"),
    "Members": ("id", "discord_id", "role"),
    "Resources": ("id", "title", "type", "url", "source_url"),
    "Meetings": ("id", "date", "participants", "agenda"),
    "Decisions": ("id", "project_id", "text", "source_url"),
    "Notes": ("id", "project_id", "text", "source_url"),
    "Archive": ("id", "text", "source_url"),
    "Config": ("key", "value"),
    "AuditLog": ("id", "timestamp", "actor_id", "operation", "record_id"),
}


class SheetsStore:
    def __init__(self, spreadsheet):
        self.spreadsheet = spreadsheet
        self.lock = asyncio.Lock()

    @classmethod
    async def connect(cls, config):
        def open_sheet():
            client = gspread.service_account(filename=config.credentials)
            return client.open_by_key(config.spreadsheet_id)
        return cls(await asyncio.to_thread(open_sheet))

    async def _run(self, function, *args):
        async with self.lock:
            worker = asyncio.create_task(asyncio.to_thread(function, *args))
            try:
                return await asyncio.shield(worker)
            except asyncio.CancelledError:
                await worker
                raise

    def _initialize(self):
        existing = {sheet.title: sheet for sheet in self.spreadsheet.worksheets()}
        for name, headers in HEADERS.items():
            sheet = existing.get(name)
            if sheet is None:
                sheet = self.spreadsheet.add_worksheet(
                    title=name, rows=1000, cols=len(headers))
            first = sheet.row_values(1)
            if not first:
                if sheet.get_all_values():
                    raise ValueError(f"Data without headers: {name}")
                sheet.update(range_name="A1", values=[list(headers)],
                             value_input_option="RAW")
            elif first != list(headers):
                raise ValueError(f"Unexpected headers: {name}")

    async def initialize(self):
        await self._run(self._initialize)

    def _append(self, name, record):
        headers = HEADERS[name]
        if set(record) - set(headers):
            raise ValueError("Unknown record fields")
        sheet = self.spreadsheet.worksheet(name)
        if sheet.row_values(1) != list(headers):
            raise ValueError(f"Unexpected headers: {name}")
        sheet.append_row([str(record.get(key, "")) for key in headers],
                         value_input_option="RAW")

    async def append(self, name: str, record: Mapping):
        await self._run(self._append, name, dict(record))

    def _list(self, name):
        sheet = self.spreadsheet.worksheet(name)
        if sheet.row_values(1) != list(HEADERS[name]):
            raise ValueError(f"Unexpected headers: {name}")
        return sheet.get_all_records(numericise_ignore=["all"])

    async def list(self, name):
        return await self._run(self._list, name)

    async def create_task(self, title, description="", source_url=""):
        title = title.strip()
        if not title or len(title) > 200:
            raise ValueError("Title must contain 1–200 characters")
        now = datetime.now(timezone.utc).isoformat()
        record = {"id": str(uuid4()), "title": title, "description": description,
                  "priority": "normal", "status": "open", "created_at": now,
                  "updated_at": now, "source_url": source_url}
        await self.append("Tasks", record)
        return record
