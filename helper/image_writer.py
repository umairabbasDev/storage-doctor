"""Write a disk image (ISO) to a drive, with progress and cancellation."""

from __future__ import annotations

import os
import threading
import time

from storage import Disk
from storage.paths import file_is_on_disk
from storage.units import MiB, human_size

from . import protocol
from .protocol import EXIT_CANCELLED, HelperError
from .system import open_exclusive, reload_partitions, unmount_disk

CHUNK = 4 * MiB
# Flush regularly so progress reflects data really on the drive, instead of
# racing to 100% and then waiting minutes for the final sync.
SYNC_EVERY = 64 * MiB
REPORT_INTERVAL = 0.4


def write_image(disk: Disk, image_path: str, cancel: threading.Event) -> str:
    if not os.path.isfile(image_path):
        raise HelperError(f"Image file not found: {image_path}")
    size = os.path.getsize(image_path)
    if size == 0:
        raise HelperError("The image file is empty.")
    if size > disk.size:
        raise HelperError(
            f"The image ({human_size(size)}) is larger than the drive ({human_size(disk.size)})."
        )
    if file_is_on_disk(image_path, disk):
        raise HelperError("The image file is stored on the drive you want to overwrite.")

    protocol.stage("Unmounting the drive", 0)
    unmount_disk(disk, as_root=True)

    protocol.stage(f"Writing {os.path.basename(image_path)}", 0)
    fd = open_exclusive(disk.path)
    try:
        _copy(image_path, fd, size, cancel)
        protocol.stage("Saving remaining data to the drive", 99)
        os.fsync(fd)
    finally:
        os.close(fd)

    reload_partitions(disk.path)
    return f"Bootable drive created on {disk.display_name}."


def _copy(image_path: str, fd: int, size: int, cancel: threading.Event) -> None:
    buffer = bytearray(CHUNK)
    view = memoryview(buffer)
    written = unsynced = 0
    started = last_report = time.monotonic()

    with open(image_path, "rb", buffering=0) as source:
        while True:
            if cancel.is_set():
                raise HelperError(
                    "Cancelled. The drive is incomplete; format it before using it again.",
                    EXIT_CANCELLED,
                )
            count = source.readinto(buffer)
            if not count:
                break
            _write_all(fd, view[:count])
            written += count
            unsynced += count
            if unsynced >= SYNC_EVERY:
                os.fdatasync(fd)
                unsynced = 0

            now = time.monotonic()
            if now - last_report >= REPORT_INTERVAL:
                last_report = now
                speed = written / max(now - started, 0.001)
                remaining = (size - written) / speed if speed else 0
                protocol.progress(
                    min(99, written * 100 // size),
                    f"{human_size(written)} of {human_size(size)} · "
                    f"{human_size(int(speed))}/s · {_eta(remaining)} left",
                )


def _write_all(fd: int, data: memoryview) -> None:
    while data:
        count = os.write(fd, data)
        data = data[count:]


def _eta(seconds: float) -> str:
    seconds = int(seconds)
    if seconds >= 3600:
        return f"{seconds // 3600} h {seconds % 3600 // 60} min"
    if seconds >= 60:
        return f"{seconds // 60} min {seconds % 60} s"
    return f"{seconds} s"
