# USB Doctor PRO

A comprehensive GUI desktop application for managing USB and external storage devices on Parrot OS / Debian Linux.

## Features

- 🔍 **Device Detection**: Automatically detect USB and external storage devices
- ⏏️ **Safe Unmount**: Safely unmount devices before removal
- 💾 **Format Devices**: Format devices with FAT32, exFAT, NTFS, or EXT4 filesystems
- 🔧 **Restore Full Capacity**: Delete all partitions and restore full device capacity
- 💿 **Create Bootable USB**: Create bootable USB drives from ISO files
- 📊 **Real-time Monitoring**: Monitor USB device insertion/removal in real-time
- 🛡️ **Safety Checks**: Prevents accidental modification of internal disks
- 📝 **Live Logging**: View command execution logs in real-time

## Requirements

- Python 3.8 or higher
- PyQt6
- Linux system utilities (parted, lsblk, udevadm, etc.)

## Installation

### For Parrot OS / Debian:

1. **Install required packages:**

```bash
sudo apt update
sudo apt install python3-pyqt6 parted ntfs-3g exfatprogs gparted dosfstools util-linux
```

2. **Clone or download this repository:**

```bash
cd ~/Documents/storage-doctor
```

3. **Make the main script executable:**

```bash
chmod +x main.py
```

4. **Install the desktop entry (optional):**

```bash
# Copy the desktop file to applications directory
cp usbdoctor.desktop ~/.local/share/applications/

# Update the Exec and Icon paths in the desktop file to match your installation location
# Edit ~/.local/share/applications/usbdoctor.desktop and update:
# Exec=/path/to/storage-doctor/main.py
# Icon=/path/to/storage-doctor/icon.png
```

5. **Run the application:**

```bash
python3 main.py
```

Or launch from your application menu if you installed the desktop entry.

## Usage

### Basic Operations

1. **Refresh Devices**: Click the "🔄 Refresh Devices" button to manually refresh the device list.

2. **Unmount Device**: 
   - Select a device from the table
   - Click "⏏️ Unmount Selected"
   - Confirm the action

3. **Format Device**:
   - Select a device from the table
   - Choose a filesystem type (FAT32, exFAT, NTFS, EXT4) from the dropdown
   - Click "💾 Format Device"
   - Confirm the action (WARNING: This will erase all data!)

4. **Restore Full Capacity**:
   - Select a device from the table
   - Click "🔧 Restore Full Capacity"
   - Confirm the action (WARNING: This will delete all partitions!)

5. **Create Bootable USB**:
   - Select a device from the table
   - Click "💿 Create Bootable USB"
   - Select an ISO file
   - Confirm the action (WARNING: This will erase all data!)

### Safety Features

- **Protected Devices**: The application automatically protects internal disks (NVMe, eMMC, primary drives)
- **Confirmation Dialogs**: All destructive operations require confirmation
- **Real-time Validation**: Device safety is checked before any operation

## Logging

Application logs are stored in `~/.usbdoctor/usbdoctor.log`. The GUI also displays live command execution logs in the bottom panel.

## Troubleshooting

### Permission Issues

The application uses `pkexec` for privileged operations. If you encounter permission issues:

1. Ensure `pkexec` is installed: `sudo apt install policykit-1`
2. Check that your user is in the appropriate groups

### Device Not Detected

- Ensure the device is properly connected
- Check that the device is recognized by the system: `lsblk`
- Try refreshing the device list manually

### Format Operation Fails

- Ensure the device is unmounted first
- Check that required filesystem tools are installed:
  - FAT32: `dosfstools`
  - exFAT: `exfatprogs`
  - NTFS: `ntfs-3g`
  - EXT4: Usually pre-installed

## File Structure

```
storage-doctor/
├── main.py              # Main application entry point
├── ui.py                # UI implementation (PyQt6)
├── device_manager.py    # Device detection and operations
├── utils.py             # Utility functions and safety checks
├── packages.txt         # Required system packages
├── usbdoctor.desktop   # Desktop entry file
├── icon.png            # Application icon
└── README.md           # This file
```

## Development

### Running from Source

```bash
python3 main.py
```

### Dependencies

- PyQt6 (GUI framework)
- Standard Linux utilities (lsblk, parted, udevadm, etc.)

## License

GPL-3.0

## Contributing

Contributions are welcome! Please ensure your code follows the existing style and includes appropriate safety checks.

## Disclaimer

**WARNING**: This application performs destructive operations on storage devices. Always backup important data before formatting or creating bootable USB drives. The developers are not responsible for data loss.

## Support

For issues, questions, or contributions, please refer to the project repository.

---

**USB Doctor PRO** - Professional USB and storage device management for Linux

