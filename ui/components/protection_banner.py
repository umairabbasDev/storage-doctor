"""Explains why a drive is locked, or why it needs extra care."""

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from storage import Protection

from ..icons import paint_lock, paint_status
from ..qt_helpers import set_style_property
from ..theme import color


class _BannerIcon(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(22, 22)
        self.locked = True

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        if self.locked:
            paint_lock(p, QRectF(self.rect()), color("danger_fg"))
        else:
            paint_status(p, QRectF(self.rect()), "warning", color("warning_fg"))
        p.end()


class ProtectionBanner(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("banner")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)
        self.icon = _BannerIcon()
        layout.addWidget(self.icon, 0, Qt.AlignmentFlag.AlignTop)
        text = QVBoxLayout()
        text.setSpacing(4)
        self.title = QLabel()
        self.title.setObjectName("bannerTitle")
        self.body = QLabel()
        self.body.setWordWrap(True)
        text.addWidget(self.title)
        text.addWidget(self.body)
        layout.addLayout(text, 1)

    def set_protection(self, protection: Protection) -> None:
        if not protection.locked and not protection.caution:
            self.hide()
            return
        self.icon.locked = protection.locked
        self.icon.update()
        set_style_property(self, "level", "locked" if protection.locked else "caution")
        if protection.locked:
            self.title.setText("This drive is protected")
        else:
            self.title.setText("Be careful with this drive")
        body = " ".join(protection.reasons)
        if protection.caution:
            body += " You will be asked to type its name before erasing it."
        self.body.setText(body)
        self.show()
