"""Erase, partition and format a whole disk."""

from __future__ import annotations

import os

from storage import Disk
from storage.filesystems import FILESYSTEMS, mkfs_command
from storage.paths import partition_path
from storage.units import MiB, TiB, human_size

from . import protocol
from .protocol import HelperError
from .system import (find_disk, invoking_user, open_exclusive, reload_partitions,
                     require_tool, run, settle, unmount_disk, wait_for_node)

_WIPE_HEAD = 4 * MiB   # old partition tables and filesystem headers
_WIPE_TAIL = 1 * MiB   # backup GPT, which causes "wrong capacity" problems


def format_disk(disk: Disk, fs_key: str, label: str) -> str:
    """Replace everything on `disk` with one partition. Returns a summary."""
    spec = FILESYSTEMS.get(fs_key)
    if spec is None:
        raise HelperError(f"Unsupported filesystem: {fs_key}")
    require_tool(spec.tool, spec.package)
    require_tool("parted", "parted")
    require_tool("wipefs", "util-linux")

    protocol.stage("Unmounting the drive", 5)
    unmount_disk(disk, as_root=True)

    protocol.stage("Erasing the old partition table", 15)
    _wipe(disk)

    table = "gpt" if disk.size > 2 * TiB else "msdos"
    protocol.stage(f"Creating a new {'GPT' if table == 'gpt' else 'MBR'} partition table", 30)
    run(["parted", "-s", disk.path, "mklabel", table])

    protocol.stage("Creating the partition", 42)
    run(["parted", "-s", "-a", "optimal", disk.path,
         "mkpart", "primary", spec.parted_type, "1MiB", "100%"])

    protocol.stage("Waiting for the system to detect the partition", 52)
    reload_partitions(disk.path)
    part = partition_path(disk.path, 1)
    wait_for_node(part)
    _release_automount(disk.path)
    run(["wipefs", "-a", part])

    protocol.stage(f"Creating the {spec.title} filesystem", 62)
    run(mkfs_command(spec, part, label, invoking_user()), timeout=None)

    protocol.stage("Saving changes to the drive", 92)
    os.sync()
    settle()
    return f"{disk.display_name} is ready: {spec.title}, {human_size(disk.size)}."


def _wipe(disk: Disk) -> None:
    for volume in disk.walk_volumes():
        if volume.type == "part" and os.path.exists(volume.path):
            run(["wipefs", "-a", volume.path], check=False)
    run(["wipefs", "-a", disk.path])

    fd = open_exclusive(disk.path)
    try:
        zeros = bytes(MiB)
        for offset, length in ((0, _WIPE_HEAD), (max(0, disk.size - _WIPE_TAIL), _WIPE_TAIL)):
            os.lseek(fd, offset, os.SEEK_SET)
            remaining = min(length, disk.size - offset)
            while remaining > 0:
                remaining -= os.write(fd, zeros[: min(len(zeros), remaining)])
        os.fsync(fd)
    finally:
        os.close(fd)
    reload_partitions(disk.path)


def _release_automount(disk_path: str) -> None:
    """The desktop may auto-mount the new partition; take it back."""
    settle()
    current = find_disk(disk_path)
    if current and current.is_mounted:
        unmount_disk(current, as_root=True)
