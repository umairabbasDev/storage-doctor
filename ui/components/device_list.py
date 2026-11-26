"""
Left column: every connected drive, grouped into removable drives (which can
be modified) and internal/system drives (shown, but protected).
"""

from typing import Dict, List, Optional

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import QFrame, QLabel, QScrollArea, QVBoxLayout, QWidget

from storage import Disk

from ..animations import fade_in
from .device_card import DeviceCard
from .waiting_card import WaitingCard


def _section_title(text: str) -> QLabel:
    label = QLabel(text.upper())
    label.setObjectName("sectionTitle")
    return label


class DeviceList(QFrame):
    selection_changed = pyqtSignal(object)  # Disk or None

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("deviceList")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.cards: Dict[str, DeviceCard] = {}
        self.selected_id: Optional[str] = None
        self._first_update = True

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)
        body = QVBoxLayout(content)
        body.setContentsMargins(16, 18, 12, 18)
        body.setSpacing(8)

        self.removable_title = _section_title("Removable drives")
        body.addWidget(self.removable_title)
        self.removable_box = QVBoxLayout()
        self.removable_box.setSpacing(8)
        body.addLayout(self.removable_box)
        self.waiting = WaitingCard()
        body.addWidget(self.waiting)

        body.addSpacing(14)
        self.internal_title = _section_title("Internal & system drives")
        self.internal_hint = QLabel("Protected — these cannot be changed.")
        self.internal_hint.setObjectName("sectionHint")
        self.internal_hint.setWordWrap(True)
        body.addWidget(self.internal_title)
        body.addWidget(self.internal_hint)
        self.internal_box = QVBoxLayout()
        self.internal_box.setSpacing(8)
        body.addLayout(self.internal_box)
        body.addStretch(1)
        self._set_internal_visible(False)

    # ------------------------------------------------------------------ public
    def set_disks(self, disks: List[Disk]) -> None:
        external = [d for d in disks if d.external]
        internal = [d for d in disks if not d.external]
        current_ids = {d.identity for d in disks}
        new_external = [d for d in external if d.identity not in self.cards]

        for identity in list(self.cards):
            if identity not in current_ids:
                self.cards.pop(identity).deleteLater()

        self._place(self.removable_box, external)
        self._place(self.internal_box, internal)
        self.waiting.setVisible(not external)
        self._set_internal_visible(bool(internal))
        self.removable_title.setText(
            f"REMOVABLE DRIVES · {len(external)}" if external else "REMOVABLE DRIVES"
        )

        # Keep the selection if the drive is still there, otherwise pick a
        # newly plugged-in drive (or the first removable one at start-up).
        if self.selected_id not in current_ids:
            self.selected_id = None
        if new_external and (not self._first_update or self.selected_id is None):
            self.selected_id = new_external[0].identity
        self._first_update = False
        self._apply_selection()

    def select(self, identity: str) -> None:
        if identity in self.cards and identity != self.selected_id:
            self.selected_id = identity
            self._apply_selection()

    def selected_disk(self) -> Optional[Disk]:
        card = self.cards.get(self.selected_id or "")
        return card.disk if card else None

    # ----------------------------------------------------------------- private
    def _place(self, box: QVBoxLayout, disks: List[Disk]) -> None:
        for index, disk in enumerate(disks):
            card = self.cards.get(disk.identity)
            if card is None:
                card = DeviceCard(disk)
                card.clicked.connect(self._on_card_clicked)
                self.cards[disk.identity] = card
                box.insertWidget(index, card)
                fade_in(card, delay=index * 60 if self._first_update else 0)
            else:
                card.set_disk(disk)
                if box.indexOf(card) != index:
                    box.removeWidget(card)
                    box.insertWidget(index, card)

    def _set_internal_visible(self, visible: bool) -> None:
        self.internal_title.setVisible(visible)
        self.internal_hint.setVisible(visible)

    def _on_card_clicked(self, disk: Disk) -> None:
        self.setFocus()
        if disk.identity != self.selected_id:
            self.selected_id = disk.identity
            self._apply_selection()

    def _apply_selection(self) -> None:
        for identity, card in self.cards.items():
            card.set_selected(identity == self.selected_id)
        # Matters when the list is short (stacked above the details).
        QTimer.singleShot(0, self.scroll_to_selected)
        self.selection_changed.emit(self.selected_disk())

    def scroll_to_selected(self) -> None:
        card = self.cards.get(self.selected_id or "")
        if card is not None:
            self.scroll.ensureWidgetVisible(card, 0, 8)

    def _ordered_ids(self) -> List[str]:
        ids = []
        for box in (self.removable_box, self.internal_box):
            for i in range(box.count()):
                widget = box.itemAt(i).widget()
                if isinstance(widget, DeviceCard) and widget.disk.identity in self.cards:
                    ids.append(widget.disk.identity)
        return ids

    def keyPressEvent(self, event) -> None:
        step = {Qt.Key.Key_Up: -1, Qt.Key.Key_Down: 1}.get(event.key())
        ids = self._ordered_ids()
        if step is None or not ids:
            super().keyPressEvent(event)
            return
        index = ids.index(self.selected_id) + step if self.selected_id in ids else 0
        self.selected_id = ids[max(0, min(len(ids) - 1, index))]
        self._apply_selection()
