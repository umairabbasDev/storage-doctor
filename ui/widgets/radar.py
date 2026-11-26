"""Pulsing 'waiting for a drive' animation."""

from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtWidgets import QWidget

from storage.models import DiskKind

from ..animations import tween
from ..icons import paint_device_icon
from ..theme import color

RINGS = 3


class Radar(QWidget):
    def __init__(self, size: int = 96, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._phase = 0.0
        self._anim = tween(self, 0, 1, 2600, self._set_phase,
                           QEasingCurve.Type.Linear, loop=True)

    def _set_phase(self, value) -> None:
        self._phase = value
        self.update()

    # Only animate while visible, to save CPU.
    def showEvent(self, event) -> None:
        self._anim.start()
        super().showEvent(event)

    def hideEvent(self, event) -> None:
        self._anim.stop()
        super().hideEvent(event)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QPointF(self.width() / 2, self.height() / 2)
        max_r = self.width() / 2 - 2
        core_r = max_r * 0.42

        for i in range(RINGS):
            t = (self._phase + i / RINGS) % 1.0
            radius = core_r + (max_r - core_r) * t
            p.setPen(QPen(color("accent", int(150 * (1 - t))), 1.6))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(center, radius, radius)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color("accent_soft"))
        p.drawEllipse(center, core_r, core_r)
        icon = core_r * 1.15
        paint_device_icon(p, QRectF(center.x() - icon / 2, center.y() - icon / 2, icon, icon),
                          DiskKind.USB_FLASH, color("accent_fg"))
        p.end()
