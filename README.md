<div align="center">

<img src="icon.png" width="96" alt="USB Doctor icon">

# USB Doctor PRO

**Format, repair and flash USB drives and SD cards on Linux, without any risk to the disks your system runs on.**

![Platform: Linux](https://img.shields.io/badge/platform-Linux-informational)
![Python 3](https://img.shields.io/badge/python-3-blue)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41cd52)
![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-green)

<img src="docs/screenshots/main-light.png" width="860" alt="USB Doctor main window showing a selected USB drive with its actions and partitions">

</div>

---

## Contents

- [Why USB Doctor?](#why-usb-doctor)
- [Features](#features)
- [How your disks are protected](#how-your-disks-are-protected)
- [Screenshots](#screenshots)
- [Installation](#installation)
- [Usage](#usage)
- [System tray](#system-tray)
- [Troubleshooting](#troubleshooting)
- [How it works](#how-it-works)
- [Development](#development)
- [License](#license)

## Why USB Doctor?

Linux tools that erase a drive (`dd`, `mkfs`, `parted`) don't stop you from picking the wrong disk. One wrong letter, `/dev/sda` instead of `/dev/sdb`, and the operating system is gone.

USB Doctor puts those tasks in a simple window and refuses to touch any disk that holds your system or might hold your files. It also fixes common USB problems: a stick that shows the wrong size after you flashed an ISO to it, a drive with a broken partition table, or a drive Windows can't read.

## Features

| | |
| --- | --- |
| 🔍 **Sees every drive** | USB sticks, SD cards, external HDDs and SSDs, internal SATA/NVMe disks and optical drives. The list updates by itself within a second when you plug in, remove, mount or unmount something. |
| 🛡️ **Protects your system** | Internal disks and anything holding the running OS are locked. They have no buttons, and the privileged helper refuses them as well. |
| 💾 **Format** | exFAT, FAT32, NTFS or ext4, with a volume name. A new ext4 drive is owned by you, not by root. |
| 🩹 **Restore capacity** | Wipes leftover partition tables and ISO signatures and rebuilds the drive as one partition at full size. |
| 🚀 **Make bootable** | Writes an `.iso` or `.img` with live progress, speed, time remaining and a **Stop** button. |
| ⏏️ **Unmount** | Safely detaches all partitions, without a password when possible. |
| 🔔 **System tray** | Notifies you when a drive is plugged in. Closing the window keeps it watching in the tray, and it can start at login. |
| 🔐 **One password prompt per action** | Uses polkit (`pkexec`). The window never freezes and everything runs in the background. |
| 🎨 **Modern UI** | Light and dark themes that follow your desktop, smooth animations, and a layout that adapts from a full-screen window down to a narrow side panel. |

## How your disks are protected

Every disk gets one of three levels. The window **and** the root helper both apply these rules. Just before it changes anything, the helper also checks that the disk is still the same physical drive (same size and serial number). An outdated window can never erase the wrong disk.

| Level | Applies to | What you can do |
| --- | --- | --- |
| 🔒 **Protected** | Internal SATA/NVMe/eMMC disks · disks holding `/`, `/boot`, `/home`, `/var`, swap or live-boot media · disks with an open LUKS/LVM/RAID volume · write-protected disks · optical drives | Look only. No actions are offered. |
| ⚠️ **Extra care** | External drives with an installed OS (EFI, Windows, macOS or Linux system partitions) | Allowed, but you must **type the device name** (e.g. `sdd`) before it is erased. |
| ✅ **Allowed** | Ordinary USB sticks, SD cards and external drives, including sticks flashed with an installer ISO | Normal confirmation. |

<p align="center">
  <img src="docs/screenshots/protected.png" width="49%" alt="A protected internal NVMe system disk with a red banner explaining why">
  <img src="docs/screenshots/caution.png" width="49%" alt="An external SSD with Windows installed, marked Has OS with a warning banner">
</p>

## Screenshots

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/main-dark.png" alt="Dark theme"></td>
    <td width="50%"><img src="docs/screenshots/waiting.png" alt="Waiting for a drive, with an animated radar"></td>
  </tr>
  <tr>
    <td align="center"><b>Dark theme</b>: follows your desktop setting</td>
    <td align="center"><b>Waiting for a drive</b>: new drives appear automatically</td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/format-dialog.png" alt="Format dialog with filesystem choices and a volume name"></td>
    <td><img src="docs/screenshots/write-progress.png" alt="Writing an ISO with progress, speed and time remaining"></td>
  </tr>
  <tr>
    <td align="center"><b>Format</b>: pick a filesystem and a name</td>
    <td align="center"><b>Make bootable</b>: live progress, and you can stop it</td>
  </tr>
</table>

<p align="center">
  <img src="docs/screenshots/narrow.png" width="300" alt="Narrow window: the drive list stacks above the details">
  <br><b>Responsive layout</b>: in a narrow window the drive list moves above the details
</p>

> The screenshots use demo drives.

## Installation

### Requirements

- A Debian- or Ubuntu-based distribution that packages `python3-pyqt6` (Debian 12+, Ubuntu 23.04+, Parrot OS, Kali, Linux Mint 22+…). Developed and tested on Parrot OS with KDE Plasma.
- A polkit agent for password prompts. Every major desktop runs one.
- Command-line tools: `util-linux`, `udev`, `udisks2`, `parted`, `pkexec`, plus `dosfstools`, `exfatprogs`, `ntfs-3g` and `e2fsprogs` for formatting.

### Quick install

```bash
git clone https://github.com/umairabbasDev/storage-doctor.git
cd storage-doctor
./install.sh
```

`install.sh`:

1. Installs any missing packages. If everything is already there, it doesn't ask for a password. It isn't stopped by unrelated apt problems elsewhere on the system.
2. Checks that the required tools are present.
3. Adds **USB Doctor PRO** to your application menu.
4. Turns on **Start at login**, so the app sits in the system tray (you can turn this off from the tray menu).

Don't run it with `sudo`. It asks for your password only if it needs to install something.

### Manual install

```bash
sudo apt install python3-pyqt6 util-linux udev udisks2 pkexec parted \
                 dosfstools exfatprogs ntfs-3g e2fsprogs
python3 main.py
```

On older releases without a `pkexec` package, install `policykit-1` instead.

## Usage

```bash
python3 main.py          # open the window
python3 main.py --tray   # start hidden in the system tray
```

1. **Plug in a drive.** It appears under *Removable drives* and is selected automatically.
2. **Choose an action:**

   | Action | What it does |
   | --- | --- |
   | **Unmount** | Detaches every mounted partition so the drive can be unplugged safely. |
   | **Format** | Erases the drive and creates one partition with the filesystem and name you choose. |
   | **Restore capacity** | Wipes all signatures and partition tables, then creates one partition at full size. It uses FAT32 for drives up to 32 GB and exFAT above that. Use this after flashing an ISO, or when a drive shows the wrong size. |
   | **Make bootable** | Writes an ISO/IMG image to the whole drive, for Linux installers, Ventoy images and similar. Windows ISOs need a dedicated tool such as WoeUSB. |

3. **Confirm**, and enter your password when the system asks.

### Choosing a filesystem

| Filesystem | Best for |
| --- | --- |
| **exFAT** | USB drives used on Windows, macOS and Linux. Allows files over 4 GB. |
| **FAT32** | Maximum compatibility (TVs, cars, cameras, game consoles). Files must be under 4 GB. |
| **NTFS** | Drives used mostly with Windows. |
| **ext4** | Linux only. Keeps Linux file permissions. |

A filesystem whose tool isn't installed is greyed out, and the dialog names the package to install.

### Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `F5` / `Ctrl+R` | Scan again |
| `↑` / `↓` | Move between drives |
| `Ctrl+L` | Show or hide the activity log |
| `Ctrl+Q` | Quit |

### Theme

The app follows your desktop's light or dark setting. To force one:

```bash
USBDOCTOR_THEME=dark python3 main.py
```

## System tray

When your desktop has a system tray (KDE Plasma, Xfce, MATE, Cinnamon; GNOME needs the *AppIndicator* extension):

- **Plugging in a drive** shows a notification. Clicking it opens the window on that drive.
- **Closing the window (X)** hides it to the tray. Drive watching and any running operation continue.
- **The tray menu** lists the connected removable drives and has **Start at login** and **Quit**.
- **Launching the app again** brings the existing window to the front instead of starting a second copy.

Without a tray, the X button quits as usual.

If you quit while a format or ISO write is running, the app won't cut it off halfway, which would leave the drive unusable. You can choose **Close when finished**, or **Stop and close** for an ISO write.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| **"No password prompt is available"** | No polkit agent is running. Install and start one, such as `polkit-kde-agent-1`, `polkit-gnome` or `lxpolkit`. |
| **"Could not unmount"** | A file manager, terminal or program is still using the drive. Close it and try again. |
| **A filesystem is greyed out** | Install the package named in the Format dialog (e.g. `exfatprogs`). |
| **My drive is "Protected" but it's a USB drive** | It holds the running system, an open encrypted/LVM volume, or it's write-protected. The banner explains which. |
| **No tray icon on GNOME** | Install and enable the *AppIndicator and KStatusNotifierItem Support* extension. |
| **`install.sh` shows apt errors about other packages** | Those come from your system, for example a third-party repository or a DKMS module that doesn't build. The installer carries on if USB Doctor's own tools are present. |

### Logs

Everything is logged to `~/.usbdoctor/usbdoctor.log` (rotated at 1 MB). Inside the app, click **Activity** to see the log, or **Show details** in a progress dialog to see the exact commands.

## How it works

```text
┌────────────── GUI (your user) ──────────────┐      ┌──────── helper (root, via pkexec) ────────┐
│ lsblk + udev watcher → device list          │      │ re-reads lsblk, re-checks protection,     │
│ protection rules → buttons / banners        │ ───► │ verifies size + serial, then:             │
│ OperationRunner (QProcess, non-blocking)    │ ◄─── │ wipefs → parted → mkfs  |  dd-style write │
│ progress dialog, toasts, tray notifications │ JSON │ reports stage / progress / result         │
└─────────────────────────────────────────────┘      └───────────────────────────────────────────┘
```

- `storage/` is plain Python: it parses `lsblk`, classifies disks and holds the **protection rules**. The GUI and the helper share it.
- `helper/` is the only code that runs as root. It is started once per action with `pkexec python3 -I`.
- `core/` holds the Qt services: asynchronous scanning, udev and mount watching, and operation running.
- `ui/` holds the window, components, dialogs, theme and tray.

See [STRUCTURE.md](STRUCTURE.md) for a file-by-file map.

## Development

```bash
python3 -m unittest discover -s tests -t .
```

The tests cover `lsblk` parsing, disk classification, every protection rule, partition naming, device path validation, filesystem labels, `mkfs` commands and the autostart entry. They don't need root or real drives.

To regenerate the screenshots after a UI change (it uses demo drives and touches nothing real):

```bash
QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 python3 docs/make_screenshots.py light
QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 python3 docs/make_screenshots.py dark
```

Conventions, also listed in [STRUCTURE.md](STRUCTURE.md):

- Keep files small and single-purpose.
- Don't make blocking calls on the GUI thread.
- Use colors from the theme tokens.
- Layouts must fit at the 460 px minimum width without horizontal scrolling.

Contributions are welcome. Please add a test for any change to the protection rules.

## License

GPL-3.0.

> ⚠️ **Formatting and writing images permanently erase data.** USB Doctor protects your system disks, but it can't know what's on a USB stick. Back up anything important first.
