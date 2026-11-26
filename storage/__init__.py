"""
Storage discovery and safety rules for USB Doctor PRO.

This package is plain Python with no Qt dependency, so the same code is used
by the GUI (as the normal user) and by the privileged helper (as root). That
guarantees the helper applies exactly the protection rules the GUI shows.
"""

from .models import Disk, DiskKind, Protection, ProtectionLevel, Volume
from .lsblk import load_disks, lsblk_command, parse_lsblk

__all__ = [
    "Disk",
    "DiskKind",
    "Protection",
    "ProtectionLevel",
    "Volume",
    "load_disks",
    "lsblk_command",
    "parse_lsblk",
]
