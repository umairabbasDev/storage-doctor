"""One clickable drive in the device list."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout

from storage import Disk

from ..qt_helpers import clear_layout, set_style_property
from ..widgets import Badge, DeviceIcon, ElidedLabel


def disk_badges(disk: Disk):
    """(text, tone) badges that summarise a drive's state."""
    badges = []
    if any("operating system" in r for r in disk.protection.reasons):
        badges.append(("System", "danger"))
    elif disk.protection.locked:
        badges.append(("Protected", "danger"))
    elif disk.protection.caution:
        badges.append(("Has OS", "warning"))
    if disk.is_mounted and not disk.protection.locked:
        badges.append(("Mounted", "success"))
    if disk.read_only:
        badges.append(("Read-only", "neutral"))
    return badges


class DeviceCard(QFrame):
    clicked = pyqtSignal(object)  # Disk

    def __init__(self, disk: Disk, parent=None):
        super().__init__(parent)
        self.setObjectName("deviceCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.disk = disk

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 12, 14, 12)
        layout.setSpacing(12)

        self.icon = DeviceIcon(42)
        layout.addWidget(self.icon, 0, Qt.AlignmentFlag.AlignTop)

        text = QVBoxLayout()
        text.setSpacing(3)
        self.title = ElidedLabel()
        self.title.setObjectName("cardTitle")
        self.subtitle = ElidedLabel()
        self.subtitle.setObjectName("cardSubtitle")
        self.badges = QHBoxLayout()
        self.badges.setSpacing(6)
        text.addWidget(self.title)
        text.addWidget(self.subtitle)
        text.addLayout(self.badges)
        layout.addLayout(text, 1)

        self.set_disk(disk)

    def set_disk(self, disk: Disk) -> None:
        self.disk = disk
        self.icon.set_device(disk.kind, disk.protection.locked)
        self.title.setText(disk.display_name)
        self.subtitle.setText(f"{disk.size_text} · {disk.kind_label} · {disk.name}")
        set_style_property(self, "locked", disk.protection.locked)

        clear_layout(self.badges)
        for text, tone in disk_badges(disk):
            self.badges.addWidget(Badge(text, tone))
        self.badges.addStretch(1)

    def set_selected(self, selected: bool) -> None:
        set_style_property(self, "selected", selected)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.disk)
        super().mousePressEvent(event)
