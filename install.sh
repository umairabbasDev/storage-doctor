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

echo "Installing required packages..."
sudo apt update
sudo apt install -y python3-pyqt6 util-linux udev udisks2 parted \
    dosfstools exfatprogs ntfs-3g e2fsprogs

# pkexec is its own package on newer Debian; older releases ship it in policykit-1.
if ! command -v pkexec > /dev/null; then
    sudo apt install -y pkexec || sudo apt install -y policykit-1
fi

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
