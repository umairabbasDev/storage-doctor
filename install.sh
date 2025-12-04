#!/bin/bash
# Installation script for USB Doctor PRO

set -e

echo "USB Doctor PRO - Installation Script"
echo "===================================="
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Check if running as root (we don't want that for user installation)
if [ "$EUID" -eq 0 ]; then 
   echo "Please do not run this script as root."
   echo "The script will use 'sudo' when needed for package installation."
   exit 1
fi

# Update package list
echo "Updating package list..."
sudo apt update

# Install required packages
echo ""
echo "Installing required packages..."
sudo apt install -y python3-pyqt6 parted ntfs-3g exfatprogs gparted dosfstools util-linux

# Make main script executable
echo ""
echo "Making scripts executable..."
chmod +x "$SCRIPT_DIR/main.py"

# Install desktop entry
echo ""
echo "Installing desktop entry..."
DESKTOP_DIR="$HOME/.local/share/applications"
mkdir -p "$DESKTOP_DIR"

# Update desktop file with correct paths
sed "s|/home/umairabbas/Documents/storage-doctor|$SCRIPT_DIR|g" \
    "$SCRIPT_DIR/usbdoctor.desktop" > "$DESKTOP_DIR/usbdoctor.desktop"

chmod +x "$DESKTOP_DIR/usbdoctor.desktop"

# Update desktop database
if command -v update-desktop-database &> /dev/null; then
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
fi

echo ""
echo "Installation complete!"
echo ""
echo "You can now run USB Doctor PRO by:"
echo "  1. Running: python3 $SCRIPT_DIR/main.py"
echo "  2. Or launching 'USB Doctor PRO' from your application menu"
echo ""

