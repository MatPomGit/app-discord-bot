import copy
import unittest

from psybot.service import Actor, Service, UserError
from psybot.sheets import HEADERS, SheetsStore


class FakeSheet:
    def __init__(self, title, sheet_id, values=None):
        self.title = title
        self.id = sheet_id
        self.values = values or []

    def row_values(self, index):
        return self.values[index - 1] if index <= len(self.values) else []

    def get_all_values(self):
        return copy.deepcopy(self.values)

    def append_row(self, values, *, value_input_option):
        assert value_input_option == "RAW"
        self.values.append(values)

    def update(self, *, range_name, values, value_input_option):
        assert range_name == "A1" and value_input_option == "RAW"
        self.values = copy.deepcopy(values)


class FakeSpreadsheet:
    def __init__(self):
        self.sheets = {name: FakeSheet(name, index, [list(headers)])
                       for index, (name, headers) in enumerate(HEADERS.items())}
        self.batches = []
        self.fail = False

    def worksheet(self, name):
        return self.sheets[name]

    def worksheets(self):
        return list(self.sheets.values())

    def add_worksheet(self, *, title, rows, cols):
        sheet = FakeSheet(title, max(s.id for s in self.sheets.values()) + 1)
        self.sheets[title] = sheet
        return sheet

    def batch_update(self, payload):
        if self.fail:
            raise OSError("synthetic API error")
        self.batches.append(copy.deepcopy(payload))
        for request in payload["requests"]:
            operation, args = next(iter(request.items()))
            assert args["fields"] == "userEnteredValue"
            assert len(args["rows"]) == 1
            row = [cell["userEnteredValue"]["stringValue"] for cell in args["rows"][0]["values"]]
            if operation == "appendCells":
                sheet = next(s for s in self.sheets.values() if s.id == args["sheetId"])
                sheet.values.append(row)
            elif operation == "updateCells":
                start = args["start"]
                sheet = next(s for s in self.sheets.values() if s.id == start["sheetId"])
                assert start["columnIndex"] == 0
                sheet.values[start["rowIndex"]] = row
            else:
                raise AssertionError(operation)


class TestSheets(unittest.IsolatedAsyncioTestCase):
    async def test_task_raw_and_atomic_audit(self):
        spreadsheet = FakeSpreadsheet()
        service = Service(SheetsStore(spreadsheet))
        record = await service.create(Actor("1", True), "Tasks", {"title": "=example"})
        self.assertEqual(record["status"], "open")
        self.assertEqual(spreadsheet.worksheet("Tasks").values[1][1], "=example")
        requests = spreadsheet.batches[0]["requests"]
        self.assertEqual(len(requests), 2)
        self.assertEqual(spreadsheet.worksheet("AuditLog").values[1][2:],
                         ["1", "Tasks:create", record["id"]])

    async def test_empty_title(self):
        service = Service(SheetsStore(FakeSpreadsheet()))
        with self.assertRaises(UserError):
            await service.create(Actor("1", True), "Tasks", {"title": " "})

    async def test_wrong_headers(self):
        spreadsheet = FakeSpreadsheet()
        spreadsheet.worksheet("Tasks").values = [["wrong"]]
        with self.assertRaises(ValueError):
            await SheetsStore(spreadsheet).initialize(123)

    async def test_init_idempotent_and_missing_sheet(self):
        spreadsheet = FakeSpreadsheet()
        del spreadsheet.sheets["Notes"]
        store = SheetsStore(spreadsheet)
        await store.initialize(123)
        spreadsheet.worksheet("Tasks").values.append(["preserve"])
        await store.initialize(123)
        self.assertEqual(spreadsheet.worksheet("Tasks").values[1], ["preserve"])
        self.assertEqual(spreadsheet.worksheet("Notes").values, [list(HEADERS["Notes"])])

    async def test_bad_audit_headers_prevent_write(self):
        spreadsheet = FakeSpreadsheet()
        spreadsheet.worksheet("AuditLog").values = [["wrong"]]
        service = Service(SheetsStore(spreadsheet))
        with self.assertRaises(ValueError):
            await service.create(Actor("1", True), "Tasks", {"title": "Example"})
        self.assertEqual(spreadsheet.batches, [])

    async def test_batch_failure_does_not_report_success(self):
        spreadsheet = FakeSpreadsheet()
        spreadsheet.fail = True
        service = Service(SheetsStore(spreadsheet))
        with self.assertRaises(OSError):
            await service.create(Actor("1", True), "Tasks", {"title": "Example"})
        self.assertEqual(len(spreadsheet.worksheet("Tasks").values), 1)
        self.assertEqual(len(spreadsheet.worksheet("AuditLog").values), 1)

    async def test_guild_binding(self):
        spreadsheet = FakeSpreadsheet()
        store = SheetsStore(spreadsheet)
        await store.initialize(123)
        del spreadsheet.sheets["Notes"]
        with self.assertRaises(ValueError):
            await store.initialize(456)
        self.assertNotIn("Notes", spreadsheet.sheets)
        self.assertEqual(spreadsheet.worksheet("Config").values[1:], [["guild_id", "123"]])

    async def test_existing_unbound_data_not_adopted(self):
        spreadsheet = FakeSpreadsheet()
        spreadsheet.worksheet("Tasks").values.append(["existing"])
        del spreadsheet.sheets["Notes"]
        with self.assertRaises(ValueError):
            await SheetsStore(spreadsheet).initialize(123)
        self.assertEqual(len(spreadsheet.worksheet("Config").values), 1)
        self.assertNotIn("Notes", spreadsheet.sheets)
