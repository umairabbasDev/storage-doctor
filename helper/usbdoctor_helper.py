#!/usr/bin/env python3
"""Entry point for the privileged helper (started via pkexec by the GUI)."""

import os
import sys

# Started with `python3 -I`, so the project root is added explicitly. Only
# this project's own code is importable; user site-packages are ignored.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from helper.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
