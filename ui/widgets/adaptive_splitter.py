"""A two-pane splitter: side by side when wide, stacked when narrow."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QSplitter, QWidget


class AdaptiveSplitter(QSplitter):
    """Holds a side pane and a main pane and picks the orientation that fits.

    Wide: [side | main], with the side pane at `side_width` (clamped).
    Narrow: side pane on top (about `stacked_ratio` of the height), main below.
    """

    stacked_changed = pyqtSignal(bool)

    def __init__(self, side: QWidget, main: QWidget, breakpoint: int = 720,
                 side_width: tuple = (240, 340, 380), stacked_ratio: float = 0.36,
                 parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.side, self.main = side, main
        self.breakpoint = breakpoint
        self.side_min, self.side_pref, self.side_max = side_width
        self.stacked_ratio = stacked_ratio
        self.stacked = None
        self.setChildrenCollapsible(False)
        self.setHandleWidth(1)
        self.addWidget(side)
        self.addWidget(main)
        self.setStretchFactor(0, 0)
        self.setStretchFactor(1, 1)
        self._apply(False)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        stacked = event.size().width() < self.breakpoint
        if stacked != self.stacked:
            self._apply(stacked)

    def _apply(self, stacked: bool) -> None:
        self.stacked = stacked
        if stacked:
            self.setOrientation(Qt.Orientation.Vertical)
            self.side.setMinimumSize(0, 150)
            self.main.setMinimumSize(0, 220)
            total = max(self.height(), 1)
            side = int(total * self.stacked_ratio)
            self.setSizes([side, total - side])
        else:
            self.setOrientation(Qt.Orientation.Horizontal)
            self.side.setMinimumSize(self.side_min, 0)
            self.main.setMinimumSize(320, 0)
            total = max(self.width(), 1)
            side = max(self.side_min, min(self.side_max, int(total * 0.3), self.side_pref))
            self.setSizes([side, total - side])
        self.stacked_changed.emit(stacked)
