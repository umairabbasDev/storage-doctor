import json
import unittest

from storage import DiskKind, parse_lsblk

from .fixtures import disk, lsblk_json, part


class ParseLsblkTest(unittest.TestCase):
    def test_lists_every_kind_of_disk(self):
        disks = parse_lsblk(lsblk_json(
            disk("nvme0n1", tran="nvme", rm=False),
            disk("sda", tran="sata", rm=False, rota=True),
            disk("sdb", tran="usb", rm=True),
            disk("sdc", tran="usb", rm=False),
        ))
        kinds = {d.name: d.kind for d in disks}
        self.assertEqual(kinds, {
            "nvme0n1": DiskKind.NVME, "sda": DiskKind.HDD,
            "sdb": DiskKind.USB_FLASH, "sdc": DiskKind.USB_DRIVE,
        })
        self.assertEqual([d.external for d in disks], [False, False, True, True])

    def test_hides_virtual_and_empty_devices(self):
        disks = parse_lsblk(lsblk_json(
            disk("loop0", type_="loop"), disk("zram0", tran=""),
            disk("sdd", size=0), disk("mmcblk0boot0", tran=""),
            disk("sdb"),
        ))
        self.assertEqual([d.name for d in disks], ["sdb"])

    def test_reads_partition_mounts_and_usage(self):
        stick = disk("sdb", children=[part("sdb1", "exfat", ["/media/u/STICK"], label="STICK")])
        stick["children"][0].update(fssize=1000, fsused=250)
        d = parse_lsblk(lsblk_json(stick))[0]
        self.assertTrue(d.is_mounted)
        self.assertEqual(d.partitions[0].label, "STICK")
        self.assertAlmostEqual(d.partitions[0].usage_fraction, 0.25)

    def test_old_util_linux_format(self):
        """Older lsblk: strings instead of booleans/ints and MOUNTPOINT."""
        node = {"name": "sdb", "type": "disk", "size": "8000000000", "rm": "1",
                "ro": "0", "tran": "usb", "mountpoint": None,
                "children": [{"name": "sdb1", "type": "part", "size": "7999000000",
                              "fstype": "vfat", "mountpoint": "/media/x"}]}
        d = parse_lsblk(json.dumps({"blockdevices": [node]}))[0]
        self.assertEqual(d.path, "/dev/sdb")
        self.assertEqual(d.size, 8_000_000_000)
        self.assertTrue(d.removable and d.external)
        self.assertEqual(d.partitions[0].mountpoints, ["/media/x"])

    def test_unpartitioned_filesystem_is_shown_as_a_volume(self):
        d = parse_lsblk(lsblk_json(disk("sdb", fstype="vfat")))[0]
        self.assertEqual(len(d.partitions), 1)
        self.assertEqual(d.partitions[0].fstype, "vfat")

    def test_bad_json_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse_lsblk("{not json")


if __name__ == "__main__":
    unittest.main()
