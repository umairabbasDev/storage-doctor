"""
Messages between the helper and the GUI.

The helper writes one JSON object per line on stdout. The GUI may write
"cancel" on the helper's stdin to stop a cancellable operation.
"""

import json
import os
import sys

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_REFUSED = 2      # the disk is protected or changed since it was shown
EXIT_CANCELLED = 3
EXIT_NEEDS_ROOT = 4   # retry through pkexec

# pkexec's own exit codes
PKEXEC_DISMISSED = 126
PKEXEC_NOT_AUTHORIZED = 127


class HelperError(Exception):
    def __init__(self, message: str, code: int = EXIT_FAILED):
        super().__init__(message)
        self.code = code


_stdout_alive = True


def _emit(payload: dict) -> None:
    # If the GUI went away, keep working: stopping halfway through a format
    # would leave the drive unusable.
    global _stdout_alive
    if not _stdout_alive:
        return
    try:
        sys.stdout.write(json.dumps(payload) + "\n")
        sys.stdout.flush()
    except (BrokenPipeError, OSError):
        _stdout_alive = False
        try:
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stdout.fileno())
        except OSError:
            pass


def stage(text: str, progress: int = None) -> None:
    _emit({"type": "stage", "text": text, "progress": progress})


def progress(value: int, text: str = "") -> None:
    _emit({"type": "progress", "value": int(value), "text": text})


def log(text: str, level: str = "info") -> None:
    _emit({"type": "log", "level": level, "text": text})


def result(ok: bool, text: str) -> None:
    _emit({"type": "result", "ok": ok, "text": text})
