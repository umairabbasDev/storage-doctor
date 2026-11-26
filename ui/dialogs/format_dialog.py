"""Choose a filesystem and label before formatting a drive."""

from typing import Dict, Tuple

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QLabel, QLineEdit, QVBoxLayout, QWidget

from storage import Disk
from storage.filesystems import FILESYSTEMS, FilesystemSpec, find_tool, sanitize_label

from ..qt_helpers import set_style_property
from .base_dialog import BaseDialog, disk_summary


class _FsOption(QFrame):
    clicked = pyqtSignal(str)

    def __init__(self, spec: FilesystemSpec, available: bool):
        super().__init__()
        self.setObjectName("fsOption")
        self.key = spec.key
        self.available = available
        self.setCursor(Qt.CursorShape.PointingHandCursor if available
                       else Qt.CursorShape.ForbiddenCursor)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(2)
        self.setMinimumHeight(60)
        title = QLabel(spec.title + ("" if available else "  (not installed)"))
        title.setObjectName("fsTitle")
        text = QLabel(spec.description if available
                      else f"Install the '{spec.package}' package to use this.")
        text.setObjectName("fsText")
        text.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(text)
        self.setEnabled(available)

    def mousePressEvent(self, _event) -> None:
        if self.available:
            self.clicked.emit(self.key)


class FormatDialog(BaseDialog):
    def __init__(self, parent: QWidget, disk: Disk):
        super().__init__(parent, f"Format {disk.display_name}",
                         "Everything on this drive will be permanently erased.", 560)
        self.disk = disk
        self.content.addWidget(disk_summary(disk))

        grid = QVBoxLayout()
        grid.setSpacing(8)
        self.options: Dict[str, _FsOption] = {}
        for spec in FILESYSTEMS.values():
            option = _FsOption(spec, find_tool(spec.tool) is not None)
            option.clicked.connect(self._select)
            self.options[spec.key] = option
            grid.addWidget(option)
        self.content.addLayout(grid)

        self.content.addWidget(QLabel("Volume name"))
        self.label_edit = QLineEdit("USB")
        self.label_edit.setClearButtonEnabled(True)
        self.content.addWidget(self.label_edit)
        self.label_hint = QLabel()
        self.label_hint.setObjectName("dialogText")
        self.content.addWidget(self.label_hint)

        self.typed = None
        if disk.protection.caution:
            self.content.addWidget(QLabel(f"Type <b>{disk.name}</b> to confirm:"))
            self.typed = QLineEdit()
            self.typed.setPlaceholderText(disk.name)
            self.typed.textChanged.connect(self._update_confirm)
            self.content.addWidget(self.typed)

        self.add_button("Cancel", role="reject")
        self.confirm = self.add_button("Erase and format", "danger")
        self.confirm.clicked.connect(self.accept)
        self.label_edit.textChanged.connect(self._update_hint)

        available = [k for k, o in self.options.items() if o.available]
        self.selected = "exfat" if "exfat" in available else (available[0] if available else "")
        self._select(self.selected)

    def _select(self, key: str) -> None:
        self.selected = key
        for option_key, option in self.options.items():
            set_style_property(option, "checked", option_key == key)
        if key:
            self.label_edit.setMaxLength(FILESYSTEMS[key].max_label)
        self._update_hint()

    def _update_hint(self) -> None:
        if not self.selected:
            self.label_hint.setText("No supported filesystem tools are installed.")
        else:
            spec = FILESYSTEMS[self.selected]
            final = sanitize_label(spec, self.label_edit.text())
            note = f"Up to {spec.max_label} characters"
            if final and final != self.label_edit.text().strip():
                note += f" · will be saved as “{final}”"
            self.label_hint.setText(note + ".")
        self._update_confirm()

    def _update_confirm(self, *_args) -> None:
        typed_ok = self.typed is None or self.typed.text().strip() == self.disk.name
        self.confirm.setEnabled(bool(self.selected) and typed_ok)

    def values(self) -> Tuple[str, str]:
        spec = FILESYSTEMS[self.selected]
        return self.selected, sanitize_label(spec, self.label_edit.text())
