"""Builders for fake lsblk output."""

import json


def part(name, fstype="", mounts=None, parttype="", label="", children=None, type_="part"):
    return {
        "name": name, "path": f"/dev/{name}", "type": type_, "size": 1_000_000_000,
        "fstype": fstype or None, "label": label or None, "parttype": parttype or None,
        "mountpoints": mounts or [None], "children": children or [],
    }


def disk(name, tran="usb", rm=True, size=16_000_000_000, children=None, ro=False,
         type_="disk", serial="SER", model="Model", fstype=None, rota=False):
    return {
        "name": name, "path": f"/dev/{name}", "type": type_, "size": size, "ro": ro,
        "rm": rm, "hotplug": rm, "tran": tran, "rota": rota, "model": model, "vendor": "",
        "serial": serial, "fstype": fstype, "mountpoints": [None],
        "children": children or [],
    }


def lsblk_json(*disks):
    return json.dumps({"blockdevices": list(disks)})
