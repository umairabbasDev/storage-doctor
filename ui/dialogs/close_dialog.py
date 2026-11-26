"""Asked when the user closes the window while an operation is running."""

from PyQt6.QtWidgets import QWidget

from .base_dialog import BaseDialog


class CloseDialog(BaseDialog):
    KEEP_OPEN = 0
    CLOSE_WHEN_DONE = 1
    STOP_AND_CLOSE = 2

    def __init__(self, parent: QWidget, operation: str, cancellable: bool):
        super().__init__(
            parent, "An operation is still running",
            f"{operation} is in progress. Stopping it halfway would leave the drive "
            "unusable, so the window will close as soon as it finishes.",
        )
        self.choice = self.KEEP_OPEN
        keep = self.add_button("Keep open", role="reject")
        keep.setDefault(True)
        if cancellable:
            stop = self.add_button("Stop and close", "danger")
            stop.clicked.connect(lambda: self._choose(self.STOP_AND_CLOSE))
        later = self.add_button("Close when finished", "primary")
        later.clicked.connect(lambda: self._choose(self.CLOSE_WHEN_DONE))

    def _choose(self, choice: int) -> None:
        self.choice = choice
        self.accept()

    def ask(self) -> int:
        self.exec()
        return self.choice
