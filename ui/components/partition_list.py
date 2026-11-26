"""The partitions (volumes) on the selected drive."""

from typing import List

from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from storage import Volume
from storage.units import human_size

from ..qt_helpers import breakable, clear_layout
from ..widgets import Badge, ElidedLabel, UsageBar


def _fs_name(volume: Volume) -> str:
    names = {"vfat": "FAT", "exfat": "exFAT", "ntfs": "NTFS", "ext4": "ext4",
             "iso9660": "ISO 9660", "swap": "Swap", "crypto_LUKS": "Encrypted (LUKS)",
             "btrfs": "Btrfs", "xfs": "XFS", "LVM2_member": "LVM"}
    return names.get(volume.fstype, volume.fstype or "No filesystem")


class PartitionRow(QFrame):
    def __init__(self, volume: Volume, parent=None):
        super().__init__(parent)
        self.setObjectName("partitionRow")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(8)
        name = ElidedLabel(volume.label or volume.name)
        name.setObjectName("partitionName")
        top.addWidget(name)
        top.addWidget(Badge(_fs_name(volume), "neutral"))
        top.addStretch(1)
        size = QLabel(human_size(volume.size))
        size.setObjectName("partitionMeta")
        top.addWidget(size)
        layout.addLayout(top)

        meta_parts = [volume.path]
        if volume.is_mounted:
            shown = ["swap" if m == "[SWAP]" else m for m in volume.mountpoints]
            meta_parts.append("Mounted at " + ", ".join(shown))
        else:
            meta_parts.append("Not mounted")
        meta = QLabel(breakable(" · ".join(meta_parts)))
        meta.setObjectName("partitionMeta")
        meta.setWordWrap(True)
        layout.addWidget(meta)

        fraction = volume.usage_fraction
        if fraction is not None:
            bar = UsageBar()
            bar.set_fraction(fraction)
            layout.addWidget(bar)
            used = QLabel(f"{human_size(volume.fsused)} used of {human_size(volume.fssize)}")
            used.setObjectName("partitionMeta")
            used.setWordWrap(True)
            layout.addWidget(used)


class PartitionList(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(8)
        self._signature = None

    def set_volumes(self, volumes: List[Volume]) -> None:
        signature = [(v.path, v.fstype, v.label, tuple(v.mountpoints), v.fsused) for v in volumes]
        if signature == self._signature:
            return  # unchanged: avoid flicker on background rescans
        self._signature = signature
        clear_layout(self.box)
        if not volumes:
            empty = QLabel("No partitions. Format the drive to use it.")
            empty.setObjectName("partitionMeta")
            empty.setWordWrap(True)
            self.box.addWidget(empty)
            return
        for volume in volumes:
            self.box.addWidget(PartitionRow(volume))
