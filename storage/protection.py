"""
Decide which disks USB Doctor is allowed to modify.

Rules, strongest first:
  LOCKED   - the disk holds the running operating system (/, /boot, /home,
             swap, live-boot media ...), has an active encrypted/LVM/RAID
             volume, is write-protected, is an optical drive, or is an
             internal disk (it may hold another OS or personal files).
  CAUTION  - an external disk that looks like it holds an installed OS.
             It can be erased, but only after typing its name.
  NONE     - an ordinary external drive.

These rules run in the GUI *and* again inside the root helper right before
any change, so a stale window can never erase a protected disk.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, List

from .models import Protection, ProtectionLevel

if TYPE_CHECKING:
    from .models import Disk

SYSTEM_MOUNTS = {
    "/", "/boot", "/efi", "/usr", "/var", "/home", "/opt", "/srv", "/root",
    "/tmp", "/nix", "/snap", "[SWAP]",
}
SYSTEM_PREFIXES = ("/boot/", "/usr/", "/var/", "/home/")
LIVE_MEDIA_PREFIXES = (
    "/run/live", "/lib/live", "/run/initramfs", "/cdrom", "/rofs",
    "/run/archiso", "/media/root-ro",
)

STACKED_TYPES = {"crypt", "lvm", "raid0", "raid1", "raid4", "raid5", "raid6",
                 "raid10", "linear", "multipath", "dm", "md"}

# Partition type IDs that indicate an installed operating system.
OS_PARTITION_TYPES = {
    "c12a7328-f81f-11d2-ba4b-00a0c93ec93b": "EFI system partition",
    "0xef": "EFI system partition",
    "e3c9e316-0b5c-4db8-817d-f92df00215ae": "Microsoft reserved partition",
    "de94bba4-06d1-4d40-a16a-bfd50179d6ac": "Windows recovery partition",
    "4f68bce3-e8cd-4db1-96e7-fbcaf984b709": "Linux root partition",
    "0657fd6d-a4ab-43c4-84e5-0933c84b4f4f": "Linux swap partition",
    "0x82": "Linux swap partition",
    "48465300-0000-11aa-aa11-00306543ecac": "macOS partition",
    "7c3457ef-0000-11aa-aa11-00306543ecac": "macOS APFS partition",
}
OS_FILESYSTEMS = {
    "swap": "Linux swap",
    "crypto_LUKS": "encrypted (LUKS) volume",
    "LVM2_member": "LVM volume",
    "linux_raid_member": "RAID member",
}


def is_system_mount(mountpoint: str) -> bool:
    if mountpoint in SYSTEM_MOUNTS:
        return True
    return mountpoint.startswith(SYSTEM_PREFIXES + LIVE_MEDIA_PREFIXES)


def evaluate_protection(disk: "Disk") -> Protection:
    locked: List[str] = []

    system_mounts = sorted({m for m in disk.all_mountpoints if is_system_mount(m)})
    if system_mounts:
        shown = ", ".join("swap" if m == "[SWAP]" else m for m in system_mounts[:4])
        locked.append(f"Holds the running operating system (in use at {shown}).")

    stacked = [v.name for v in disk.walk_volumes() if v.type in STACKED_TYPES]
    if stacked:
        locked.append(
            f"Has an active encrypted, LVM or RAID volume ({', '.join(stacked[:3])}). "
            "Close it before changing this disk."
        )

    if disk.read_only:
        locked.append("The disk is write-protected.")

    if disk.type == "rom":
        locked.append("Optical drives cannot be modified.")
    elif not disk.external:
        locked.append(
            "Internal disk. It may contain an operating system or personal "
            "files, so it is protected."
        )

    if locked:
        return Protection(ProtectionLevel.LOCKED, locked, system=bool(system_mounts))

    caution = _os_signatures(disk)
    if caution:
        return Protection(
            ProtectionLevel.CAUTION,
            [f"Looks like it contains an installed system ({', '.join(caution)})."],
        )
    return Protection()


def _os_signatures(disk: "Disk") -> List[str]:
    # A drive written from an installer ISO is meant to be re-used, so an
    # ISO9660 signature means "flashed USB stick", not "installed system".
    volumes = list(disk.walk_volumes())
    if disk.fstype == "iso9660" or any(v.fstype == "iso9660" for v in volumes):
        return []

    found = []
    for volume in volumes:
        label = OS_PARTITION_TYPES.get(volume.parttype) or OS_FILESYSTEMS.get(volume.fstype)
        if label and label not in found:
            found.append(label)
    return found
