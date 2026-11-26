"""Descriptions of the operations the helper can run."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from storage import Disk
from storage.filesystems import FILESYSTEMS, default_restore_filesystem


@dataclass
class OperationSpec:
    op: str
    title: str
    disk: Disk
    args: List[str] = field(default_factory=list)
    cancellable: bool = False
    # Try without root first (e.g. udisks can unmount without a password).
    try_unprivileged: bool = False
    destructive: bool = True

    def helper_args(self) -> List[str]:
        return [
            self.op,
            "--device", self.disk.path,
            "--expect-size", str(self.disk.size),
            "--expect-serial", self.disk.serial,
            *self.args,
        ]


def unmount_spec(disk: Disk) -> OperationSpec:
    return OperationSpec("unmount", f"Unmounting {disk.display_name}", disk,
                         try_unprivileged=True, destructive=False)


def format_spec(disk: Disk, fs_key: str, label: str) -> OperationSpec:
    title = FILESYSTEMS[fs_key].title
    return OperationSpec("format", f"Formatting {disk.display_name} as {title}", disk,
                         ["--fs", fs_key, "--label", label])


def restore_spec(disk: Disk) -> OperationSpec:
    title = FILESYSTEMS[default_restore_filesystem(disk.size)].title
    return OperationSpec("restore", f"Restoring {disk.display_name} ({title})", disk)


def write_image_spec(disk: Disk, image_path: str) -> OperationSpec:
    return OperationSpec("write-image", f"Creating bootable drive on {disk.display_name}",
                         disk, ["--image", image_path], cancellable=True)
