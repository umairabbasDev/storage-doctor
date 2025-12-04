"""
Device monitoring for USB Doctor PRO.
Handles USB device change detection via udev.
"""

import subprocess
from PyQt6.QtCore import QThread, pyqtSignal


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

