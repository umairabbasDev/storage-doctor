"""Run and parse `lsblk` into Disk objects."""

from __future__ import annotations

import json
import re
import subprocess
from typing import Any, Dict, List, Optional

from .classify import detect_external, detect_kind
from .models import Disk, Volume
from .protection import evaluate_protection

BASE_COLUMNS = [
    "NAME", "PATH", "TYPE", "SIZE", "RO", "RM", "HOTPLUG", "TRAN", "ROTA",
    "MODEL", "VENDOR", "SERIAL", "FSTYPE", "LABEL", "PARTTYPE", "PTTYPE",
    "FSSIZE", "FSUSED",
]

# Virtual devices and eMMC hardware partitions are not useful to show.
_HIDDEN_NAME = re.compile(r"^(loop|ram|zram)\d*|^mmcblk\d+(boot\d+|rpmb)$")


def lsblk_command(legacy: bool = False) -> List[str]:
    """Build the lsblk command line.

    MOUNTPOINTS (all mount points) needs util-linux 2.37+. `legacy=True`
    falls back to MOUNTPOINT for older systems.
    """
    mount_column = "MOUNTPOINT" if legacy else "MOUNTPOINTS"
    return ["lsblk", "-J", "-b", "-o", ",".join(BASE_COLUMNS + [mount_column])]


def load_disks() -> List[Disk]:
    """Run lsblk synchronously (used by the privileged helper)."""
    for legacy in (False, True):
        proc = subprocess.run(
            lsblk_command(legacy), capture_output=True, text=True, timeout=30
        )
        if proc.returncode == 0:
            return parse_lsblk(proc.stdout)
        if legacy or "unknown column" not in proc.stderr.lower():
            raise RuntimeError(proc.stderr.strip() or "lsblk failed")
    return []


def parse_lsblk(text: str) -> List[Disk]:
    """Parse `lsblk -J -b` output. Raises ValueError on malformed input."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Could not read lsblk output: {exc}") from exc

    disks = []
    for node in data.get("blockdevices", []):
        disk = _parse_disk(node)
        if disk is not None:
            disks.append(disk)
    return disks


# --------------------------------------------------------------------- helpers
def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip() in ("1", "true", "True")


def _to_int(value: Any) -> Optional[int]:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _to_str(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _mountpoints(node: Dict[str, Any]) -> List[str]:
    raw = node.get("mountpoints")
    if raw is None:
        raw = [node.get("mountpoint")]
    return [str(p) for p in raw if p]


def _parse_volume(node: Dict[str, Any]) -> Volume:
    name = _to_str(node.get("name"))
    return Volume(
        name=name,
        path=_to_str(node.get("path")) or f"/dev/{name}",
        type=_to_str(node.get("type")),
        size=_to_int(node.get("size")) or 0,
        fstype=_to_str(node.get("fstype")),
        label=_to_str(node.get("label")),
        parttype=_to_str(node.get("parttype")).lower(),
        mountpoints=_mountpoints(node),
        fssize=_to_int(node.get("fssize")),
        fsused=_to_int(node.get("fsused")),
        children=[_parse_volume(c) for c in node.get("children") or []],
    )


def _parse_disk(node: Dict[str, Any]) -> Optional[Disk]:
    name = _to_str(node.get("name"))
    dev_type = _to_str(node.get("type"))
    size = _to_int(node.get("size")) or 0

    if dev_type not in ("disk", "rom") or _HIDDEN_NAME.match(name):
        return None
    if size == 0:  # empty card reader slot or optical drive without media
        return None

    transport = _to_str(node.get("tran")).lower()
    removable = _to_bool(node.get("rm"))
    hotplug = _to_bool(node.get("hotplug"))
    rotational = _to_bool(node.get("rota"))
    external = detect_external(name, transport, removable)

    disk = Disk(
        name=name,
        path=_to_str(node.get("path")) or f"/dev/{name}",
        type=dev_type,
        size=size,
        model=_to_str(node.get("model")),
        vendor=_to_str(node.get("vendor")),
        serial=_to_str(node.get("serial")),
        transport=transport,
        removable=removable,
        hotplug=hotplug,
        rotational=rotational,
        read_only=_to_bool(node.get("ro")),
        pttype=_to_str(node.get("pttype")),
        fstype=_to_str(node.get("fstype")),
        label=_to_str(node.get("label")),
        mountpoints=_mountpoints(node),
        fssize=_to_int(node.get("fssize")),
        fsused=_to_int(node.get("fsused")),
        children=[_parse_volume(c) for c in node.get("children") or []],
        external=external,
    )
    disk.kind = detect_kind(name, dev_type, transport, removable, rotational)
    disk.protection = evaluate_protection(disk)
    return disk
