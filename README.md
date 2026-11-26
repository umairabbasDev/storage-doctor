# USB Doctor PRO

A desktop app for managing USB drives and SD cards on Debian, Parrot OS and Ubuntu: format, unmount, repair the capacity of a broken stick, and write bootable ISO images, without any risk to the disks your system runs on.

## Features

- **Sees every drive.** USB sticks, external HDD/SSDs, SD cards, internal SATA/NVMe disks and optical drives are all listed, and update instantly when you plug, unplug, mount or unmount something.
- **Protects your system.** Internal disks, and any disk that holds the running system (`/`, `/boot`, `/home`, swap, live-boot media, or an open LUKS/LVM/RAID volume), are shown as **Protected**. They have no action buttons, and the privileged helper refuses to touch them even if asked directly.
- **Extra care for OS drives.** An external drive with an installed OS (EFI, Windows or macOS partitions) can still be erased, but only after you type its device name.
- **Format** as exFAT, FAT32, NTFS or ext4, with a volume name. ext4 drives are owned by you, not root.
- **Restore capacity** wipes leftover partition tables (for example after writing an ISO) and rebuilds the drive at full size.
- **Make bootable** writes an ISO or IMG with live progress, speed, time remaining and a Stop button.
- **Lives in the system tray.** Plug in a drive and a notification pops up. Click it to open that drive. Closing the window keeps USB Doctor watching from the tray, and it can start there at login.
- **One password prompt per action**, and the window never freezes. Everything runs in the background.
- Light and dark themes that follow your desktop, with animations throughout.

## Install

```bash
./install.sh
```

Or install the packages yourself:

```bash
sudo apt install python3-pyqt6 util-linux udev udisks2 pkexec parted \
                 dosfstools exfatprogs ntfs-3g e2fsprogs
python3 main.py
```

`install.sh` also adds **USB Doctor PRO** to your application menu.

## Using it

1. Plug in a drive. It appears under **Removable drives** and is selected automatically.
2. Pick an action: **Unmount**, **Format**, **Restore capacity** or **Make bootable**.
3. Confirm, and enter your password when the system asks.

| Shortcut | Action |
| --- | --- |
| `F5` / `Ctrl+R` | Scan again |
| `Ctrl+L` | Show or hide the activity log |
| `↑` / `↓` | Move between drives |
| `Ctrl+Q` | Quit |

### System tray

When your desktop has a system tray (KDE, Xfce, MATE, Cinnamon; GNOME needs the *AppIndicator* extension):

- Closing the window (X) hides it to the tray. Drive watching and any running operation continue.
- Connecting a USB drive or SD card shows a notification. Click it to open the window on that drive.
- The tray menu lists removable drives and has **Start at login** and **Quit**. `Ctrl+Q` also quits.
- `install.sh` turns on **Start at login**. The app then starts hidden in the tray (`main.py --tray`).
- Launching the app again just brings the existing window to the front.

Without a tray, the X button quits as usual.

Quitting during a format or ISO write doesn't cut it off halfway, which would ruin the drive. Instead you can choose **Close when finished**, or **Stop and close** for an ISO write.

Set `USBDOCTOR_THEME=light` or `dark` to override the theme.

## Logs

The log is at `~/.usbdoctor/usbdoctor.log` (rotated at 1 MB). Click **Activity** to see it inside the app, and **Show details** in a progress dialog to see the exact commands.

## Troubleshooting

- **"No password prompt is available"**: your desktop has no polkit agent running. Install and start one, such as `polkit-gnome` or `lxpolkit`.
- **A filesystem is greyed out in the Format dialog**: its tool isn't installed. The dialog names the package to install.
- **"Could not unmount"**: a file manager or terminal is still using the drive. Close it and try again.

## Development

```bash
python3 -m unittest discover -s tests -t .
```

See [STRUCTURE.md](STRUCTURE.md) for how the code is organised.

## License

GPL-3.0. Formatting and writing images erase data. Back up anything important first.
