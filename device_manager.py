"""
Device Manager for USB Doctor PRO.
Handles USB device detection, monitoring, and operations.
"""

import json
import os
import time
import subprocess
import shlex
from typing import List, Dict, Optional, Tuple
from PyQt6.QtCore import QObject, pyqtSignal, QThread, QTimer
from utils import CommandExecutor, SafetyChecker


class USBDevice:
    """Represents a USB/external storage device."""
    
    def __init__(self, name: str, path: str, size: str, mount_status: str, 
                 filesystem: str, model: str = ""):
        self.name = name
        self.path = path
        self.size = size
        self.mount_status = mount_status
        self.filesystem = filesystem
        self.model = model
    
    def to_dict(self) -> Dict:
        """Convert device to dictionary for table display."""
        return {
            "name": self.name,
            "path": self.path,
            "size": self.size,
            "mount_status": self.mount_status,
            "filesystem": self.filesystem,
            "model": self.model
        }


class DeviceMonitorThread(QThread):
    """Thread for monitoring USB device changes via udev."""
    
    device_added = pyqtSignal(str)
    device_removed = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.running = False
    
    def run(self):
        """Monitor udev events for USB device changes."""
        self.running = True
        
        # Use udevadm monitor to watch for block device changes
        try:
            process = subprocess.Popen(
                ["udevadm", "monitor", "--udev", "--subsystem-match=block"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            
            while self.running:
                line = process.stdout.readline()
                if not line:
                    break
                
                if "add" in line.lower():
                    # Extract device path from udev event
                    parts = line.split()
                    if len(parts) > 0:
                        device_name = parts[-1]
                        if device_name.startswith("sd") or device_name.startswith("nvme"):
                            self.device_added.emit(device_name)
                
                elif "remove" in line.lower():
                    parts = line.split()
                    if len(parts) > 0:
                        device_name = parts[-1]
                        if device_name.startswith("sd") or device_name.startswith("nvme"):
                            self.device_removed.emit(device_name)
        
        except Exception as e:
            print(f"Error in device monitor: {e}")
        finally:
            if process:
                process.terminate()
                process.wait()
    
    def stop(self):
        """Stop the monitoring thread."""
        self.running = False


class DeviceManager(QObject):
    """Manages USB device detection and operations."""
    
    devices_updated = pyqtSignal(list)
    
    def __init__(self, executor: CommandExecutor):
        super().__init__()
        self.executor = executor
        self.devices: List[USBDevice] = []
        self.monitor_thread = None
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_devices)
        self.refresh_timer.start(2000)  # Refresh every 2 seconds
    
    def start_monitoring(self):
        """Start monitoring for USB device changes."""
        if self.monitor_thread is None or not self.monitor_thread.isRunning():
            self.monitor_thread = DeviceMonitorThread()
            self.monitor_thread.device_added.connect(self._on_device_added)
            self.monitor_thread.device_removed.connect(self._on_device_removed)
            self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop monitoring for USB device changes."""
        if self.monitor_thread and self.monitor_thread.isRunning():
            self.monitor_thread.stop()
            self.monitor_thread.wait()
    
    def _on_device_added(self, device_name: str):
        """Handle device added event."""
        self.executor.log(f"Device added: {device_name}")
        self.refresh_devices()
    
    def _on_device_removed(self, device_name: str):
        """Handle device removed event."""
        self.executor.log(f"Device removed: {device_name}")
        self.refresh_devices()
    
    def refresh_devices(self):
        """Refresh the list of USB devices."""
        devices = []
        
        # Use lsblk to get block device information
        code, stdout, stderr = self.executor.run_command(
            "lsblk -J -o NAME,PATH,SIZE,MOUNTPOINT,FSTYPE,MODEL,RM,TYPE",
            capture_output=True
        )
        
        if code != 0:
            self.executor.log(f"Error getting device list: {stderr}", "ERROR")
            self.devices_updated.emit(devices)
            return
        
        try:
            data = json.loads(stdout)
            blockdevices = data.get("blockdevices", [])
            
            for device in blockdevices:
                device_type = device.get("type", "")
                
                # Only process disk devices
                if device_type != "disk":
                    continue
                
                device_path = device.get("path", "")
                if not device_path:
                    device_name = device.get("name", "")
                    if device_name:
                        device_path = f"/dev/{device_name}"
                    else:
                        continue
                
                # Safety check - skip protected internal devices
                is_safe, error = SafetyChecker.check_device_safety(device_path, self.executor)
                if not is_safe:
                    continue  # Skip protected devices
                
                # Check if device is removable (RM=1) or if it's a USB device
                is_removable = device.get("rm", False) == "1" or device.get("rm", False) is True
                
                # Also check if it's removable via udev (for devices that might not have RM flag set correctly)
                if not is_removable:
                    is_removable = SafetyChecker.is_removable_device(device_path, self.executor)
                
                # Only show removable devices
                if not is_removable:
                    continue
                
                # Get device info
                name = device.get("name", "Unknown")
                path = device.get("path", f"/dev/{name}")
                size = device.get("size", "Unknown")
                mountpoint = device.get("mountpoint", "")
                filesystem = device.get("fstype", "")
                model = device.get("model", "")
                
                # Determine mount status
                mount_status = "Mounted" if mountpoint else "Unmounted"
                if mountpoint:
                    mount_status += f" ({mountpoint})"
                
                # Create USBDevice object
                usb_device = USBDevice(
                    name=name,
                    path=path,
                    size=size,
                    mount_status=mount_status,
                    filesystem=filesystem or "Unknown",
                    model=model
                )
                
                devices.append(usb_device)
        
        except json.JSONDecodeError as e:
            self.executor.log(f"Error parsing lsblk output: {e}", "ERROR")
        except Exception as e:
            self.executor.log(f"Error processing devices: {e}", "ERROR")
        
        self.devices = devices
        self.devices_updated.emit(devices)
    
    def get_device_by_path(self, device_path: str) -> Optional[USBDevice]:
        """Get a device by its path."""
        for device in self.devices:
            if device.path == device_path:
                return device
        return None
    
    def unmount_device(self, device_path: str) -> Tuple[bool, str]:
        """
        Unmount a device safely.
        
        Args:
            device_path: Path to the device (e.g., /dev/sdb1 or /dev/sdb)
        
        Returns:
            Tuple of (success, message)
        """
        # Get base device path
        base_device = device_path.rstrip('0123456789')
        
        # Unmount all partitions of the device
        code, stdout, stderr = self.executor.run_command(
            f"umount {base_device}* 2>/dev/null || true",
            use_pkexec=True,
            capture_output=True
        )
        
        # Also try unmounting the specific device/partition
        code2, stdout2, stderr2 = self.executor.run_command(
            f"umount {device_path} 2>/dev/null || true",
            use_pkexec=True,
            capture_output=True
        )
        
        # Check if anything is still mounted
        code, stdout, stderr = self.executor.run_command(
            f"lsblk -n -o MOUNTPOINT {base_device}",
            capture_output=True
        )
        
        if code == 0:
            mountpoints = [line.strip() for line in stdout.strip().split('\n') if line.strip()]
            if mountpoints:
                return False, f"Some partitions are still mounted: {', '.join(mountpoints)}"
        
        self.executor.log(f"Successfully unmounted {device_path}")
        return True, "Device unmounted successfully"
    
    def format_device(self, device_path: str, filesystem: str) -> Tuple[bool, str]:
        """
        Format a device with the specified filesystem.
        Uses MBR partition table for maximum cross-platform compatibility.
        
        Args:
            device_path: Path to the device (e.g., /dev/sdb or /dev/sdb1)
            filesystem: Filesystem type (FAT32, exFAT, NTFS, EXT4)
        
        Returns:
            Tuple of (success, message)
        """
        # Get base device path (remove partition number if present)
        base_device = device_path.rstrip('0123456789')
        
        # Safety check on base device
        is_safe, error = SafetyChecker.check_device_safety(base_device, self.executor)
        if not is_safe:
            return False, error
        
        # Unmount first (try both partition and base device)
        self.unmount_device(device_path)
        if device_path != base_device:
            self.unmount_device(base_device)
        
        # Check if device_path is a partition or whole disk
        # If it's a whole disk, we need to create a partition first
        is_partition = device_path != base_device
        
        if not is_partition:
            # For whole disk, create a partition first
            # Use MBR (msdos) for maximum cross-platform compatibility (Windows, macOS, Linux)
            code, stdout, stderr = self.executor.run_command(
                f"parted -s {base_device} mklabel msdos",
                use_pkexec=True,
                capture_output=True
            )
            
            if code != 0:
                return False, f"Error creating partition table: {stderr}"
            
            # Create a new primary partition
            # Use fat32 as partition type (works for FAT32, exFAT, and NTFS)
            code, stdout, stderr = self.executor.run_command(
                f"parted -s {base_device} mkpart primary fat32 0% 100%",
                use_pkexec=True,
                capture_output=True
            )
            
            if code != 0:
                return False, f"Error creating partition: {stderr}"
            
            # Use the first partition
            device_path = f"{base_device}1"
            # Wait for partition to be recognized
            time.sleep(2)
            
            # Force kernel to re-read partition table
            code, stdout, stderr = self.executor.run_command(
                f"partprobe {base_device}",
                use_pkexec=True,
                capture_output=True
            )
            time.sleep(1)
        
        # Map filesystem names to mkfs commands with labels for better identification
        fs_commands = {
            "FAT32": "mkfs.vfat -F 32 -n USB",
            "exFAT": "mkfs.exfat -n USB",
            "NTFS": "mkfs.ntfs -f -L USB",
            "EXT4": "mkfs.ext4 -F -L USB"
        }
        
        if filesystem not in fs_commands:
            return False, f"Unsupported filesystem: {filesystem}"
        
        mkfs_cmd = fs_commands[filesystem]
        
        # Format the device/partition
        code, stdout, stderr = self.executor.run_command(
            f"{mkfs_cmd} {device_path}",
            use_pkexec=True,
            capture_output=True
        )
        
        if code != 0:
            return False, f"Format failed: {stderr}"
        
        # Sync to ensure all data is written to disk (critical for cross-platform compatibility)
        code, stdout, stderr = self.executor.run_command(
            "sync",
            use_pkexec=False,
            capture_output=True
        )
        
        self.executor.log(f"Successfully formatted {device_path} as {filesystem} (MBR partition table)")
        return True, f"Device formatted as {filesystem} successfully. Compatible with Windows, macOS, and Linux."
    
    def restore_full_capacity(self, device_path: str) -> Tuple[bool, str]:
        """
        Restore full capacity by deleting all partitions and creating a new one.
        Uses MBR partition table for cross-platform compatibility.
        
        Args:
            device_path: Path to the device (e.g., /dev/sdb)
        
        Returns:
            Tuple of (success, message)
        """
        # Safety check
        is_safe, error = SafetyChecker.check_device_safety(device_path, self.executor)
        if not is_safe:
            return False, error
        
        # Unmount first
        self.unmount_device(device_path)
        
        # Use parted to delete all partitions and create a new one
        # Use MBR (msdos) for maximum cross-platform compatibility
        code, stdout, stderr = self.executor.run_command(
            f"parted -s {device_path} mklabel msdos",
            use_pkexec=True,
            capture_output=True
        )
        
        if code != 0:
            return False, f"Error creating new partition table: {stderr}"
        
        # Create a new partition using the full disk
        code, stdout, stderr = self.executor.run_command(
            f"parted -s {device_path} mkpart primary fat32 0% 100%",
            use_pkexec=True,
            capture_output=True
        )
        
        if code != 0:
            return False, f"Error creating partition: {stderr}"
        
        # Force kernel to re-read partition table
        code, stdout, stderr = self.executor.run_command(
            f"partprobe {device_path}",
            use_pkexec=True,
            capture_output=True
        )
        time.sleep(1)
        
        # Format as FAT32 by default (most compatible)
        partition_path = f"{device_path}1"
        success, msg = self.format_device(partition_path, "FAT32")
        
        if not success:
            return False, f"Partition created but format failed: {msg}"
        
        # Sync to ensure all data is written
        code, stdout, stderr = self.executor.run_command(
            "sync",
            use_pkexec=False,
            capture_output=True
        )
        
        self.executor.log(f"Successfully restored full capacity for {device_path} (MBR partition table)")
        return True, "Full capacity restored successfully. Compatible with Windows, macOS, and Linux."
    
    def create_bootable_usb(self, device_path: str, iso_path: str) -> Tuple[bool, str]:
        """
        Create a bootable USB from an ISO file.
        
        Args:
            device_path: Path to the USB device (e.g., /dev/sdb)
            iso_path: Path to the ISO file
        
        Returns:
            Tuple of (success, message)
        """
        # Safety check
        is_safe, error = SafetyChecker.check_device_safety(device_path, self.executor)
        if not is_safe:
            return False, error
        
        # Check if ISO file exists
        if not os.path.exists(iso_path):
            return False, f"ISO file not found: {iso_path}"
        
        # Unmount first
        self.unmount_device(device_path)
        
        # Use dd to write ISO to device
        # This is a destructive operation, so we'll use dd with progress
        self.executor.log(f"Writing ISO to {device_path}... This may take several minutes.")
        
        # Use dd with status=progress
        code, stdout, stderr = self.executor.run_command(
            f"dd if={shlex.quote(iso_path)} of={device_path} bs=4M status=progress oflag=sync",
            use_pkexec=True,
            capture_output=True
        )
        
        if code != 0:
            return False, f"Failed to write ISO: {stderr}"
        
        self.executor.log(f"Successfully created bootable USB from {iso_path}")
        return True, "Bootable USB created successfully"

