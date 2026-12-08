"""Tests for RepoPilot CLI interface."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from repopilot.cli import main


class TestCLI(unittest.TestCase):
    def test_onboard_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Hello World Repository\n", encoding="utf-8")
            (root / "main.py").write_text("print('ok')\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                code = main(["onboard", str(root), "--format", "json"])

            self.assertEqual(code, 0)
            payload = json.loads(buf.getvalue())
            self.assertIn("Python", payload["stacks"])
            self.assertIn("main.py", payload["entrypoints"])

    def test_audit_fail_under_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = main(["audit", tmp, "--fail-under", "50"])
            self.assertEqual(code, 1)

    def test_missing_path_returns_error_code_2(self) -> None:
        code = main(["onboard", "/nonexistent/path/repopilot_test_12345"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
