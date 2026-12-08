"""Tests for repository stack and onboarding detectors."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from repopilot.detectors import analyze_onboarding
from repopilot.scanner import scan_repository


class TestDetectors(unittest.TestCase):
    def test_detects_python_and_verilog_stacks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("print('hi')\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_demo.py").write_text("def test_ok(): pass\n", encoding="utf-8")
            (root / "rtl").mkdir()
            (root / "rtl" / "alu.v").write_text("module alu; endmodule\n", encoding="utf-8")

            snap = scan_repository(root)
            report = analyze_onboarding(snap)

            self.assertIn("Python", report.stacks)
            self.assertIn("Verilog / SystemVerilog", report.stacks)
            self.assertIn("pip install -e .", report.install_commands)
            self.assertIn("src/main.py", report.entrypoints)

    def test_respects_gitignore_and_default_ignores(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".gitignore").write_text("*.log\nsecret_dir\n", encoding="utf-8")
            (root / "app.log").write_text("ignored\n", encoding="utf-8")
            (root / "secret_dir").mkdir()
            (root / "secret_dir" / "keys.txt").write_text("ignored\n", encoding="utf-8")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "pkg.js").write_text("ignored\n", encoding="utf-8")
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")

            snap = scan_repository(root)
            self.assertIn("README.md", snap.files)
            self.assertNotIn("app.log", snap.files)
            self.assertNotIn("secret_dir/keys.txt", snap.files)
            self.assertNotIn("node_modules/pkg.js", snap.files)


if __name__ == "__main__":
    unittest.main()
