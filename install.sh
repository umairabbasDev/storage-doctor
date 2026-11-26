#!/bin/bash
# Installation script for USB Doctor PRO (Debian / Parrot OS / Ubuntu)

set -e

echo "USB Doctor PRO - Installation"
echo "============================="
echo ""

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

if [ "$EUID" -eq 0 ]; then
   echo "Please do not run this script as root."
   echo "It will use 'sudo' when it needs to install packages."
   exit 1
fi

PACKAGES=(python3-pyqt6 util-linux udev udisks2 parted dosfstools exfatprogs ntfs-3g e2fsprogs)

is_installed() {
    dpkg-query -W -f='${Status}' "$1" 2>/dev/null | grep -q "install ok installed"
}

# Finds tools in sbin too (mkfs.* live there and are not on a normal user's PATH).
have_tool() {
    command -v "$1" > /dev/null || [ -x "/usr/sbin/$1" ] || [ -x "/sbin/$1" ]
}

echo "Checking required packages..."
MISSING=()
for pkg in "${PACKAGES[@]}"; do
    is_installed "$pkg" || MISSING+=("$pkg")
done
# pkexec is its own package on newer Debian; older releases ship it in policykit-1.
if ! have_tool pkexec; then
    if apt-cache show pkexec > /dev/null 2>&1; then MISSING+=(pkexec); else MISSING+=(policykit-1); fi
fi

if [ ${#MISSING[@]} -eq 0 ]; then
    echo "  All required packages are already installed."
else
    echo "  Installing: ${MISSING[*]}"
    # apt can fail because of unrelated problems on the system (a broken
    # third-party repository, a kernel module that doesn't build...). Don't
    # stop here; the check below decides whether USB Doctor can run.
    sudo apt update || echo "  Warning: 'apt update' reported errors; continuing."
    if ! sudo apt install -y "${MISSING[@]}"; then
        echo ""
        echo "  Warning: apt reported an error. If it mentions another package"
        echo "  (for example linux-headers or a dkms module), that problem is not"
        echo "  caused by USB Doctor; 'sudo dpkg --configure -a' shows what is wrong."
    fi
fi

echo ""
echo "Checking tools..."
FAILED=0
python3 -c "import PyQt6.QtWidgets, PyQt6.QtNetwork" 2>/dev/null \
    || { echo "  Missing: PyQt6 (package python3-pyqt6)"; FAILED=1; }
for tool in lsblk udevadm wipefs parted pkexec; do
    have_tool "$tool" || { echo "  Missing: $tool"; FAILED=1; }
done
if [ $FAILED -ne 0 ]; then
    echo ""
    echo "Required tools are missing, so USB Doctor cannot run yet."
    echo "Fix the apt error above and run ./install.sh again."
    exit 1
fi
for tool in mkfs.exfat mkfs.vfat mkfs.ntfs mkfs.ext4; do
    have_tool "$tool" || echo "  Note: $tool is missing; that filesystem won't be offered."
done
echo "  OK"
chmod +x "$SCRIPT_DIR/main.py" "$SCRIPT_DIR/helper/usbdoctor_helper.py"

echo ""
echo "Installing the desktop entry..."
DESKTOP_DIR="$HOME/.local/share/applications"
mkdir -p "$DESKTOP_DIR"
sed "s|@APP_DIR@|$SCRIPT_DIR|g" "$SCRIPT_DIR/usbdoctor.desktop" > "$DESKTOP_DIR/usbdoctor.desktop"
chmod +x "$DESKTOP_DIR/usbdoctor.desktop"
if command -v update-desktop-database > /dev/null; then
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
fi

echo ""
echo "Enabling start at login (tray icon)..."
python3 -c "import sys; sys.path.insert(0, sys.argv[1]); from core.autostart import set_enabled; set_enabled(True)" "$SCRIPT_DIR" \
    && echo "  USB Doctor will start in the system tray when you log in." \
    && echo "  Turn this off with 'Start at login' in the tray icon's menu."

echo ""
echo "Done. Start USB Doctor PRO from your application menu, or run:"
echo "  python3 $SCRIPT_DIR/main.py"
