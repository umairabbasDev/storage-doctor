"""
Render the README screenshots with demo drives (no real devices are touched).

    QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 python3 docs/make_screenshots.py light
    QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 python3 docs/make_screenshots.py dark
"""
import json, os, sys, tempfile
# A throwaway home keeps the demo run out of your real log and settings.
os.environ["HOME"] = tempfile.mkdtemp(prefix="usbdoctor-shots-")
os.environ["XDG_CONFIG_HOME"] = os.path.join(os.environ["HOME"], ".config")
theme = sys.argv[1] if len(sys.argv) > 1 else "light"
os.environ["USBDOCTOR_THEME"] = theme
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP)
OUT = os.path.join(APP, "docs", "screenshots")
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication
from core import setup_logging, OperationRunner
from core.operations import write_image_spec
from ui import MainWindow, ThemeManager
from ui.dialogs import FormatDialog, OperationDialog
from storage import parse_lsblk

def part(name, size, fstype=None, label=None, mounts=None, parttype=None, fssize=None, fsused=None):
    return {"name": name, "path": f"/dev/{name}", "type": "part", "size": size, "fstype": fstype,
            "label": label, "parttype": parttype, "mountpoints": mounts or [None],
            "fssize": fssize, "fsused": fsused}
def disk(name, size, tran, rm, vendor, model, serial, children, rota=False):
    return {"name": name, "path": f"/dev/{name}", "type": "disk", "size": size, "ro": False, "rm": rm,
            "hotplug": rm, "tran": tran, "rota": rota, "vendor": vendor, "model": model,
            "serial": serial, "mountpoints": [None], "children": children}
EFI = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
sandisk = disk("sdb", 30_752_000_000, "usb", True, "SanDisk", "Ultra Fit", "4C530001", [
    part("sdb1", 30_750_000_000, "exfat", "BACKUP", ["/media/user/BACKUP"], "0x7", 30_740_000_000, 12_400_000_000)])
kingston = disk("sdc", 15_500_000_000, "usb", True, "Kingston", "DataTraveler 3.0", "60A44C41", [
    part("sdc1", 6_100_000_000, "iso9660", "Ubuntu 24.04 LTS amd64", parttype="0x0"),
    part("sdc2", 5_200_000, "vfat", "ESP", parttype="0xef")])
t7 = disk("sdd", 500_107_862_016, "usb", False, "Samsung", "Portable SSD T7", "S5SXNG0R", [
    part("sdd1", 104_857_600, "vfat", None, parttype=EFI),
    part("sdd2", 16_777_216, None, None, parttype="e3c9e316-0b5c-4db8-817d-f92df00215ae"),
    part("sdd3", 499_000_000_000, "ntfs", "Windows", parttype="ebd0a0a2-b9e5-4433-87c0-68b6b72699c7")])
nvme = disk("nvme0n1", 1_000_204_886_016, "nvme", False, "", "Samsung SSD 980 PRO 1TB", "S5GXNF0T", [
    part("nvme0n1p1", 536_870_912, "vfat", None, ["/boot/efi"], EFI, 535_000_000, 6_000_000),
    part("nvme0n1p2", 999_600_000_000, "ext4", None, ["/"], "0fc63daf-8483-4772-8e79-3d69d8477de4", 983_000_000_000, 241_000_000_000)])
hdd = disk("sda", 2_000_398_934_016, "sata", False, "", "WDC WD20EZAZ", "WD-WX12", [
    part("sda1", 2_000_397_000_000, "ext4", "data", ["/mnt/data"], None, 1_968_000_000_000, 1_120_000_000_000)], rota=True)

ALL = parse_lsblk(json.dumps({"blockdevices": [nvme, hdd, sandisk, kingston, t7]}))
INTERNAL_ONLY = parse_lsblk(json.dumps({"blockdevices": [nvme, hdd]}))
by_name = {d.name: d for d in ALL}

app = QApplication([])
bridge = setup_logging(); ThemeManager(app).apply()
w = MainWindow(bridge)
w.scanner.devices_changed.disconnect()
w.scanner.scan = lambda: None
w.resize(1180, 720); w.show()

steps, t = [], [300]
def at(delay, fn): t[0] += delay; steps.append((t[0], fn))
def select(name):
    w.device_list.selected_id = by_name[name].identity; w.device_list._apply_selection()
def save(widget, name): widget.grab().save(os.path.join(OUT, name)); print("saved", name)

if theme == "light":
    at(0, lambda: w._on_devices(INTERNAL_ONLY))
    at(900, lambda: save(w, "waiting.png"))
    def show_all():
        w._first_scan = True  # no "connected" toasts in the screenshots
        w._on_devices(ALL)
    at(100, show_all)
    at(100, lambda: select("sdb"))
    at(900, lambda: save(w, "main-light.png"))
    at(100, lambda: select("nvme0n1"))
    at(900, lambda: save(w, "protected.png"))
    def fmt():
        d = FormatDialog(w, by_name["sdb"]); d.show()
        QTimer.singleShot(500, lambda: (save(d, "format-dialog.png"), d.close()))
    at(100, fmt)
    at(900, lambda: (w.resize(470, 860), select("sdb")))
    at(900, lambda: save(w, "narrow.png"))
else:
    at(0, lambda: w._on_devices(ALL))
    at(100, lambda: select("sdb"))
    at(900, lambda: save(w, "main-dark.png"))
    at(100, lambda: select("sdd"))
    at(900, lambda: save(w, "caution.png"))
    def op():
        r = OperationRunner(write_image_spec(by_name["sdc"], "/tmp/ubuntu-24.04-desktop-amd64.iso"))
        d = OperationDialog(w, r); d.show()
        r.stage.emit("Writing ubuntu-24.04-desktop-amd64.iso")
        r.progress.emit(58, "3.6 GB of 6.1 GB · 24.8 MB/s · about 1 min 40 s left")
        QTimer.singleShot(700, lambda: (save(d, "write-progress.png"), d.hide()))
    at(100, op)
at(1200, app.quit)
for when, fn in steps: QTimer.singleShot(when, fn)
app.exec()
