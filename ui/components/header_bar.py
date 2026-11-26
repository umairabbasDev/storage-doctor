"""Top bar: app title, live status, refresh and activity-log toggle."""

from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy

from ..qt_helpers import make_button
from ..widgets import ElidedLabel, LiveDot, Spinner

ICON_PATH = Path(__file__).resolve().parents[2] / "icon.png"
MIN_SPINNER_MS = 600  # keep feedback visible even when a scan is instant
COMPACT_WIDTH = 620  # below this the PRO pill is hidden
MINIMAL_WIDTH = 520  # below this the status text is hidden


class HeaderBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("headerBar")
        self.setFixedHeight(60)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 16, 0)
        layout.setSpacing(10)

        if ICON_PATH.exists():
            logo = QLabel()
            logo.setPixmap(QPixmap(str(ICON_PATH)).scaled(
                28, 28, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
            layout.addWidget(logo)

        title = QLabel("USB Doctor")
        title.setObjectName("appTitle")
        title.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        layout.addWidget(title)
        self.pro = QLabel("PRO")
        self.pro.setObjectName("proPill")
        layout.addWidget(self.pro, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addStretch(1)  # status shrinks before this gives up any space

        self.live_dot = LiveDot()
        self.spinner = Spinner(14)
        self.spinner.hide()
        self.status = ElidedLabel("Starting…")
        self.status.setObjectName("statusText")
        layout.addWidget(self.live_dot)
        layout.addWidget(self.spinner)
        layout.addWidget(self.status)
        layout.addSpacing(12)

        self.refresh_button = make_button("Refresh", tooltip="Scan for drives again (F5)")
        self.log_button = make_button("Activity", "ghost", "Show or hide the activity log (Ctrl+L)")
        self.log_button.setCheckable(True)
        layout.addWidget(self.refresh_button)
        layout.addWidget(self.log_button)

        self._spinner_until = QTimer(self, singleShot=True)
        self._spinner_until.timeout.connect(self._maybe_stop_spinner)
        self._scan_done = True

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        width = event.size().width()
        # Narrow windows: drop the decoration first, then the status text
        # (it stays available as the live dot's tooltip).
        self.pro.setVisible(width >= COMPACT_WIDTH)
        self.status.setVisible(width >= MINIMAL_WIDTH)

    def begin_manual_scan(self) -> None:
        self._scan_done = False
        self.live_dot.hide()
        self.spinner.start()
        self.status.setText("Scanning…")
        self._spinner_until.start(MIN_SPINNER_MS)

    def set_status(self, text: str, ok: bool = True) -> None:
        self._status_text = text
        self.live_dot.set_tone("success" if ok else "danger")
        self._scan_done = True
        if not self._spinner_until.isActive():
            self._maybe_stop_spinner()

    def _maybe_stop_spinner(self) -> None:
        if not self._scan_done:
            return
        self.spinner.stop()
        self.live_dot.show()
        self.status.setText(getattr(self, "_status_text", ""))
        self.live_dot.setToolTip(self.status.text())
