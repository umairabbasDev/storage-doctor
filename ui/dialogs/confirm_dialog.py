"""Confirmation for destructive actions, with optional type-to-confirm."""

from typing import Optional

from PyQt6.QtWidgets import QLabel, QLineEdit, QWidget

from storage import Disk

from .base_dialog import BaseDialog, disk_summary


class ConfirmDialog(BaseDialog):
    def __init__(self, parent: QWidget, title: str, text: str, confirm_text: str,
                 disk: Optional[Disk] = None, danger: bool = True,
                 require_typing: Optional[str] = None):
        super().__init__(parent, title, text)
        if disk is not None:
            self.content.addWidget(disk_summary(disk))

        self.typed: Optional[QLineEdit] = None
        if require_typing:
            prompt = QLabel(f"Type <b>{require_typing}</b> to confirm:")
            self.content.addWidget(prompt)
            self.typed = QLineEdit()
            self.typed.setPlaceholderText(require_typing)
            self.content.addWidget(self.typed)

        self.add_button("Cancel", role="reject")
        self.confirm = self.add_button(confirm_text, "danger" if danger else "primary", "accept")

        if self.typed is not None:
            expected = require_typing
            self.confirm.setEnabled(False)
            self.typed.textChanged.connect(
                lambda t: self.confirm.setEnabled(t.strip() == expected))
            self.typed.setFocus()
        else:
            # Destructive defaults stay on Cancel, so Enter never erases a drive.
            self.confirm.setDefault(not danger)
            self.confirm.setAutoDefault(not danger)
