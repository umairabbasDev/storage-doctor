"""
Device model for USB Doctor PRO.
Represents USB/external storage devices.
"""

from typing import Dict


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

