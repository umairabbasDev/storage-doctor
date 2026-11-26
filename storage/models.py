"""Data models describing disks, their volumes and their protection status."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterator, List, Optional

from .units import human_size


class DiskKind(str, Enum):
    USB_FLASH = "usb_flash"
    USB_DRIVE = "usb_drive"
    SD_CARD = "sd_card"
    NVME = "nvme"
    SSD = "ssd"
    HDD = "hdd"
    OPTICAL = "optical"


KIND_LABELS = {
    DiskKind.USB_FLASH: "USB flash drive",
    DiskKind.USB_DRIVE: "External USB drive",
    DiskKind.SD_CARD: "SD card",
    DiskKind.NVME: "NVMe SSD",
    DiskKind.SSD: "SSD",
    DiskKind.HDD: "Hard disk",
    DiskKind.OPTICAL: "Optical drive",
}


class ProtectionLevel(str, Enum):
    NONE = "none"        # safe to modify
    CAUTION = "caution"  # allowed, but needs an extra typed confirmation
    LOCKED = "locked"    # never modified by this app


@dataclass
class Protection:
    level: ProtectionLevel = ProtectionLevel.NONE
    reasons: List[str] = field(default_factory=list)
    system: bool = False  # holds the running operating system

    @property
    def locked(self) -> bool:
        return self.level == ProtectionLevel.LOCKED

    @property
    def caution(self) -> bool:
        return self.level == ProtectionLevel.CAUTION


@dataclass
class Volume:
    """A partition, or a volume stacked on one (LUKS, LVM, RAID...)."""

    name: str
    path: str
    type: str
    size: int
    fstype: str = ""
    label: str = ""
    parttype: str = ""
    mountpoints: List[str] = field(default_factory=list)
    fssize: Optional[int] = None
    fsused: Optional[int] = None
    children: List["Volume"] = field(default_factory=list)

    def walk(self) -> Iterator["Volume"]:
        yield self
        for child in self.children:
            yield from child.walk()

    @property
    def is_mounted(self) -> bool:
        return bool(self.mountpoints)

    @property
    def usage_fraction(self) -> Optional[float]:
        if self.fssize and self.fsused is not None and self.fssize > 0:
            return max(0.0, min(1.0, self.fsused / self.fssize))
        return None


@dataclass
class Disk:
    """A whole physical (or virtual) disk."""

    name: str
    path: str
    type: str
    size: int
    model: str = ""
    vendor: str = ""
    serial: str = ""
    transport: str = ""
    removable: bool = False
    hotplug: bool = False
    rotational: bool = False
    read_only: bool = False
    pttype: str = ""
    # A filesystem written directly on the disk (no partition table).
    fstype: str = ""
    label: str = ""
    mountpoints: List[str] = field(default_factory=list)
    fssize: Optional[int] = None
    fsused: Optional[int] = None
    children: List[Volume] = field(default_factory=list)
    kind: DiskKind = DiskKind.HDD
    external: bool = False
    protection: Protection = field(default_factory=Protection)

    # ----------------------------------------------------------------- tree
    def walk_volumes(self) -> Iterator[Volume]:
        for child in self.children:
            yield from child.walk()

    @property
    def partitions(self) -> List[Volume]:
        """Top-level volumes, or the disk itself when it has no partitions."""
        if self.children:
            return list(self.children)
        if self.fstype:
            return [Volume(
                name=self.name, path=self.path, type="disk", size=self.size,
                fstype=self.fstype, label=self.label,
                mountpoints=list(self.mountpoints),
                fssize=self.fssize, fsused=self.fsused,
            )]
        return []

    @property
    def all_mountpoints(self) -> List[str]:
        points = list(self.mountpoints)
        for volume in self.walk_volumes():
            points.extend(volume.mountpoints)
        return points

    @property
    def is_mounted(self) -> bool:
        return bool(self.all_mountpoints)

    # -------------------------------------------------------------- display
    @property
    def display_name(self) -> str:
        parts = []
        vendor = self.vendor.strip()
        model = self.model.strip()
        if vendor and not model.lower().startswith(vendor.lower()):
            parts.append(vendor)
        if model:
            parts.append(model)
        if parts:
            return " ".join(parts)
        labels = [v.label for v in self.partitions if v.label]
        if labels:
            return labels[0]
        return f"{human_size(self.size)} disk"

    @property
    def kind_label(self) -> str:
        return KIND_LABELS.get(self.kind, "Disk")

    @property
    def size_text(self) -> str:
        return human_size(self.size)

    @property
    def identity(self) -> str:
        """Identifies a physical device, even if its /dev name is reused."""
        return f"{self.path}|{self.serial}|{self.size}"
