"""Small animated status indicators."""

from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtWidgets import QWidget

from ..animations import tween
from ..theme import color


class Spinner(QWidget):
    """Rotating arc shown while something is in progress."""

    def __init__(self, size: int = 16, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._angle = 0.0
        self._anim = tween(self, 0, 360, 900, self._set_angle,
                           QEasingCurve.Type.Linear, loop=True)

    def _set_angle(self, value) -> None:
        self._angle = value
        self.update()

    def start(self) -> None:
        self.show()
        self._anim.start()

    def stop(self) -> None:
        self._anim.stop()
        self.hide()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        width = max(2.0, self.width() / 8)
        rect = QRectF(self.rect()).adjusted(width, width, -width, -width)
        p.setPen(QPen(color("border"), width))
        p.drawEllipse(rect)
        pen = QPen(color("accent"), width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(rect, int(-self._angle * 16), 100 * 16)
        p.end()


class LiveDot(QWidget):
    """A dot with a soft 'breathing' halo: the app is watching for drives."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(14, 14)
        self._phase = 0.0
        self._tone = "success"
        self._anim = tween(self, 0, 1, 1800, self._set_phase,
                           QEasingCurve.Type.InOutSine, loop=True)

    def _set_phase(self, value) -> None:
        self._phase = value
        self.update()

    def set_tone(self, tone: str) -> None:
        self._tone = tone
        self.update()

    def showEvent(self, event) -> None:
        self._anim.start()
        super().showEvent(event)

    def hideEvent(self, event) -> None:
        self._anim.stop()
        super().hideEvent(event)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        center = QPointF(self.width() / 2, self.height() / 2)
        base = "success" if self._tone == "success" else "danger"
        halo = color(base, int(110 * (1 - self._phase)))
        p.setBrush(halo)
        p.drawEllipse(center, 3 + 4 * self._phase, 3 + 4 * self._phase)
        p.setBrush(color(base))
        p.drawEllipse(center, 3.5, 3.5)
        p.end()
