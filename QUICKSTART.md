# Quick Start

```bash
./install.sh        # installs dependencies and a menu entry
python3 main.py     # or launch "USB Doctor PRO" from the menu
```

1. Plug in a USB drive or SD card. It shows up on the left within a second.
2. Choose **Format**, **Restore capacity**, **Make bootable** or **Unmount**.
3. Confirm and enter your password once.

USB Doctor keeps running in the system tray when you close the window, and starts there at login. It notifies you when a drive is plugged in. Use **Quit** in the tray menu (or `Ctrl+Q`) to exit.

Drives marked **Protected** (your system disk and other internal disks) can't be changed. That's intentional.

Problems? Open **Activity** (`Ctrl+L`) to see what happened, or read `~/.usbdoctor/usbdoctor.log`.
