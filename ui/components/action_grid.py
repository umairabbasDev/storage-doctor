"""The four drive actions, shown as large descriptive tiles."""

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtWidgets import (QGridLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout,
                             QWidget)

from storage import Disk
from storage.filesystems import FILESYSTEMS, default_restore_filesystem

TWO_COLUMN_WIDTH = 460  # below this the grid becomes a single column


class ActionTile(QPushButton):
    def __init__(self, title: str, text: str, danger: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("actionTile")
        self.setProperty("danger", danger)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        policy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(3)
        self.title = QLabel(title)
        self.title.setObjectName("tileTitle")
        self.text = QLabel(text)
        self.text.setObjectName("tileText")
        self.text.setWordWrap(True)
        for label in (self.title, self.text):
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            layout.addWidget(label)

    # QPushButton sizes itself from its own (empty) text; size from the
    # wrapped labels instead so descriptions are never cut off.
    def sizeHint(self) -> QSize:  # noqa: N802
        return self.layout().sizeHint()

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return self.layout().minimumSize()

    def hasHeightForWidth(self) -> bool:  # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self.layout().totalHeightForWidth(width)

    def set_available(self, enabled: bool, reason: str = "") -> None:
        self.setEnabled(enabled)
        self.setToolTip("" if enabled else reason)


class ActionGrid(QWidget):
    unmount_requested = pyqtSignal()
    format_requested = pyqtSignal()
    restore_requested = pyqtSignal()
    bootable_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(10)
        self.columns = 0
        self.unmount = ActionTile("Unmount", "Safely detach so the drive can be unplugged.")
        self.format = ActionTile("Format", "Erase everything and choose a filesystem.", True)
        self.restore = ActionTile("Restore capacity",
                                  "Fix a drive showing the wrong size or that won't work.", True)
        self.bootable = ActionTile("Make bootable", "Write an ISO image to create an installer.", True)
        self.tiles = [self.unmount, self.format, self.restore, self.bootable]
        self._arrange(2)

        self.unmount.clicked.connect(self.unmount_requested)
        self.format.clicked.connect(self.format_requested)
        self.restore.clicked.connect(self.restore_requested)
        self.bootable.clicked.connect(self.bootable_requested)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._arrange(2 if event.size().width() >= TWO_COLUMN_WIDTH else 1)

    def _arrange(self, columns: int) -> None:
        """Two tiles per row on wide panels, one per row on narrow ones."""
        if columns == self.columns:
            return
        self.columns = columns
        for tile in self.tiles:
            self.grid.removeWidget(tile)
        for i, tile in enumerate(self.tiles):
            self.grid.addWidget(tile, i // columns, i % columns)
        for column in range(2):
            self.grid.setColumnStretch(column, 1 if column < columns else 0)

    def update_for(self, disk: Disk, busy: bool) -> None:
        if disk.protection.locked:
            reason = "Protected: " + disk.protection.reasons[0]
            for tile in (self.unmount, self.format, self.restore, self.bootable):
                tile.set_available(False, reason)
            return

        busy_reason = "Wait for the current operation to finish."
        fs = FILESYSTEMS[default_restore_filesystem(disk.size)].title
        self.restore.text.setText(f"Wipe and rebuild as one {fs} partition at full size.")
        self.unmount.set_available(
            disk.is_mounted and not busy, busy_reason if busy else "Nothing on this drive is mounted."
        )
        for tile in (self.format, self.restore, self.bootable):
            tile.set_available(not busy, busy_reason)
