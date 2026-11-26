"""Low-level helpers: running tools, waiting for udev, unmounting."""

from __future__ import annotations

import errno
import os
import subprocess
import time
from typing import List, Optional

from storage import Disk, load_disks
from storage.filesystems import find_tool

from . import protocol
from .protocol import HelperError


def run(cmd: List[str], check: bool = True,
        timeout: Optional[float] = 600) -> subprocess.CompletedProcess:
    tool = find_tool(cmd[0]) or cmd[0]
    cmd = [tool] + cmd[1:]
    protocol.log("$ " + " ".join(cmd), "debug")
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        raise HelperError(f"Required tool not found: {cmd[0]}")
    except subprocess.TimeoutExpired:
        raise HelperError(f"{os.path.basename(cmd[0])} did not finish in time.")
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip().splitlines()
        reason = detail[-1] if detail else f"exit code {proc.returncode}"
        raise HelperError(f"{os.path.basename(cmd[0])} failed: {reason}")
    return proc


def require_tool(name: str, package: str) -> str:
    path = find_tool(name)
    if not path:
        raise HelperError(f"'{name}' is not installed. Install the '{package}' package.")
    return path


def settle() -> None:
    run(["udevadm", "settle", "--timeout=10"], check=False, timeout=15)


def reload_partitions(disk_path: str) -> None:
    if run(["partprobe", disk_path], check=False, timeout=30).returncode != 0:
        run(["blockdev", "--rereadpt", disk_path], check=False, timeout=30)
    settle()


def wait_for_node(path: str, timeout: float = 15.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if os.path.exists(path):
            return
        time.sleep(0.25)
    raise HelperError(f"{path} did not appear after partitioning.")


def find_disk(path: str) -> Optional[Disk]:
    for disk in load_disks():
        if disk.path == path:
            return disk
    return None


def unmount_disk(disk: Disk, as_root: bool) -> List[str]:
    """Unmount every filesystem on the disk. Returns what was unmounted."""
    unmounted = []
    # Deepest volumes first, so stacked mounts come off in the right order.
    volumes = [v for v in reversed(list(disk.walk_volumes())) if v.mountpoints]
    targets = [(v.path, v.mountpoints) for v in volumes]
    if disk.mountpoints:
        targets.append((disk.path, disk.mountpoints))

    for device, mountpoints in targets:
        if as_root:
            for mountpoint in mountpoints:
                proc = run(["umount", mountpoint], check=False)
                if proc.returncode != 0:
                    raise HelperError(
                        f"Could not unmount {mountpoint}. Close any files or "
                        f"windows using it and try again. ({proc.stderr.strip()})"
                    )
        else:
            proc = run(["udisksctl", "unmount", "-b", device,
                        "--no-user-interaction"], check=False)
            if proc.returncode != 0:
                raise HelperError("Administrator rights needed to unmount.",
                                  protocol.EXIT_NEEDS_ROOT)
        unmounted.append(device)
        protocol.log(f"Unmounted {device}")
    return unmounted


def open_exclusive(path: str) -> int:
    """Open a block device for writing, failing if anything is using it."""
    try:
        return os.open(path, os.O_WRONLY | os.O_EXCL | getattr(os, "O_CLOEXEC", 0))
    except OSError as exc:
        if exc.errno == errno.EBUSY:
            raise HelperError(f"{path} is busy. Another program is using it.")
        raise HelperError(f"Cannot open {path}: {exc.strerror}")


def invoking_user() -> Optional[tuple]:
    """The (uid, gid) of the desktop user who started pkexec."""
    uid = os.environ.get("PKEXEC_UID")
    if not uid:
        return None
    try:
        import pwd
        entry = pwd.getpwuid(int(uid))
        return entry.pw_uid, entry.pw_gid
    except (KeyError, ValueError):
        return None
