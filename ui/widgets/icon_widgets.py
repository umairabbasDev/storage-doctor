"""Widgets that display the painted icons."""

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QWidget

from storage.models import DiskKind

from ..icons import paint_device_icon, paint_lock, paint_status
from ..theme import color


class DeviceIcon(QWidget):
    """A device icon on a soft rounded tile, with an optional lock overlay."""

    def __init__(self, size: int = 44, parent=None):
        super().__init__(parent)
        self._kind = DiskKind.USB_FLASH
        self._locked = False
        self.setFixedSize(QSize(size, size))

    def set_device(self, kind: DiskKind, locked: bool) -> None:
        if (kind, locked) != (self._kind, self._locked):
            self._kind, self._locked = kind, locked
            self.update()

    def set_size(self, size: int) -> None:
        self.setFixedSize(QSize(size, size))

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = float(self.width())
        tile = "surface_hover" if self._locked else "accent_soft"
        ink = "text_muted" if self._locked else "accent_fg"
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color(tile))
        p.drawRoundedRect(QRectF(0, 0, side, side), side * 0.28, side * 0.28)
        pad = side * 0.22
        paint_device_icon(p, QRectF(pad, pad, side - 2 * pad, side - 2 * pad),
                          self._kind, color(ink))
        if self._locked:
            badge = side * 0.42
            rect = QRectF(side - badge + 2, side - badge + 2, badge - 2, badge - 2)
            p.setBrush(color("surface"))
            p.drawEllipse(rect.adjusted(-2, -2, 2, 2))
            paint_lock(p, rect, color("danger_fg"))
        p.end()


class StatusIcon(QWidget):
    """success / error / warning / info circle icon."""

    TOKENS = {"success": "success_fg", "error": "danger_fg",
              "warning": "warning_fg", "info": "accent_fg"}

    def __init__(self, kind: str = "info", size: int = 22, parent=None):
        super().__init__(parent)
        self._kind = kind
        self.setFixedSize(size, size)

    def set_kind(self, kind: str) -> None:
        self._kind = kind
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        paint_status(p, QRectF(self.rect()), self._kind,
                     color(self.TOKENS.get(self._kind, "accent_fg")))
        p.end()
