"""Live progress of a running operation (non-blocking)."""

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation
from PyQt6.QtGui import QTextOption
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPlainTextEdit, QProgressBar, QWidget

from core import OperationRunner
from helper.protocol import EXIT_CANCELLED

from ..animations import animate_height
from ..qt_helpers import set_style_property
from ..widgets import Spinner, StatusIcon
from .base_dialog import BaseDialog


class OperationDialog(BaseDialog):
    def __init__(self, parent: QWidget, runner: OperationRunner):
        super().__init__(parent, runner.spec.title, "", 520)
        self.runner = runner
        self.finished_ok = None
        # Not modal: Qt ignores the main window's close button while a modal
        # dialog blocks it. Drive actions are disabled while this runs anyway.
        self.setModal(False)

        row = QHBoxLayout()
        row.setSpacing(10)
        self.spinner = Spinner(18)
        self.status_icon = StatusIcon("success", 22)
        self.status_icon.hide()
        self.stage = QLabel("Starting…")
        self.stage.setWordWrap(True)
        row.addWidget(self.spinner)
        row.addWidget(self.status_icon)
        row.addWidget(self.stage, 1)
        self.content.addLayout(row)

        self.bar = QProgressBar()
        self.bar.setRange(0, 0)  # busy until the first progress update
        self.content.addWidget(self.bar)
        self.detail = QLabel("")
        self.detail.setObjectName("dialogText")
        self.detail.setWordWrap(True)
        self.content.addWidget(self.detail)

        self.log_view = QPlainTextEdit()
        self.log_view.setObjectName("logView")
        self.log_view.setReadOnly(True)
        self.log_view.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.log_view.setMaximumHeight(0)
        self.content.addWidget(self.log_view)

        self.details_button = self.add_button("Show details", "ghost")
        self.details_button.setCheckable(True)
        self.details_button.toggled.connect(self._toggle_details)
        self.buttons.insertWidget(0, self.details_button)
        self.cancel_button = self.add_button("Stop", "")
        self.cancel_button.setVisible(runner.spec.cancellable)
        self.cancel_button.clicked.connect(self._cancel)
        self.close_button = self.add_button("Close", "primary", "accept")
        self.close_button.hide()

        self._bar_anim = QPropertyAnimation(self.bar, b"value", self)
        self._bar_anim.setDuration(350)
        self._bar_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        runner.stage.connect(self._on_stage)
        runner.progress.connect(self._on_progress)
        runner.log_line.connect(lambda _lvl, text: self.log_view.appendPlainText(text))
        runner.finished.connect(self._on_finished)
        self.spinner.start()

    # Esc or the title-bar X must not hide the dialog while work is running.
    def reject(self) -> None:
        if self.finished_ok is not None:
            super().reject()

    def closeEvent(self, event) -> None:
        if self.finished_ok is None:
            event.ignore()
        else:
            super().closeEvent(event)

    def _toggle_details(self, shown: bool) -> None:
        self.details_button.setText("Hide details" if shown else "Show details")
        animate_height(self.log_view, self.log_view.maximumHeight(), 160 if shown else 0)

    def _cancel(self) -> None:
        self.cancel_button.setEnabled(False)
        self.runner.cancel()

    def _on_stage(self, text: str) -> None:
        self.stage.setText(text)

    def _on_progress(self, value: int, detail: str) -> None:
        if value < 0:
            self.bar.setRange(0, 0)
        else:
            if self.bar.maximum() == 0:
                self.bar.setRange(0, 100)
                self.bar.setValue(0)
            self._bar_anim.stop()
            self._bar_anim.setStartValue(self.bar.value())
            self._bar_anim.setEndValue(value)
            self._bar_anim.start()
        if detail:
            self.detail.setText(detail)

    def _on_finished(self, ok: bool, message: str, code: int) -> None:
        self.finished_ok = ok
        self.spinner.stop()
        kind = "success" if ok else ("warning" if code == EXIT_CANCELLED else "error")
        self.status_icon.set_kind(kind)
        self.status_icon.show()
        self.stage.setText(message)
        self.detail.setText("")
        self._bar_anim.stop()
        self.bar.setRange(0, 100)
        self.bar.setValue(100)
        set_style_property(self.bar, "state", "success" if ok else "error")
        self.cancel_button.hide()
        self.close_button.show()
        self.close_button.setFocus()
