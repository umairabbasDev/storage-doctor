"""
Device Manager for USB Doctor PRO.
Handles USB device detection, monitoring, and operations.
"""

import json
from typing import List, Optional
from PyQt6.QtCore import QObject, pyqtSignal
from .device_model import USBDevice
from .device_monitor import DeviceMonitorThread
from .device_operations import DeviceOperations
from utils import CommandExecutor, SafetyChecker


class DeviceManager(QObject):
    """Manages USB device detection and operations."""
    
    devices_updated = pyqtSignal(list)
    
    def __init__(self, executor: CommandExecutor):
        super().__init__()
        self.executor = executor
        self.devices: List[USBDevice] = []
        self.monitor_thread = None
        self.operations = DeviceOperations(executor)
    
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
    
    def unmount_device(self, device_path: str):
        """Unmount a device safely."""
        return self.operations.unmount_device(device_path)
    
    def format_device(self, device_path: str, filesystem: str):
        """Format a device with the specified filesystem."""
        return self.operations.format_device(device_path, filesystem)
    
    def restore_full_capacity(self, device_path: str):
        """Restore full capacity by deleting all partitions and creating a new one."""
        return self.operations.restore_full_capacity(device_path)
    
    def create_bootable_usb(self, device_path: str, iso_path: str):
        """Create a bootable USB from an ISO file."""
        return self.operations.create_bootable_usb(device_path, iso_path)

