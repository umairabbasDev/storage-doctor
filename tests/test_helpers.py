import unittest

from helper.cli import main as helper_main
from storage.filesystems import FILESYSTEMS, mkfs_command, sanitize_label
from storage.paths import is_valid_device_path, partition_path


class PathTest(unittest.TestCase):
    def test_partition_names(self):
        self.assertEqual(partition_path("/dev/sdb", 1), "/dev/sdb1")
        self.assertEqual(partition_path("/dev/nvme0n1", 1), "/dev/nvme0n1p1")
        self.assertEqual(partition_path("/dev/mmcblk0", 2), "/dev/mmcblk0p2")

    def test_device_path_validation(self):
        self.assertTrue(is_valid_device_path("/dev/sdb"))
        for bad in ("/dev/sdb;rm -rf /", "/dev/../etc/passwd", "sdb", "/dev/sd b"):
            self.assertFalse(is_valid_device_path(bad), bad)


class FilesystemTest(unittest.TestCase):
    def test_fat_labels_are_uppercased_and_trimmed(self):
        self.assertEqual(sanitize_label(FILESYSTEMS["fat32"], "my.stick:2024 long"), "MY_STICK_20")

    def test_mkfs_commands(self):
        cmd = mkfs_command(FILESYSTEMS["exfat"], "/dev/sdb1", "Data")
        self.assertEqual(cmd[1:], ["-L", "Data", "/dev/sdb1"])
        cmd = mkfs_command(FILESYSTEMS["ext4"], "/dev/sdb1", "Data", (1000, 1000))
        self.assertIn("root_owner=1000:1000", cmd)
        cmd = mkfs_command(FILESYSTEMS["fat32"], "/dev/sdb1", "")
        self.assertEqual(cmd[1:], ["-F", "32", "-I", "/dev/sdb1"])


class HelperRefusalTest(unittest.TestCase):
    def test_refuses_invalid_and_missing_devices(self):
        self.assertEqual(helper_main(["unmount", "--device", "/dev/x;y", "--expect-size", "1"]), 2)
        self.assertEqual(helper_main(["format", "--device", "/dev/sdzz", "--expect-size", "1",
                                      "--fs", "exfat"]), 2)


if __name__ == "__main__":
    unittest.main()
