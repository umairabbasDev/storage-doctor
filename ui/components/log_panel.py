"""Collapsible activity log at the bottom of the window."""

import html
from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextOption
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QVBoxLayout

from ..animations import animate_height
from ..qt_helpers import make_button
from ..theme import color

EXPANDED_HEIGHT = 220
MAX_LINES = 2000
LEVEL_TOKENS = {"ERROR": "danger_fg", "WARNING": "warning_fg", "DEBUG": "text_faint"}


class LogPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("logPanel")
        self.expanded = False
        self.setMaximumHeight(0)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 12, 20, 14)
        layout.setSpacing(8)

        header = QHBoxLayout()
        title = QLabel("Activity")
        title.setObjectName("panelHeading")
        header.addWidget(title)
        header.addStretch(1)
        self.clear_button = make_button("Clear", "ghost")
        self.clear_button.clicked.connect(self.clear)
        header.addWidget(self.clear_button)
        layout.addLayout(header)

        self.view = QPlainTextEdit()
        self.view.setObjectName("logView")
        self.view.setReadOnly(True)
        self.view.setMaximumBlockCount(MAX_LINES)
        self.view.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        layout.addWidget(self.view)

    def append(self, level: str, text: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        ink = color(LEVEL_TOKENS.get(level, "text")).name()
        faint = color("text_faint").name()
        self.view.appendHtml(
            f'<span style="color:{faint}">{stamp}</span>&nbsp;&nbsp;'
            f'<span style="color:{ink}">{html.escape(text)}</span>'
        )
        bar = self.view.verticalScrollBar()
        bar.setValue(bar.maximum())

    def clear(self) -> None:
        self.view.clear()

    def set_expanded(self, expanded: bool) -> None:
        if expanded == self.expanded:
            return
        self.expanded = expanded
        if expanded:
            # At most a third of the window, so short windows keep their content.
            target = max(120, min(EXPANDED_HEIGHT, self.window().height() // 3))
            animate_height(self, self.maximumHeight(), target)
        else:
            animate_height(self, self.maximumHeight(), 0)
