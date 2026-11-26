"""
Turns button clicks into confirmed, running operations.

Each action asks for confirmation, then starts the privileged helper through
an OperationRunner. Nothing here blocks the event loop.
"""

import os
from typing import Optional

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QDialog, QFileDialog, QWidget

from core import OperationRunner
from core.operations import (OperationSpec, format_spec, restore_spec, unmount_spec,
                             write_image_spec)
from helper.protocol import EXIT_CANCELLED
from storage import Disk
from storage.filesystems import FILESYSTEMS, default_restore_filesystem
from storage.paths import file_is_on_disk
from storage.units import human_size

from .dialogs import ConfirmDialog, FormatDialog, OperationDialog
from .widgets import ToastManager


class ActionController(QObject):
    busy_changed = pyqtSignal(bool)
    operation_done = pyqtSignal(bool, str)

    def __init__(self, window: QWidget, toasts: ToastManager):
        super().__init__(window)
        self.window = window
        self.toasts = toasts
        self.runner: Optional[OperationRunner] = None
        self.dialog: Optional[OperationDialog] = None
        self.close_when_done = False

    # ------------------------------------------------------------------ state
    @property
    def busy(self) -> bool:
        return self.runner is not None and self.runner.is_running()

    @property
    def cancellable(self) -> bool:
        return self.busy and self.runner.spec.cancellable

    def cancel(self) -> None:
        if self.runner is not None:
            self.runner.cancel()

    # ---------------------------------------------------------------- actions
    def unmount(self, disk: Disk) -> None:
        if self._allowed(disk):
            self._run(unmount_spec(disk), show_dialog=False)

    def format(self, disk: Disk) -> None:
        if not self._allowed(disk):
            return
        dialog = FormatDialog(self.window, disk)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            fs_key, label = dialog.values()
            self._run(format_spec(disk, fs_key, label))

    def restore(self, disk: Disk) -> None:
        if not self._allowed(disk):
            return
        fs = FILESYSTEMS[default_restore_filesystem(disk.size)].title
        dialog = ConfirmDialog(
            self.window, f"Restore {disk.display_name}?",
            "All partitions and data will be erased. The drive is rebuilt as a "
            f"single {fs} partition using its full {disk.size_text}.",
            "Erase and restore", disk,
            require_typing=disk.name if disk.protection.caution else None,
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self._run(restore_spec(disk))

    def make_bootable(self, disk: Disk) -> None:
        if not self._allowed(disk):
            return
        path, _ = QFileDialog.getOpenFileName(
            self.window, "Choose a disk image", os.path.expanduser("~"),
            "Disk images (*.iso *.img);;All files (*)")
        if not path:
            return
        size = os.path.getsize(path)
        if size > disk.size:
            self.toasts.show(f"The image ({human_size(size)}) is larger than the drive "
                             f"({disk.size_text}).", "error")
            return
        if file_is_on_disk(path, disk):
            self.toasts.show("That image is stored on the drive you want to overwrite. "
                             "Copy it somewhere else first.", "error")
            return
        dialog = ConfirmDialog(
            self.window, f"Write image to {disk.display_name}?",
            f"{os.path.basename(path)} ({human_size(size)}) will be written to the drive. "
            "Everything currently on it will be erased.",
            "Erase and write", disk,
            require_typing=disk.name if disk.protection.caution else None,
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self._run(write_image_spec(disk, path))

    # ---------------------------------------------------------------- private
    def _allowed(self, disk: Optional[Disk]) -> bool:
        if disk is None:
            return False
        if self.busy:
            self.toasts.show("Please wait for the current operation to finish.", "warning")
            return False
        if disk.protection.locked:
            self.toasts.show(f"{disk.display_name} is protected and cannot be changed.", "error")
            return False
        return True

    def _run(self, spec: OperationSpec, show_dialog: bool = True) -> None:
        if self.dialog is not None:
            self.dialog.deleteLater()
            self.dialog = None
        if self.runner is not None:
            self.runner.deleteLater()

        self.runner = OperationRunner(spec, self)
        self.runner.finished.connect(self._on_finished)
        if show_dialog:
            self.dialog = OperationDialog(self.window, self.runner)
            self.dialog.show()
        self.busy_changed.emit(True)
        self.runner.start()

    def _on_finished(self, ok: bool, message: str, code: int) -> None:
        self.busy_changed.emit(False)
        if self.dialog is None:  # quick actions report through a toast only
            kind = "success" if ok else ("warning" if code == EXIT_CANCELLED else "error")
            self.toasts.show(message, kind)
        self.operation_done.emit(ok, message)
        if self.close_when_done:
            if self.dialog is not None:
                self.dialog.accept()
            self.window.close()
