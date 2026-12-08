"""Allow running RepoPilot via `python -m repopilot`."""

import sys

from repopilot.cli import main

if __name__ == "__main__":
    sys.exit(main())
