"""Thin, animated 'space used' bar."""

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QSizePolicy, QWidget

from ..animations import NORMAL, SLOW, tween
from ..theme import color


class UsageBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(6)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._shown = 0.0
        self._target = 0.0
        self._anim = None

    def set_fraction(self, fraction: float, animate: bool = True) -> None:
        fraction = max(0.0, min(1.0, fraction))
        if abs(fraction - self._target) < 0.001:
            return
        self._target = fraction
        if not animate:
            self._set_shown(fraction)
            return
        if self._anim is not None:
            self._anim.stop()
        duration = SLOW if self._shown == 0 else NORMAL
        self._anim = tween(self, self._shown, fraction, duration, self._set_shown)
        self._anim.start()

    def _set_shown(self, value) -> None:
        self._shown = value
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        rect = QRectF(self.rect())
        radius = rect.height() / 2
        p.setBrush(color("surface_hover"))
        p.drawRoundedRect(rect, radius, radius)
        if self._shown > 0:
            token = "danger" if self._target > 0.9 else "accent"
            fill = QRectF(rect.x(), rect.y(), max(rect.height(), rect.width() * self._shown),
                          rect.height())
            p.setBrush(color(token))
            p.drawRoundedRect(fill, radius, radius)
        p.end()
