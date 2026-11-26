"""Asynchronous device scanning with lsblk (never blocks the GUI)."""

from PyQt6.QtCore import QObject, QProcess, pyqtSignal

from storage import lsblk_command, parse_lsblk

from .logging_setup import get_logger

log = get_logger()


class DeviceScanner(QObject):
    devices_changed = pyqtSignal(list)   # list[storage.Disk]
    scan_failed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._process = None
        self._pending = False
        self._legacy = False
        self._last_error = ""

    def scan(self) -> None:
        """Start a scan. Requests made during a scan are merged into one rescan."""
        if self._process is not None:
            self._pending = True
            return
        cmd = lsblk_command(self._legacy)
        proc = QProcess(self)
        proc.finished.connect(lambda code, _status, p=proc: self._on_finished(p, code))
        proc.errorOccurred.connect(lambda error, p=proc: self._on_error(p, error))
        self._process = proc
        proc.start(cmd[0], cmd[1:])

    def stop(self) -> None:
        self._pending = False
        proc, self._process = self._process, None
        if proc is not None:
            # Detached first, so the kill is not reported as a failed scan.
            proc.kill()
            proc.waitForFinished(300)

    # ------------------------------------------------------------------ private
    def _on_error(self, proc: QProcess, error: QProcess.ProcessError) -> None:
        if error == QProcess.ProcessError.FailedToStart:
            self._process = None
            proc.deleteLater()
            self._report_error("lsblk could not be started. Is util-linux installed?")

    def _on_finished(self, proc: QProcess, code: int) -> None:
        if proc is not self._process:
            return
        out = bytes(proc.readAllStandardOutput()).decode(errors="replace")
        err = bytes(proc.readAllStandardError()).decode(errors="replace").strip()
        self._process = None
        proc.deleteLater()

        if code != 0 and not self._legacy and "unknown column" in err.lower():
            self._legacy = True  # util-linux older than 2.37
            self.scan()
            return

        if code != 0:
            self._report_error(err or f"lsblk exited with code {code}")
        else:
            try:
                disks = parse_lsblk(out)
            except ValueError as exc:
                self._report_error(str(exc))
            else:
                self._last_error = ""
                self.devices_changed.emit(disks)

        if self._pending:
            self._pending = False
            self.scan()

    def _report_error(self, message: str) -> None:
        if message != self._last_error:  # avoid repeating the same error
            log.error("Device scan failed: %s", message)
        self._last_error = message
        self.scan_failed.emit(message)
