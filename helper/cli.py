"""Command-line interface of the privileged helper."""

from __future__ import annotations

import argparse
import os
import sys
import threading

from storage import Disk
from storage.filesystems import default_restore_filesystem
from storage.paths import is_valid_device_path

from . import protocol
from .disk_ops import format_disk
from .image_writer import write_image
from .protocol import EXIT_FAILED, EXIT_NEEDS_ROOT, EXIT_OK, EXIT_REFUSED, HelperError
from .system import find_disk, unmount_disk


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="usbdoctor-helper")
    sub = parser.add_subparsers(dest="operation", required=True)

    def add(name: str) -> argparse.ArgumentParser:
        cmd = sub.add_parser(name)
        cmd.add_argument("--device", required=True)
        cmd.add_argument("--expect-size", type=int, required=True)
        cmd.add_argument("--expect-serial", default="")
        return cmd

    add("unmount")
    fmt = add("format")
    fmt.add_argument("--fs", required=True)
    fmt.add_argument("--label", default="")
    add("restore")
    img = add("write-image")
    img.add_argument("--image", required=True)
    return parser


def load_target(args: argparse.Namespace) -> Disk:
    """Find the disk and re-check that it is the one the user chose and allowed."""
    if not is_valid_device_path(args.device):
        raise HelperError(f"Invalid device path: {args.device}", EXIT_REFUSED)
    disk = find_disk(args.device)
    if disk is None:
        raise HelperError(f"{args.device} is no longer connected.", EXIT_REFUSED)
    if disk.size != args.expect_size or disk.serial != args.expect_serial:
        raise HelperError(
            f"A different drive is now at {args.device}. Refresh and try again.",
            EXIT_REFUSED,
        )
    if disk.protection.locked:
        raise HelperError(
            f"{disk.display_name} is protected: " + " ".join(disk.protection.reasons),
            EXIT_REFUSED,
        )
    return disk


def _require_root() -> None:
    if os.geteuid() != 0:
        raise HelperError("Administrator rights are required.", EXIT_NEEDS_ROOT)


def _watch_for_cancel(event: threading.Event) -> None:
    def reader() -> None:
        for line in sys.stdin:
            if line.strip() == "cancel":
                event.set()
                return
        # EOF means the GUI closed; keep going so the drive is not left broken.

    threading.Thread(target=reader, daemon=True).start()


def run_operation(args: argparse.Namespace, cancel: threading.Event) -> str:
    disk = load_target(args)
    op = args.operation

    if op == "unmount":
        if not disk.is_mounted:
            return f"{disk.display_name} is not mounted."
        unmount_disk(disk, as_root=os.geteuid() == 0)
        return f"{disk.display_name} was unmounted. You can unplug it safely."

    _require_root()
    if op == "format":
        return format_disk(disk, args.fs, args.label)
    if op == "restore":
        return format_disk(disk, default_restore_filesystem(disk.size), "USB")
    if op == "write-image":
        return write_image(disk, os.path.abspath(args.image), cancel)
    raise HelperError(f"Unknown operation: {op}")


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    cancel = threading.Event()
    _watch_for_cancel(cancel)
    try:
        message = run_operation(args, cancel)
    except HelperError as exc:
        protocol.result(False, str(exc))
        return exc.code
    except Exception as exc:  # report anything unexpected to the GUI
        protocol.result(False, f"Unexpected error: {exc}")
        return EXIT_FAILED
    protocol.result(True, message)
    return EXIT_OK
