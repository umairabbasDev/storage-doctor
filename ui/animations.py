"""
Reusable animations.

All helpers keep a reference to their animation on the widget so it is not
garbage-collected mid-flight, and clean up graphics effects when finished
(lingering opacity effects slow down painting).
"""

from PyQt6.QtCore import (QAbstractAnimation, QEasingCurve, QPropertyAnimation,
                          QTimer, QVariantAnimation)
from PyQt6.QtWidgets import QGraphicsOpacityEffect, QWidget

FAST = 160
NORMAL = 240
SLOW = 360


def fade_in(widget: QWidget, duration: int = NORMAL, delay: int = 0) -> None:
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)

    anim = QPropertyAnimation(effect, b"opacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def done() -> None:
        if widget.graphicsEffect() is effect:
            widget.setGraphicsEffect(None)

    anim.finished.connect(done)
    widget._fade_animation = anim
    if delay:
        QTimer.singleShot(delay, anim.start)
    else:
        anim.start()


def fade_out(widget: QWidget, duration: int = FAST, on_done=None) -> None:
    effect = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(effect)
    anim = QPropertyAnimation(effect, b"opacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(1.0)
    anim.setEndValue(0.0)
    anim.setEasingCurve(QEasingCurve.Type.InCubic)
    if on_done is not None:
        anim.finished.connect(on_done)
    widget._fade_animation = anim
    anim.start()


def animate_height(widget: QWidget, start: int, end: int,
                   duration: int = NORMAL, on_done=None) -> None:
    """Animate maximumHeight (works inside layouts, unlike geometry)."""
    old = getattr(widget, "_height_animation", None)
    if old is not None and old.state() == QAbstractAnimation.State.Running:
        start = widget.maximumHeight()
        old.stop()
    anim = QPropertyAnimation(widget, b"maximumHeight", widget)
    anim.setDuration(duration)
    anim.setStartValue(start)
    anim.setEndValue(end)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    if on_done is not None:
        anim.finished.connect(on_done)
    widget._height_animation = anim
    anim.start()


def tween(owner, start: float, end: float, duration: int, on_value,
          easing=QEasingCurve.Type.OutCubic, loop: bool = False) -> QVariantAnimation:
    """Animate a plain number and call `on_value` on each frame."""
    anim = QVariantAnimation(owner)
    anim.setStartValue(float(start))
    anim.setEndValue(float(end))
    anim.setDuration(duration)
    anim.setEasingCurve(easing)
    if loop:
        anim.setLoopCount(-1)
    anim.valueChanged.connect(on_value)
    return anim
