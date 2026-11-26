"""Right column: details and actions for the selected drive."""

from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QScrollArea, QStackedWidget,
                             QVBoxLayout, QWidget)

from storage import Disk

from ..animations import fade_in
from ..qt_helpers import clear_layout
from ..widgets import Badge, DeviceIcon
from .action_grid import ActionGrid
from .device_card import disk_badges
from .partition_list import PartitionList
from .protection_banner import ProtectionBanner

COMPACT_WIDTH = 520


def _heading(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("panelHeading")
    return label


class _EmptyState(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addStretch(1)
        title = QLabel("No drive selected")
        title.setObjectName("emptyTitle")
        text = QLabel("Pick a drive to see its details and actions.")
        text.setObjectName("emptyText")
        text.setWordWrap(True)
        for label in (title, text):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(label)
        layout.addStretch(1)


class DetailsPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("detailsPanel")
        self.disk: Optional[Disk] = None
        self.busy = False

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.stack = QStackedWidget()
        outer.addWidget(self.stack)
        self.empty = _EmptyState()
        self.stack.addWidget(self.empty)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.page = QWidget()
        scroll.setWidget(self.page)
        self.stack.addWidget(scroll)

        self.body = body = QVBoxLayout(self.page)
        body.setSpacing(14)
        self._compact = None
        self._set_compact(False)

        header = QHBoxLayout()
        header.setSpacing(16)
        self.icon = DeviceIcon(44 if self._compact else 60)
        header.addWidget(self.icon, 0, Qt.AlignmentFlag.AlignTop)
        titles = QVBoxLayout()
        titles.setSpacing(4)
        self.title = QLabel()
        self.title.setObjectName("detailsTitle")
        self.title.setWordWrap(True)
        self.subtitle = QLabel()
        self.subtitle.setObjectName("detailsSubtitle")
        self.subtitle.setWordWrap(True)
        self.subtitle.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.badges = QHBoxLayout()
        self.badges.setSpacing(6)
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)
        titles.addLayout(self.badges)
        header.addLayout(titles, 1)
        body.addLayout(header)

        self.banner = ProtectionBanner()
        body.addWidget(self.banner)

        self.actions_heading = _heading("Actions")
        self.actions = ActionGrid()
        body.addSpacing(4)
        body.addWidget(self.actions_heading)
        body.addWidget(self.actions)

        body.addSpacing(4)
        body.addWidget(_heading("Partitions"))
        self.partitions = PartitionList()
        body.addWidget(self.partitions)
        body.addStretch(1)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._set_compact(event.size().width() < COMPACT_WIDTH)

    def _set_compact(self, compact: bool) -> None:
        """Tighter padding and a smaller icon when the panel is narrow."""
        if compact == self._compact:
            return
        self._compact = compact
        if compact:
            self.body.setContentsMargins(16, 16, 16, 20)
        else:
            self.body.setContentsMargins(28, 24, 28, 28)
        if hasattr(self, "icon"):
            self.icon.set_size(44 if compact else 60)

    def set_disk(self, disk: Optional[Disk]) -> None:
        previous = self.disk.identity if self.disk else None
        self.disk = disk
        if disk is None:
            if self.stack.currentWidget() is not self.empty:
                self.stack.setCurrentWidget(self.empty)
                fade_in(self.empty)
            return

        self.icon.set_device(disk.kind, disk.protection.locked)
        self.title.setText(disk.display_name)
        details = [disk.path, disk.size_text, disk.kind_label]
        if disk.transport:
            details.append(disk.transport.upper())
        if disk.serial:
            details.append(f"S/N {disk.serial}")
        self.subtitle.setText(" · ".join(details))
        clear_layout(self.badges)
        for text, tone in disk_badges(disk) or [("Ready", "accent")]:
            self.badges.addWidget(Badge(text, tone))
        self.badges.addStretch(1)

        self.banner.set_protection(disk.protection)
        self.partitions.set_volumes(disk.partitions)
        self._refresh_actions()

        if disk.identity != previous:
            self.stack.setCurrentIndex(1)
            fade_in(self.page)

    def set_busy(self, busy: bool) -> None:
        self.busy = busy
        self._refresh_actions()

    def _refresh_actions(self) -> None:
        if self.disk is None:
            return
        # Protected drives get no action buttons at all; the banner explains why.
        visible = not self.disk.protection.locked
        self.actions_heading.setVisible(visible)
        self.actions.setVisible(visible)
        self.actions.update_for(self.disk, self.busy)
