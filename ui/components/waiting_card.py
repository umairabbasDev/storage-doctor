"""Shown in the list while no removable drive is connected."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout

from ..widgets import Radar


class WaitingCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("waitingCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 22)
        layout.setSpacing(8)
        layout.addWidget(Radar(92), 0, Qt.AlignmentFlag.AlignHCenter)

        title = QLabel("Waiting for a drive")
        title.setObjectName("waitingTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text = QLabel("Plug in a USB drive or SD card. It will show up here automatically.")
        text.setObjectName("waitingText")
        text.setWordWrap(True)
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(text)
