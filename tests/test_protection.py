import os
import tempfile
import unittest

from storage import ProtectionLevel, classify, parse_lsblk

from .fixtures import disk, lsblk_json, part

LOCKED = ProtectionLevel.LOCKED
CAUTION = ProtectionLevel.CAUTION
NONE = ProtectionLevel.NONE


def level(node):
    return parse_lsblk(lsblk_json(node))[0].protection.level


class ProtectionTest(unittest.TestCase):
    def test_plain_usb_stick_is_allowed(self):
        self.assertEqual(level(disk("sdb", children=[part("sdb1", "vfat", ["/media/u/X"])])), NONE)

    def test_internal_disks_are_locked_even_without_mounts(self):
        self.assertEqual(level(disk("sda", tran="sata", rm=False)), LOCKED)
        self.assertEqual(level(disk("nvme0n1", tran="nvme", rm=False)), LOCKED)

    def test_only_disks_running_the_os_are_marked_system(self):
        data = parse_lsblk(lsblk_json(disk("sda", tran="sata", rm=False, children=[
            part("sda1", "ext4", ["/mnt/data"])])))[0].protection
        root = parse_lsblk(lsblk_json(disk("nvme0n1", tran="nvme", rm=False, children=[
            part("nvme0n1p1", "ext4", ["/"])])))[0].protection
        self.assertTrue(data.locked)
        self.assertFalse(data.system)
        self.assertTrue(root.system)

    def test_hotplug_flag_on_internal_sata_is_not_trusted(self):
        self.assertEqual(level(disk("sda", tran="sata", rm=True)), LOCKED)

    def test_running_system_on_usb_is_locked(self):
        for mount in ("/", "/boot/efi", "/home", "[SWAP]", "/run/live/medium"):
            with self.subTest(mount=mount):
                node = disk("sdb", children=[part("sdb1", "ext4", [mount])])
                self.assertEqual(level(node), LOCKED)

    def test_root_inside_luks_and_lvm_is_found(self):
        lv = part("vg-root", "ext4", ["/"], type_="lvm")
        crypt = part("luks-1", "LVM2_member", type_="crypt", children=[lv])
        node = disk("sdb", children=[part("sdb1", "crypto_LUKS", children=[crypt])])
        self.assertEqual(level(node), LOCKED)

    def test_open_encrypted_volume_is_locked(self):
        crypt = part("luks-2", "ext4", ["/media/u/secret"], type_="crypt")
        node = disk("sdb", children=[part("sdb1", "crypto_LUKS", children=[crypt])])
        self.assertEqual(level(node), LOCKED)

    def test_write_protected_and_optical_are_locked(self):
        self.assertEqual(level(disk("sdb", ro=True)), LOCKED)
        self.assertEqual(level(disk("sr0", type_="rom", tran="sata")), LOCKED)

    def test_external_disk_with_installed_os_needs_caution(self):
        efi = part("sdb1", "vfat", parttype="c12a7328-f81f-11d2-ba4b-00a0c93ec93b")
        node = disk("sdb", rm=False, children=[efi, part("sdb2", "ext4")])
        self.assertEqual(level(node), CAUTION)

    def test_flashed_installer_iso_is_not_caution(self):
        node = disk("sdb", fstype="iso9660", children=[
            part("sdb1", "iso9660"), part("sdb2", "vfat", parttype="0xef")])
        self.assertEqual(level(node), NONE)

    def test_sd_card_vs_emmc_uses_sysfs(self):
        with tempfile.TemporaryDirectory() as sysfs:
            for name, kind in (("mmcblk0", "MMC"), ("mmcblk1", "SD")):
                os.makedirs(os.path.join(sysfs, name, "device"))
                with open(os.path.join(sysfs, name, "device", "type"), "w") as fh:
                    fh.write(kind + "\n")
            original = classify.SYSFS_BLOCK
            classify.SYSFS_BLOCK = sysfs
            try:
                self.assertEqual(level(disk("mmcblk0", tran="", rm=False)), LOCKED)
                self.assertEqual(level(disk("mmcblk1", tran="", rm=False)), NONE)
            finally:
                classify.SYSFS_BLOCK = original


if __name__ == "__main__":
    unittest.main()
