"""Non-blocking notifications that slide in at the bottom-right of the window."""

from PyQt6.QtCore import QEasingCurve, QEvent, QObject, QPoint, QPropertyAnimation, Qt, QTimer
from PyQt6.QtWidgets import (QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel,
                             QWidget)

from ..animations import FAST, NORMAL
from .icon_widgets import StatusIcon

MARGIN = 20
SPACING = 10
SLIDE = 24
MAX_TOASTS = 4


class Toast(QFrame):
    def __init__(self, parent: QWidget, text: str, kind: str):
        super().__init__(parent)
        self.setObjectName("toast")
        # Up to 420 px, but always inside the window with a margin each side.
        self.setFixedWidth(max(220, min(420, parent.width() - 2 * MARGIN)))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 16, 12)
        layout.setSpacing(10)
        layout.addWidget(StatusIcon(kind, 20), 0, Qt.AlignmentFlag.AlignTop)
        label = QLabel(text)
        label.setObjectName("toastText")
        label.setWordWrap(True)
        layout.addWidget(label, 1)
        self.opacity = QGraphicsOpacityEffect(self)
        self.opacity.setOpacity(0.0)
        self.setGraphicsEffect(self.opacity)
        self.adjustSize()
        self.closing = False
        self.clicked = None

    def mousePressEvent(self, _event) -> None:
        if self.clicked:
            self.clicked()


class ToastManager(QObject):
    def __init__(self, window: QWidget):
        super().__init__(window)
        self.window = window
        self.toasts = []
        window.installEventFilter(self)

    def show(self, text: str, kind: str = "info", timeout: int = 4500) -> None:
        toast = Toast(self.window, text, kind)
        toast.clicked = lambda t=toast: self._dismiss(t)
        self.toasts.append(toast)
        while len(self.toasts) > MAX_TOASTS:
            self._dismiss(self.toasts[0])
        self._layout(animate_new=toast)
        toast.show()
        toast.raise_()
        QTimer.singleShot(timeout, lambda t=toast: self._dismiss(t))

    def eventFilter(self, obj, event) -> bool:
        if obj is self.window and event.type() == QEvent.Type.Resize:
            self._layout()
        return False

    def _target_positions(self):
        y = self.window.height() - MARGIN
        for toast in reversed([t for t in self.toasts if not t.closing]):
            y -= toast.height()
            yield toast, QPoint(self.window.width() - toast.width() - MARGIN, y)
            y -= SPACING

    def _layout(self, animate_new=None) -> None:
        for toast, pos in self._target_positions():
            if toast is animate_new:
                toast.move(pos + QPoint(0, SLIDE))
                self._move(toast, pos, NORMAL)
                self._fade(toast, 0.0, 1.0, NORMAL)
            else:
                self._move(toast, pos, FAST)

    # Position and opacity use separate animations: Qt stops a running
    # animation when another one starts on the same property.
    def _move(self, toast: Toast, end: QPoint, duration: int) -> None:
        old = getattr(toast, "_move_anim", None)
        if old is not None:
            old.stop()
        anim = QPropertyAnimation(toast, b"pos", toast)
        anim.setDuration(duration)
        anim.setEndValue(end)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        toast._move_anim = anim
        anim.start()

    def _fade(self, toast: Toast, start: float, end: float, duration: int, on_done=None) -> None:
        old = getattr(toast, "_fade_anim", None)
        if old is not None:
            old.stop()
        anim = QPropertyAnimation(toast.opacity, b"opacity", toast)
        anim.setDuration(duration)
        anim.setStartValue(start)
        anim.setEndValue(end)
        if on_done:
            anim.finished.connect(on_done)
        toast._fade_anim = anim
        anim.start()

    def _dismiss(self, toast: Toast) -> None:
        if toast.closing or toast not in self.toasts:
            return
        toast.closing = True

        def remove() -> None:
            if toast in self.toasts:
                self.toasts.remove(toast)
            toast.deleteLater()

        self._move(toast, toast.pos() + QPoint(0, SLIDE // 2), FAST)
        self._fade(toast, toast.opacity.opacity(), 0.0, FAST, remove)
        self._layout()
