"""Run the privileged helper asynchronously and relay its progress."""

import json
import os
import sys

from PyQt6.QtCore import QObject, QProcess, pyqtSignal

from helper.protocol import (EXIT_CANCELLED, EXIT_NEEDS_ROOT, EXIT_OK,
                             PKEXEC_DISMISSED, PKEXEC_NOT_AUTHORIZED)

from .logging_setup import get_logger
from .operations import OperationSpec

log = get_logger()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELPER_PATH = os.path.join(PROJECT_ROOT, "helper", "usbdoctor_helper.py")


class OperationRunner(QObject):
    stage = pyqtSignal(str)
    progress = pyqtSignal(int, str)        # percent (or -1 for "busy"), detail
    log_line = pyqtSignal(str, str)        # level, text
    finished = pyqtSignal(bool, str, int)  # success, message, exit code

    def __init__(self, spec: OperationSpec, parent=None):
        super().__init__(parent)
        self.spec = spec
        self._process = None
        self._privileged = False
        self._stdout_buffer = b""
        self._stderr_text = ""
        self._result_text = ""
        self._done = False

    # ------------------------------------------------------------------ public
    def start(self) -> None:
        log.info("%s (%s)", self.spec.title, self.spec.disk.path)
        self._launch(privileged=not self.spec.try_unprivileged)

    def cancel(self) -> None:
        if self.is_running() and self.spec.cancellable:
            self._process.write(b"cancel\n")
            self.stage.emit("Cancelling…")

    def is_running(self) -> bool:
        return self._process is not None and not self._done

    # ----------------------------------------------------------------- private
    def _launch(self, privileged: bool) -> None:
        self._privileged = privileged
        self._stdout_buffer = b""
        self._stderr_text = ""
        self._result_text = ""

        helper = [sys.executable, "-I", HELPER_PATH, *self.spec.helper_args()]
        program, args = ("pkexec", helper) if privileged else (helper[0], helper[1:])

        proc = QProcess(self)
        proc.readyReadStandardOutput.connect(self._read_stdout)
        proc.readyReadStandardError.connect(self._read_stderr)
        proc.finished.connect(self._on_finished)
        proc.errorOccurred.connect(self._on_error)
        self._process = proc
        if privileged:
            self.stage.emit("Waiting for administrator permission…")
        proc.start(program, args)

    def _read_stdout(self) -> None:
        self._stdout_buffer += bytes(self._process.readAllStandardOutput())
        *lines, self._stdout_buffer = self._stdout_buffer.split(b"\n")
        for raw in lines:
            self._handle_line(raw.decode(errors="replace").strip())

    def _read_stderr(self) -> None:
        text = bytes(self._process.readAllStandardError()).decode(errors="replace")
        self._stderr_text += text
        for line in text.splitlines():
            if line.strip():
                self.log_line.emit("WARNING", line.strip())

    def _handle_line(self, line: str) -> None:
        if not line:
            return
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            self.log_line.emit("INFO", line)
            return
        kind = msg.get("type")
        if kind == "stage":
            self.stage.emit(msg.get("text", ""))
            if msg.get("progress") is not None:
                self.progress.emit(int(msg["progress"]), "")
            log.info("  %s", msg.get("text", ""))
        elif kind == "progress":
            self.progress.emit(int(msg.get("value", 0)), msg.get("text", ""))
        elif kind == "log":
            level = "DEBUG" if msg.get("level") == "debug" else "INFO"
            self.log_line.emit(level, msg.get("text", ""))
        elif kind == "result":
            self._result_text = msg.get("text", "")

    def _on_error(self, error: QProcess.ProcessError) -> None:
        if error == QProcess.ProcessError.FailedToStart:
            name = "pkexec" if self._privileged else "Python"
            self._finish(False, f"Could not start {name}. Is it installed?", -1)

    def _on_finished(self, code: int, status: QProcess.ExitStatus) -> None:
        self._read_stdout()
        if self._stdout_buffer:
            self._handle_line(self._stdout_buffer.decode(errors="replace").strip())
            self._stdout_buffer = b""

        if code == EXIT_NEEDS_ROOT and not self._privileged:
            self._process.deleteLater()
            self._launch(privileged=True)
            return

        if status == QProcess.ExitStatus.CrashExit:
            self._finish(False, "The helper stopped unexpectedly.", -1)
        elif self._privileged and code == PKEXEC_DISMISSED and not self._result_text:
            self._finish(False, "Administrator permission was not given.", code)
        elif self._privileged and code == PKEXEC_NOT_AUTHORIZED and not self._result_text:
            if "agent" in self._stderr_text.lower():
                message = "No password prompt is available (polkit agent missing)."
            else:
                message = "Not authorized to change drives."
            self._finish(False, message, code)
        else:
            message = self._result_text or (
                "Done." if code == EXIT_OK else f"The operation failed (code {code})."
            )
            self._finish(code == EXIT_OK, message, code)

    def _finish(self, ok: bool, message: str, code: int) -> None:
        if self._done:
            return
        self._done = True
        if ok:
            log.info("✓ %s", message)
        elif code == EXIT_CANCELLED:
            log.warning("%s", message)
        else:
            log.error("✗ %s", message)
        self.finished.emit(ok, message, code)
