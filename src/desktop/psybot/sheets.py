"""Serialized Google Sheets storage. Data and audit writes use one atomic batch."""
import asyncio
from datetime import UTC, datetime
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


def timestamp():
    return datetime.now(UTC).isoformat()


def cells(record, headers):
    # Explicit stringValue is the Sheets batch API equivalent of RAW input.
    return {"values": [{"userEnteredValue": {"stringValue": str(record.get(key, ""))}}
                       for key in headers]}


class SheetsStore:
    def __init__(self, spreadsheet):
        self.spreadsheet = spreadsheet
        self.lock = asyncio.Lock()

    @classmethod
    async def connect(cls, config):
        def open_sheet():
            client = gspread.service_account(
                filename=config.credentials, scopes=["https://www.googleapis.com/auth/spreadsheets"])
            return client.open_by_key(config.spreadsheet_id)
        return cls(await asyncio.to_thread(open_sheet))

    async def run(self, function, *args):
        async with self.lock:
            worker = asyncio.create_task(asyncio.to_thread(function, *args))
            try:
                return await asyncio.shield(worker)
            except asyncio.CancelledError:
                await worker
                raise

    def _initialize(self, guild_id):
        existing = {sheet.title: sheet for sheet in self.spreadsheet.worksheets()}
        # Preflight all existing known tabs before modifying the spreadsheet.
        missing_headers = []
        binding = []
        has_data = False
        for name, headers in HEADERS.items():
            sheet = existing.get(name)
            if sheet is None:
                missing_headers.append(name)
                continue
            values = sheet.get_all_values()
            first = sheet.row_values(1)
            if not first:
                if any(any(row) for row in values):
                    raise ValueError(f"Data without headers: {name}")
                missing_headers.append(name)
            elif first != list(headers):
                raise ValueError(f"Unexpected headers: {name}")
            elif name == "Config":
                binding = [row[1] if len(row) > 1 else "" for row in values[1:]
                           if row and row[0] == "guild_id"]
            elif any(any(row) for row in values[1:]):
                has_data = True

        if binding and binding != [str(guild_id)]:
            raise ValueError("Spreadsheet belongs to another guild or has duplicate binding")
        if not binding and has_data:
            raise ValueError("Existing data requires an explicit guild_id binding in Config")

        for name in missing_headers:
            headers = HEADERS[name]
            sheet = existing.get(name)
            if sheet is None:
                sheet = self.spreadsheet.add_worksheet(title=name, rows=1000, cols=len(headers))
            sheet.update(range_name="A1", values=[list(headers)], value_input_option="RAW")
        if not binding:
            self.sheet("Config").append_row(["guild_id", str(guild_id)], value_input_option="RAW")

    async def initialize(self, guild_id):
        await self.run(self._initialize, guild_id)

    def sheet(self, name):
        sheet = self.spreadsheet.worksheet(name)
        if sheet.row_values(1) != list(HEADERS[name]):
            raise ValueError(f"Unexpected headers: {name}")
        return sheet

    def rows(self, name):
        # Preserve physical row indices even with blank rows.
        headers = HEADERS[name]
        values = self.sheet(name).get_all_values()
        return [(index, dict(zip(headers, row + [""] * (len(headers) - len(row)))))
                for index, row in enumerate(values[1:], 1) if any(row)]

    def write(self, name, record, actor_id, operation, index=None):
        """Call only inside run(); validate both headers before writing."""
        if set(record) - set(HEADERS[name]):
            raise ValueError("Unknown record fields")
        sheet_id = self.sheet(name).id
        row = cells(record, HEADERS[name])
        if index is None:
            request = {"appendCells": {"sheetId": sheet_id, "rows": [row],
                                       "fields": "userEnteredValue"}}
        else:
            request = {"updateCells": {"start": {"sheetId": sheet_id,
                                                  "rowIndex": index, "columnIndex": 0},
                                       "rows": [row], "fields": "userEnteredValue"}}
        audit = {"id": str(uuid4()), "timestamp": timestamp(), "actor_id": actor_id,
                 "operation": f"{name}:{operation}", "record_id": record["id"]}
        audit_request = {"appendCells": {"sheetId": self.sheet("AuditLog").id,
                                         "rows": [cells(audit, HEADERS["AuditLog"])],
                                         "fields": "userEnteredValue"}}
        self.spreadsheet.batch_update({"requests": [request, audit_request]})
