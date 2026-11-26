"""Supported filesystems, their tools and their volume-label rules."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .units import GiB

# Admin tools live in sbin, which is not always on a normal user's PATH.
_EXTRA_PATHS = ("/usr/sbin", "/sbin", "/usr/bin", "/bin")


@dataclass(frozen=True)
class FilesystemSpec:
    key: str
    title: str
    description: str
    tool: str
    package: str
    parted_type: str   # partition type hint for parted
    max_label: int
    uppercase_label: bool = False


FILESYSTEMS = {
    "exfat": FilesystemSpec(
        "exfat", "exFAT", "Best for USB drives. Works on Windows, macOS and Linux, "
        "and allows files over 4 GB.", "mkfs.exfat", "exfatprogs", "ntfs", 15),
    "fat32": FilesystemSpec(
        "fat32", "FAT32", "Works with almost every device (TVs, cars, cameras). "
        "Files must be under 4 GB.", "mkfs.vfat", "dosfstools", "fat32", 11, True),
    "ntfs": FilesystemSpec(
        "ntfs", "NTFS", "Best for drives used mostly with Windows.",
        "mkfs.ntfs", "ntfs-3g", "ntfs", 32),
    "ext4": FilesystemSpec(
        "ext4", "ext4", "Linux only. Keeps Linux file permissions.",
        "mkfs.ext4", "e2fsprogs", "ext4", 16),
}

_FAT_INVALID = set('"*+,./:;<=>?[\\]|')


def find_tool(name: str) -> Optional[str]:
    found = shutil.which(name)
    if found:
        return found
    for directory in _EXTRA_PATHS:
        candidate = os.path.join(directory, name)
        if os.access(candidate, os.X_OK):
            return candidate
    return None


def sanitize_label(spec: FilesystemSpec, label: str) -> str:
    label = label.strip()
    if spec.uppercase_label:
        label = "".join("_" if c in _FAT_INVALID else c for c in label.upper())
    encoded = label.encode("utf-8")[: spec.max_label]
    return encoded.decode("utf-8", errors="ignore").strip()


def default_restore_filesystem(size: int) -> str:
    """FAT32 for small sticks (widest support), exFAT for larger drives."""
    return "fat32" if size <= 32 * GiB else "exfat"


def mkfs_command(spec: FilesystemSpec, device: str, label: str,
                 owner: Optional[Tuple[int, int]] = None) -> List[str]:
    tool = find_tool(spec.tool) or spec.tool
    label = sanitize_label(spec, label)
    if spec.key == "fat32":
        cmd = [tool, "-F", "32", "-I"]
        if label:
            cmd += ["-n", label]
    elif spec.key == "exfat":
        cmd = [tool]
        if label:
            cmd += ["-L", label]
    elif spec.key == "ntfs":
        cmd = [tool, "-f"]
        if label:
            cmd += ["-L", label]
    elif spec.key == "ext4":
        cmd = [tool, "-F"]
        if label:
            cmd += ["-L", label]
        if owner:
            # Without this the new drive's root folder belongs to root and
            # the user cannot write to it.
            cmd += ["-E", f"root_owner={owner[0]}:{owner[1]}"]
    else:
        raise ValueError(f"Unsupported filesystem: {spec.key}")
    return cmd + [device]
