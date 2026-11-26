"""Work out what kind of disk something is and whether it is external."""

from __future__ import annotations

import os
from typing import Optional

from .models import DiskKind

SYSFS_BLOCK = "/sys/block"

# Buses that only ever carry external, user-pluggable storage.
EXTERNAL_TRANSPORTS = {"usb", "ieee1394"}
# Buses used for built-in disks. Some BIOSes mark internal SATA ports as
# hot-pluggable, so the HOTPLUG flag is deliberately NOT trusted for these.
INTERNAL_TRANSPORTS = {"sata", "ata", "nvme", "sas", "spi", "fc", "iscsi"}


def read_sysfs(name: str, relative: str) -> Optional[str]:
    try:
        with open(os.path.join(SYSFS_BLOCK, name, relative), "r") as handle:
            return handle.read().strip()
    except OSError:
        return None


def is_sd_card(name: str) -> bool:
    """mmcblk devices are SD cards ("SD") or soldered eMMC ("MMC")."""
    return name.startswith("mmcblk") and read_sysfs(name, "device/type") == "SD"


def detect_external(name: str, transport: str, removable: bool) -> bool:
    if transport in EXTERNAL_TRANSPORTS:
        return True
    if name.startswith("mmcblk"):
        return is_sd_card(name)
    if transport in INTERNAL_TRANSPORTS:
        return False
    # Unknown bus: only trust the kernel's removable-media flag.
    return removable


def detect_kind(name: str, dev_type: str, transport: str,
                removable: bool, rotational: bool) -> DiskKind:
    if dev_type == "rom":
        return DiskKind.OPTICAL
    if name.startswith("mmcblk"):
        return DiskKind.SD_CARD if is_sd_card(name) else DiskKind.SSD
    if transport == "usb":
        return DiskKind.USB_FLASH if removable else DiskKind.USB_DRIVE
    if transport == "nvme" or name.startswith("nvme"):
        return DiskKind.NVME
    return DiskKind.HDD if rotational else DiskKind.SSD
