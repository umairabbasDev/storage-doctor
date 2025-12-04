# Quick Start Guide - USB Doctor PRO

## Quick Installation

```bash
cd ~/Documents/storage-doctor
./install.sh
```

Or manually:

```bash
# Install dependencies
sudo apt install python3-pyqt6 parted ntfs-3g exfatprogs gparted dosfstools util-linux

# Run the application
python3 main.py
```

## First Run

1. Launch the application
2. Connect a USB device
3. Click "🔄 Refresh Devices" if the device doesn't appear automatically
4. Select the device from the table
5. Choose an operation (Unmount, Format, etc.)

## Key Features

- **Auto-detection**: Devices are detected automatically when connected
- **Safety first**: Internal disks are automatically protected
- **Real-time logs**: Watch operations in the log panel
- **Multiple formats**: Support for FAT32, exFAT, NTFS, and EXT4

## Important Notes

⚠️ **WARNING**: Formatting and bootable USB creation will erase all data on the device!

✅ The application will prevent you from modifying internal disks automatically.

## Troubleshooting

**Device not showing?**
- Ensure the device is properly connected
- Click "Refresh Devices"
- Check system logs: `dmesg | tail`

**Permission errors?**
- Ensure `pkexec` is installed: `sudo apt install policykit-1`
- The app will prompt for password when needed

**Format fails?**
- Ensure the device is unmounted first
- Check that required tools are installed (see packages.txt)

