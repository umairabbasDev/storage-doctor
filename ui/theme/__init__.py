"""
Theme handling: picks light or dark from the desktop setting (or the
USBDOCTOR_THEME=light|dark environment variable) and follows live changes.

Custom-painted widgets call `color("accent")` while painting, so they always
match the active theme.
"""

import os

from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QGuiApplication, QPalette
from PyQt6.QtWidgets import QApplication

from .palette import DARK, LIGHT
from .stylesheet import build_stylesheet

_tokens = LIGHT


def color(name: str, alpha: int = 255) -> QColor:
    c = QColor(_tokens[name])
    c.setAlpha(alpha)
    return c


def is_dark() -> bool:
    return _tokens is DARK


class ThemeManager(QObject):
    changed = pyqtSignal()

    def __init__(self, app: QApplication):
        super().__init__(app)
        self.app = app
        hints = QGuiApplication.styleHints()
        if hasattr(hints, "colorSchemeChanged"):
            hints.colorSchemeChanged.connect(lambda *_: self.apply())

    def _wants_dark(self) -> bool:
        forced = os.environ.get("USBDOCTOR_THEME", "").lower()
        if forced in ("light", "dark"):
            return forced == "dark"
        hints = QGuiApplication.styleHints()
        if hasattr(hints, "colorScheme"):
            scheme = hints.colorScheme()
            if scheme != Qt.ColorScheme.Unknown:
                return scheme == Qt.ColorScheme.Dark
        return self.app.palette().color(QPalette.ColorRole.Window).lightness() < 128

    def apply(self) -> None:
        global _tokens
        _tokens = DARK if self._wants_dark() else LIGHT
        self.app.setPalette(_make_palette())
        self.app.setStyleSheet(build_stylesheet(_tokens))
        for widget in self.app.allWidgets():
            widget.update()
        self.changed.emit()


def _make_palette() -> QPalette:
    pal = QPalette()
    roles = {
        QPalette.ColorRole.Window: "bg",
        QPalette.ColorRole.WindowText: "text",
        QPalette.ColorRole.Base: "surface",
        QPalette.ColorRole.AlternateBase: "surface_alt",
        QPalette.ColorRole.Text: "text",
        QPalette.ColorRole.Button: "surface",
        QPalette.ColorRole.ButtonText: "text",
        QPalette.ColorRole.Highlight: "accent",
        QPalette.ColorRole.HighlightedText: "on_accent",
        QPalette.ColorRole.ToolTipBase: "surface",
        QPalette.ColorRole.ToolTipText: "text",
        QPalette.ColorRole.PlaceholderText: "text_faint",
    }
    for role, token in roles.items():
        pal.setColor(role, color(token))
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, color("text_faint"))
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, color("text_faint"))
    pal.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, color("text_faint"))
    return pal


__all__ = ["ThemeManager", "color", "is_dark"]
