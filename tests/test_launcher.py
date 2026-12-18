"""Tests for the uv launcher without network access."""
import contextlib
import io
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run


class LauncherTests(unittest.TestCase):
    def test_missing_uv_reports_error(self):
        with patch("run.shutil.which", return_value=None), contextlib.redirect_stderr(io.StringIO()) as error:
            self.assertEqual(run.main(), 1)
        self.assertIn("Install uv", error.getvalue())

    def test_launch_forwards_arguments_and_exit_code(self):
        with patch("run.shutil.which", return_value="/usr/bin/uv"), patch(
                "run.subprocess.call", return_value=7) as call, patch.object(
                    sys, "argv", ["run.py", "--help"]):
            self.assertEqual(run.main(), 7)
        call.assert_called_once_with(
            ["/usr/bin/uv", "run", "--no-dev", "python", "-m", "psybot", "--help"],
            cwd=run.ROOT,
        )


if __name__ == "__main__":
    unittest.main()
