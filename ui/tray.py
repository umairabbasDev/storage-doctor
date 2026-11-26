"""
System-tray icon: keeps watching for drives while the window is hidden.

Shows a desktop notification when a removable drive is connected or an
operation finishes in the background; clicking it opens the window on that
drive. The menu lists removable drives and has "Start at login" and "Quit".
"""

from typing import List, Optional

from PyQt6.QtCore import QObject, QSettings, QTimer, pyqtSignal
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon

from core import autostart
from core.logging_setup import get_logger
from storage import Disk

log = get_logger()
NOTIFY_MS = 6000
HINT_KEY = "tray/hide_hint_shown"
_ICONS = {"info": QSystemTrayIcon.MessageIcon.Information,
          "warning": QSystemTrayIcon.MessageIcon.Warning,
          "error": QSystemTrayIcon.MessageIcon.Critical}


def tray_available() -> bool:
    return QSystemTrayIcon.isSystemTrayAvailable()


class TrayIcon(QObject):
    open_requested = pyqtSignal(object)  # Disk identity, or None for "just open"
    quit_requested = pyqtSignal()

    def __init__(self, icon: QIcon, parent=None):
        super().__init__(parent)
        self.icon = icon
        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("USB Doctor")
        self._clicked_target: Optional[str] = None

        self.menu = QMenu()
        self.tray.setContextMenu(self.menu)
        self.autostart_action = QAction("Start at login", self, checkable=True)
        self.autostart_action.toggled.connect(self._set_autostart)
        self.set_disks([])

        self.tray.activated.connect(self._on_activated)
        self.tray.messageClicked.connect(lambda: self.open_requested.emit(self._clicked_target))
        self.tray.show()

    # ------------------------------------------------------------------ public
    def set_disks(self, disks: List[Disk]) -> None:
        removable = [d for d in disks if d.external]
        count = len(removable)
        self.tray.setToolTip(
            f"USB Doctor · {count} removable drive{'s' if count != 1 else ''}"
            if count else "USB Doctor · waiting for drives")

        self.menu.clear()
        self.menu.addAction("Open USB Doctor", lambda: self.open_requested.emit(None))
        self.menu.addSeparator()
        if not removable:
            self.menu.addAction("No removable drives").setEnabled(False)
        for disk in removable:
            text = f"{disk.display_name} · {disk.size_text}"
            self.menu.addAction(text, lambda i=disk.identity: self.open_requested.emit(i))
        self.menu.addSeparator()
        self.autostart_action.blockSignals(True)
        self.autostart_action.setChecked(autostart.is_enabled())
        self.autostart_action.blockSignals(False)
        self.menu.addAction(self.autostart_action)
        self.menu.addAction("Quit", self.quit_requested.emit)

    def notify(self, title: str, text: str, kind: str = "info",
               target: Optional[str] = None) -> None:
        """Desktop notification; clicking it opens the window on `target`."""
        self._clicked_target = target
        if kind == "info":
            self.tray.showMessage(title, text, self.icon, NOTIFY_MS)
        else:
            self.tray.showMessage(title, text, _ICONS.get(kind, _ICONS["info"]), NOTIFY_MS)

    def show_hide_hint_once(self) -> None:
        settings = QSettings()
        if settings.value(HINT_KEY, False, type=bool):
            return
        settings.setValue(HINT_KEY, True)
        self.notify("USB Doctor is still running",
                    "It keeps watching for drives in the tray. Use Quit in the tray "
                    "menu to exit.")

    # ----------------------------------------------------------------- private
    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in (QSystemTrayIcon.ActivationReason.Trigger,
                      QSystemTrayIcon.ActivationReason.DoubleClick):
            self.open_requested.emit(None)

    def _set_autostart(self, enabled: bool) -> None:
        try:
            autostart.set_enabled(enabled)
            log.info("Start at login %s", "enabled" if enabled else "disabled")
        except OSError as exc:
            log.error("Could not change start-at-login: %s", exc)
            self.autostart_action.blockSignals(True)
            self.autostart_action.setChecked(not enabled)
            self.autostart_action.blockSignals(False)


def wait_for_tray(on_ready, on_timeout, attempts: int = 15, interval_ms: int = 2000) -> None:
    """At login the panel may start after us: poll until a tray exists."""
    if tray_available():
        on_ready()
    elif attempts <= 0:
        on_timeout()
    else:
        QTimer.singleShot(interval_ms, lambda: wait_for_tray(
            on_ready, on_timeout, attempts - 1, interval_ms))


def attach_tray(window, icon: QIcon) -> TrayIcon:
    """Connect a tray icon to the main window and make X hide to the tray."""
    tray = TrayIcon(icon, window)
    window.hide_to_tray = True
    window.scanner.devices_changed.connect(tray.set_disks)
    tray.open_requested.connect(window.show_drive)
    tray.quit_requested.connect(window.quit_app)
    window.hidden_to_tray.connect(tray.show_hide_hint_once)

    def on_connected(disk: Disk) -> None:
        if not window.isActiveWindow():  # the in-window toast covers the other case
            tray.notify(f"{disk.display_name} connected",
                        f"{disk.size_text} {disk.kind_label}. Click to open it in USB Doctor.",
                        target=disk.identity)

    def on_operation_done(ok: bool, message: str) -> None:
        if not window.isActiveWindow():
            tray.notify("Done" if ok else "Operation failed", message,
                        "info" if ok else "error")

    window.drive_connected.connect(on_connected)
    window.actions.operation_done.connect(on_operation_done)
    return tray
