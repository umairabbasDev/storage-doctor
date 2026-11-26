"""
Line icons drawn with QPainter, so they look identical on every desktop and
need no image files or extra Qt modules. Each icon is drawn in a 24x24 grid.
"""

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

from storage.models import DiskKind


def _setup(p: QPainter, rect: QRectF, color: QColor) -> None:
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.translate(rect.topLeft())
    p.scale(rect.width() / 24.0, rect.height() / 24.0)
    pen = QPen(color, 1.7)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)


def _dot(p: QPainter, x: float, y: float, r: float, color: QColor) -> None:
    p.save()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    p.drawEllipse(QPointF(x, y), r, r)
    p.restore()


def _usb_flash(p, c):
    p.drawRoundedRect(QRectF(2, 7.5, 14, 9), 2.2, 2.2)
    p.drawRect(QRectF(16, 9.5, 5.5, 5))
    _dot(p, 17.9, 11.2, 0.75, c)
    _dot(p, 19.7, 11.2, 0.75, c)
    p.drawLine(QPointF(5.5, 12), QPointF(10, 12))


def _usb_drive(p, c):
    p.drawRoundedRect(QRectF(3.5, 3, 17, 18), 3, 3)
    p.drawLine(QPointF(7, 17), QPointF(13, 17))
    _dot(p, 17, 17, 1.1, c)


def _hdd(p, c):
    p.drawRoundedRect(QRectF(4, 2.5, 16, 19), 2.5, 2.5)
    p.drawEllipse(QPointF(12, 10), 4.5, 4.5)
    _dot(p, 12, 10, 1.1, c)
    p.drawLine(QPointF(8, 18), QPointF(16, 18))


def _ssd(p, c):
    p.drawRoundedRect(QRectF(3, 4.5, 18, 15), 2.5, 2.5)
    p.drawRoundedRect(QRectF(6.5, 8, 4.5, 8), 1, 1)
    p.drawRoundedRect(QRectF(13, 8, 4.5, 8), 1, 1)


def _nvme(p, c):
    p.drawRoundedRect(QRectF(2, 8, 20, 8), 1.6, 1.6)
    p.drawRect(QRectF(5, 10, 4, 4))
    p.drawRect(QRectF(11, 10, 4, 4))
    p.drawLine(QPointF(18.5, 10), QPointF(18.5, 14))


def _sd(p, c):
    path = QPainterPath()
    path.moveTo(9.5, 2.5)
    path.lineTo(18, 2.5)
    path.quadTo(19.5, 2.5, 19.5, 4)
    path.lineTo(19.5, 20)
    path.quadTo(19.5, 21.5, 18, 21.5)
    path.lineTo(6, 21.5)
    path.quadTo(4.5, 21.5, 4.5, 20)
    path.lineTo(4.5, 7.5)
    path.closeSubpath()
    p.drawPath(path)
    for x in (10, 13, 16):
        p.drawLine(QPointF(x, 5.5), QPointF(x, 8.5))


def _optical(p, c):
    p.drawEllipse(QPointF(12, 12), 9, 9)
    p.drawEllipse(QPointF(12, 12), 2.5, 2.5)


_DRAWERS = {
    DiskKind.USB_FLASH: _usb_flash,
    DiskKind.USB_DRIVE: _usb_drive,
    DiskKind.HDD: _hdd,
    DiskKind.SSD: _ssd,
    DiskKind.NVME: _nvme,
    DiskKind.SD_CARD: _sd,
    DiskKind.OPTICAL: _optical,
}


def paint_device_icon(p: QPainter, rect: QRectF, kind: DiskKind, color: QColor) -> None:
    _setup(p, rect, color)
    _DRAWERS.get(kind, _hdd)(p, color)
    p.restore()


def paint_lock(p: QPainter, rect: QRectF, color: QColor) -> None:
    _setup(p, rect, color)
    p.drawRoundedRect(QRectF(5, 10.5, 14, 10.5), 2.2, 2.2)
    path = QPainterPath()
    path.moveTo(8, 10.5)
    path.lineTo(8, 7.5)
    path.arcTo(QRectF(8, 3.5, 8, 8), 180, -180)
    path.lineTo(16, 10.5)
    p.drawPath(path)
    _dot(p, 12, 15.5, 1.3, color)
    p.restore()


def paint_status(p: QPainter, rect: QRectF, kind: str, color: QColor) -> None:
    """Circle icons for results: 'success', 'error', 'warning', 'info'."""
    _setup(p, rect, color)
    p.drawEllipse(QPointF(12, 12), 9.5, 9.5)
    if kind == "success":
        path = QPainterPath()
        path.moveTo(7.5, 12.5)
        path.lineTo(10.5, 15.5)
        path.lineTo(16.5, 9)
        p.drawPath(path)
    elif kind == "error":
        p.drawLine(QPointF(9, 9), QPointF(15, 15))
        p.drawLine(QPointF(15, 9), QPointF(9, 15))
    else:
        top, bottom = (7, 13.5) if kind == "warning" else (11, 16.5)
        p.drawLine(QPointF(12, top), QPointF(12, bottom))
        _dot(p, 12, 16.8 if kind == "warning" else 7.6, 1.1, color)
    p.restore()
