"""Small colored pill label."""

from PyQt6.QtWidgets import QLabel

from ..qt_helpers import set_style_property


class Badge(QLabel):
    TONES = ("neutral", "accent", "success", "warning", "danger")

    def __init__(self, text: str = "", tone: str = "neutral", parent=None):
        super().__init__(text, parent)
        self.setProperty("badge", True)
        self.setProperty("tone", tone)

    def set_tone(self, tone: str) -> None:
        set_style_property(self, "tone", tone)
