import unittest
from unittest.mock import MagicMock

from psybot.sheets import HEADERS, SheetsStore


class TestSheets(unittest.IsolatedAsyncioTestCase):
    async def test_task_raw(self):
        spreadsheet = MagicMock()
        sheet = spreadsheet.worksheet.return_value
        sheet.row_values.return_value = list(HEADERS["Tasks"])
        record = await SheetsStore(spreadsheet).create_task("=example")
        self.assertEqual(record["status"], "open")
        self.assertEqual(sheet.append_row.call_args.kwargs["value_input_option"], "RAW")
        self.assertEqual(sheet.append_row.call_args.args[0][1], "=example")

    async def test_empty_title(self):
        with self.assertRaises(ValueError):
            await SheetsStore(MagicMock()).create_task(" ")

    async def test_wrong_headers(self):
        spreadsheet = MagicMock()
        spreadsheet.worksheet.return_value.row_values.return_value = ["wrong"]
        with self.assertRaises(ValueError):
            await SheetsStore(spreadsheet).list("Tasks")
