"""
Detect when drives are plugged in, removed, or (un)mounted.

* udev events come from `udevadm monitor`, run as a QProcess. Unlike the old
  blocking thread, it is killed instantly when the window closes.
* Mount changes do not create udev events, so /proc/self/mounts is watched
  too (the kernel flags it with POLLPRI whenever the mount table changes).
* If udevadm is unavailable, a slow polling timer is used instead.
"""

from PyQt6.QtCore import QObject, QProcess, QSocketNotifier, QTimer, pyqtSignal

from .logging_setup import get_logger

log = get_logger()

DEBOUNCE_MS = 400
FALLBACK_POLL_MS = 4000


class DeviceWatcher(QObject):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._debounce = QTimer(self, singleShot=True, interval=DEBOUNCE_MS)
        self._debounce.timeout.connect(self.changed)
        self._poll = QTimer(self, interval=FALLBACK_POLL_MS)
        self._poll.timeout.connect(self.changed)
        self._udev = None
        self._mounts_file = None
        self._mounts_notifier = None

    def start(self) -> None:
        self._start_udev()
        self._start_mount_watch()

    def stop(self) -> None:
        self._debounce.stop()
        self._poll.stop()
        if self._udev is not None:
            udev, self._udev = self._udev, None
            udev.kill()
            udev.waitForFinished(300)
        if self._mounts_notifier is not None:
            self._mounts_notifier.setEnabled(False)
            self._mounts_notifier = None
        if self._mounts_file is not None:
            self._mounts_file.close()
            self._mounts_file = None

    # -------------------------------------------------------------------- udev
    def _start_udev(self) -> None:
        proc = QProcess(self)
        proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        proc.readyReadStandardOutput.connect(self._on_udev_output)
        proc.errorOccurred.connect(self._on_udev_error)
        proc.finished.connect(self._on_udev_finished)
        self._udev = proc
        proc.start("udevadm", ["monitor", "--udev", "--subsystem-match=block"])

    def _on_udev_output(self) -> None:
        if self._udev is None:
            return
        text = bytes(self._udev.readAllStandardOutput()).decode(errors="replace")
        # Event lines look like: "UDEV [123.4] add /devices/.../block/sdb (block)"
        for line in text.splitlines():
            words = line.split()
            if len(words) >= 3 and words[0] == "UDEV" and words[2] in ("add", "remove", "change"):
                self._debounce.start()
                return

    def _on_udev_error(self, error: QProcess.ProcessError) -> None:
        if error == QProcess.ProcessError.FailedToStart:
            self._fall_back_to_polling("udevadm could not be started")

    def _on_udev_finished(self, *_args) -> None:
        if self._udev is not None:  # exited on its own, not via stop()
            self._fall_back_to_polling("udevadm monitor stopped")

    def _fall_back_to_polling(self, reason: str) -> None:
        self._udev = None
        if not self._poll.isActive():
            log.warning("%s; checking for drives every %d s instead.", reason, FALLBACK_POLL_MS // 1000)
            self._poll.start()

    # ------------------------------------------------------------------ mounts
    def _start_mount_watch(self) -> None:
        try:
            self._mounts_file = open("/proc/self/mounts", "rb")
            self._mounts_file.read()
        except OSError:
            return
        notifier = QSocketNotifier(
            self._mounts_file.fileno(), QSocketNotifier.Type.Exception, self
        )
        notifier.activated.connect(self._on_mounts_changed)
        self._mounts_notifier = notifier

    def _on_mounts_changed(self, *_args) -> None:
        if self._mounts_file is None:
            return
        # Re-reading clears the pending notification.
        self._mounts_file.seek(0)
        self._mounts_file.read()
        self._debounce.start()
