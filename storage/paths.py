"""Device-path helpers."""

from __future__ import annotations

import os
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import Disk

_DEVICE_PATH = re.compile(r"^/dev/[A-Za-z0-9][A-Za-z0-9_.-]*$")


def is_valid_device_path(path: str) -> bool:
    return bool(_DEVICE_PATH.match(path))


def partition_path(disk_path: str, number: int) -> str:
    """/dev/sdb -> /dev/sdb1, /dev/nvme0n1 -> /dev/nvme0n1p1, mmcblk0 -> mmcblk0p1."""
    separator = "p" if disk_path[-1].isdigit() else ""
    return f"{disk_path}{separator}{number}"


def file_is_on_disk(file_path: str, disk: "Disk") -> bool:
    """True if `file_path` is stored on one of the disk's filesystems."""
    try:
        file_dev = os.stat(file_path).st_dev
    except OSError:
        return False
    paths = [disk.path] + [v.path for v in disk.walk_volumes()]
    for path in paths:
        try:
            if os.stat(path).st_rdev == file_dev:
                return True
        except OSError:
            continue
    return False
