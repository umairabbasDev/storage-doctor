"""Shared dialog layout: title, text, content area, button row, fade-in."""

import html

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (QDialog, QFrame, QHBoxLayout, QLabel, QVBoxLayout,
                             QWidget)

from storage import Disk
from storage.units import human_size

from ..qt_helpers import make_button


class BaseDialog(QDialog):
    def __init__(self, parent: QWidget, title: str, text: str = "", width: int = 480):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(self._fit_width(parent, width))

        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(24, 22, 24, 20)
        self.layout_.setSpacing(14)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("dialogTitle")
        self.title_label.setWordWrap(True)
        self.layout_.addWidget(self.title_label)
        self.text_label = QLabel(text)
        self.text_label.setObjectName("dialogText")
        self.text_label.setWordWrap(True)
        self.text_label.setVisible(bool(text))
        self.layout_.addWidget(self.text_label)

        self.content = QVBoxLayout()
        self.content.setSpacing(12)
        self.layout_.addLayout(self.content)

        self.buttons = QHBoxLayout()
        self.buttons.setSpacing(8)
        self.buttons.addStretch(1)
        self.layout_.addSpacing(4)
        self.layout_.addLayout(self.buttons)

    @staticmethod
    def _fit_width(parent: QWidget, width: int) -> int:
        """The preferred width, unless the screen is narrower than that."""
        screen = parent.screen() if parent is not None else QGuiApplication.primaryScreen()
        if screen is None:
            return width
        return min(width, screen.availableGeometry().width() - 48)

    def add_button(self, text: str, variant: str = "", role: str = ""):
        button = make_button(text, variant)
        self.buttons.addWidget(button)
        if role == "accept":
            button.clicked.connect(self.accept)
            button.setDefault(True)
        elif role == "reject":
            button.clicked.connect(self.reject)
        return button

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if getattr(self, "_shown_once", False):
            return
        self._shown_once = True
        # Window opacity is only supported on X11 (not Wayland or offscreen).
        if QGuiApplication.platformName() != "xcb":
            return
        anim = QPropertyAnimation(self, b"windowOpacity", self)
        anim.setDuration(180)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._fade = anim
        anim.start()


def disk_summary(disk: Disk) -> QFrame:
    """A box listing the drive and what is currently on it."""
    box = QFrame()
    box.setObjectName("infoBox")
    layout = QVBoxLayout(box)
    layout.setContentsMargins(14, 12, 14, 12)
    layout.setSpacing(4)
    name = QLabel(f"<b>{html.escape(disk.display_name)}</b>  ·  {disk.path}  ·  {disk.size_text}")
    name.setTextFormat(Qt.TextFormat.RichText)
    name.setWordWrap(True)
    layout.addWidget(name)
    volumes = disk.partitions
    if volumes:
        for v in volumes:
            title = v.label or v.name
            fs = v.fstype or "unknown"
            line = QLabel(f"• {title} — {fs}, {human_size(v.size)}")
            line.setObjectName("dialogText")
            line.setWordWrap(True)
            layout.addWidget(line)
    else:
        empty = QLabel("No partitions")
        empty.setObjectName("dialogText")
        layout.addWidget(empty)
    return box
