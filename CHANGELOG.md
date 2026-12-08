# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2026-12-08

### Added
- Initial MVP release of `repopilot` CLI (`onboard` and `audit` subcommands).
- Safe, offline repository scanner (`scanner.py`) with `.gitignore` and symlink protection.
- Stack, command, entrypoint, and directory role detectors (`detectors.py`) supporting Python, Node.js, Rust, Go, Verilog/SystemVerilog, Docker, and Make.
- OSS readiness scorer, OSI license detector, and CI/secret hygiene scanner (`auditor.py`).
- Text, Markdown, and JSON output formatters (`formatter.py`).
- Cross-platform `unittest` suite (`tests/`) and GitHub Actions CI workflow (Windows & Ubuntu).
