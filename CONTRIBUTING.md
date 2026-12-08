# Contributing to RepoPilot

Thank you for your interest in contributing to RepoPilot!

## Getting Started

1. Fork the repository and clone your fork locally.
2. Ensure Python 3.10+ is installed.
3. Run the test suite:
   ```bash
   python -m unittest discover -s tests -v
   ```

## Good First Contributions

- Adding new language/framework stack detectors in `src/repopilot/detectors.py`
- Adding new license or CI hygiene checks in `src/repopilot/auditor.py`
- Improving Windows/Linux edge-case tests in `tests/`
- Improving documentation and examples

## Pull Request Guidelines

- Keep changes focused and modular.
- Add or update unit tests for any new behavior.
- Never execute untrusted files from scanned repositories; RepoPilot must remain strictly static and offline.
- Ensure all tests pass before opening a pull request.
