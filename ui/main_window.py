"""Main window: wires the scanner, watcher, list, details and actions together."""

from typing import Dict, List, Optional

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget

from core import DeviceScanner, DeviceWatcher, LogBridge
from core.logging_setup import LOG_FILE, get_logger
from storage import Disk

from .action_controller import ActionController
from .components import DetailsPanel, DeviceList, HeaderBar, LogPanel
from .dialogs.close_dialog import CloseDialog
from .qt_helpers import fit_to_screen, set_style_property
from .widgets import AdaptiveSplitter, ToastManager

log = get_logger()


class MainWindow(QMainWindow):
    drive_connected = pyqtSignal(object)  # Disk
    drive_removed = pyqtSignal(object)  # Disk
    hidden_to_tray = pyqtSignal()

    def __init__(self, log_bridge: LogBridge):
        super().__init__()
        self.hide_to_tray = False  # set when a tray icon is available
        self._quitting = False
        self.setWindowTitle("USB Doctor PRO")
        self.setMinimumSize(460, 520)
        fit_to_screen(self, 1180, 760)
        self._known: Dict[str, Disk] = {}
        self._first_scan = True

        self._build_ui()
        self.toasts = ToastManager(self)
        self.scanner = DeviceScanner(self)
        self.watcher = DeviceWatcher(self)
        self.actions = ActionController(self, self.toasts)
        self._connect(log_bridge)
        self._add_shortcuts()

        log.info("USB Doctor started. Log file: %s", LOG_FILE)
        self.watcher.start()
        self.device_list.setFocus()
        QTimer.singleShot(0, self.scanner.scan)

    # ------------------------------------------------------------------ setup
    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.header = HeaderBar()
        layout.addWidget(self.header)

        self.device_list = DeviceList()
        self.details = DetailsPanel()
        # Side by side on wide windows; list above details on narrow ones.
        self.splitter = AdaptiveSplitter(self.device_list, self.details)
        self.splitter.stacked_changed.connect(self._on_stacked_changed)
        set_style_property(self.details, "stacked", self.splitter.stacked)
        layout.addWidget(self.splitter, 1)

        self.log_panel = LogPanel()
        layout.addWidget(self.log_panel)

    def _on_stacked_changed(self, stacked: bool) -> None:
        set_style_property(self.details, "stacked", stacked)
        QTimer.singleShot(0, self.device_list.scroll_to_selected)

    def _connect(self, log_bridge: LogBridge) -> None:
        log_bridge.message.connect(self.log_panel.append)
        self.header.refresh_button.clicked.connect(self.manual_refresh)
        self.header.log_button.toggled.connect(self.log_panel.set_expanded)

        self.scanner.devices_changed.connect(self._on_devices)
        self.scanner.scan_failed.connect(self._on_scan_failed)
        self.watcher.changed.connect(self.scanner.scan)
        self.device_list.selection_changed.connect(self.details.set_disk)

        grid = self.details.actions
        grid.unmount_requested.connect(lambda: self.actions.unmount(self.details.disk))
        grid.format_requested.connect(lambda: self.actions.format(self.details.disk))
        grid.restore_requested.connect(lambda: self.actions.restore(self.details.disk))
        grid.bootable_requested.connect(lambda: self.actions.make_bootable(self.details.disk))
        self.actions.busy_changed.connect(self.details.set_busy)
        self.actions.operation_done.connect(self._after_operation)

    def _add_shortcuts(self) -> None:
        for keys in ("F5", "Ctrl+R"):
            QShortcut(QKeySequence(keys), self, self.manual_refresh)
        QShortcut(QKeySequence("Ctrl+L"), self, self.header.log_button.toggle)
        QShortcut(QKeySequence("Ctrl+Q"), self, self.quit_app)

    # ---------------------------------------------------------------- scanning
    def manual_refresh(self) -> None:
        self.header.begin_manual_scan()
        self.scanner.scan()

    def _after_operation(self, _ok: bool, _message: str) -> None:
        self.scanner.scan()
        # The kernel and desktop may still be settling; look again shortly.
        QTimer.singleShot(1500, self.scanner.scan)

    def _on_devices(self, disks: List[Disk]) -> None:
        current = {d.identity: d for d in disks}
        if not self._first_scan:
            self._announce_changes(current)
        self._known = current
        self._first_scan = False

        self.device_list.set_disks(disks)
        external = sum(1 for d in disks if d.external)
        protected = sum(1 for d in disks if d.protection.locked)
        if external:
            text = f"{external} removable drive{'s' if external != 1 else ''}"
        else:
            text = "Watching for drives"
        if protected:
            text += f" · {protected} protected"
        self.header.set_status(text)

    def _announce_changes(self, current: Dict[str, Disk]) -> None:
        for identity, disk in current.items():
            if identity not in self._known:
                log.info("Connected: %s (%s, %s)", disk.display_name, disk.path, disk.size_text)
                if disk.external:
                    self.drive_connected.emit(disk)
                    if self.isVisible():
                        self.toasts.show(f"{disk.display_name} connected", "info", 3000)
        for identity, disk in self._known.items():
            if identity not in current:
                log.info("Removed: %s (%s)", disk.display_name, disk.path)
                if disk.external:
                    self.drive_removed.emit(disk)
                    if self.isVisible():
                        self.toasts.show(f"{disk.display_name} removed", "info", 3000)

    def _on_scan_failed(self, message: str) -> None:
        self.header.set_status("Could not read drives", ok=False)

    # ----------------------------------------------------------- show / close
    def show_drive(self, identity: Optional[str] = None) -> None:
        """Bring the window to the front, optionally selecting a drive."""
        if identity:
            self.device_list.select(identity)
        self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized)
        self.show()
        self.raise_()
        self.activateWindow()

    def quit_app(self) -> None:
        """Really exit (the X button only hides the window when there is a tray)."""
        self._quitting = True
        if self.actions.busy:
            self.show_drive()
        self.close()

    def closeEvent(self, event) -> None:
        if self.hide_to_tray and not self._quitting:
            event.ignore()
            self.hide()  # running operations and drive watching continue
            self.hidden_to_tray.emit()
            return
        if self.actions.busy and not self.actions.close_when_done:
            event.ignore()
            choice = CloseDialog(self, self.actions.runner.spec.title,
                                 self.actions.cancellable).ask()
            if choice == CloseDialog.CLOSE_WHEN_DONE:
                self.actions.close_when_done = True
                self.toasts.show("The window will close when the operation finishes.", "info")
            elif choice == CloseDialog.STOP_AND_CLOSE:
                self.actions.close_when_done = True
                self.actions.cancel()
            else:
                self._quitting = False
            return
        if self.actions.busy:  # already asked; still waiting for the helper
            event.ignore()
            return

        self.watcher.stop()
        self.scanner.stop()
        event.accept()
        QApplication.instance().quit()  # needed when the tray keeps the app alive
