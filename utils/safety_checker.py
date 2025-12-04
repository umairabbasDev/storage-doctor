"""
Safety checking utilities for USB Doctor PRO.
Prevents accidental modification of internal disks.
"""

import os
from typing import List, Tuple
from .command_executor import CommandExecutor


class SafetyChecker:
    """Safety checks to prevent accidental modification of internal disks."""
    
    # Common internal disk patterns to protect
    PROTECTED_PATTERNS = [
        "/dev/nvme",  # NVMe SSDs
        "/dev/mmcblk0",  # eMMC (often primary storage)
    ]
    
    # Common removable device patterns
    REMOVABLE_PATTERNS = [
        "/dev/sd",  # USB/SATA (but need to check if removable)
    ]
    
    @staticmethod
    def is_protected_device(device_path: str) -> bool:
        """
        Check if a device is protected (internal disk).
        
        Args:
            device_path: Device path (e.g., /dev/sda)
        
        Returns:
            True if device is protected, False otherwise
        """
        # Check against protected patterns
        for pattern in SafetyChecker.PROTECTED_PATTERNS:
            if device_path.startswith(pattern):
                return True
        
        # Check if it's the primary boot device
        # This is a heuristic - /dev/sda is often the primary drive
        # We'll be more conservative and check via lsblk
        return False
    
    @staticmethod
    def is_removable_device(device_path: str, executor: CommandExecutor) -> bool:
        """
        Check if a device is removable using lsblk.
        
        Args:
            device_path: Device path (e.g., /dev/sda)
            executor: CommandExecutor instance
        
        Returns:
            True if device is removable, False otherwise
        """
        # Get device info from lsblk
        code, stdout, _ = executor.run_command(
            f"lsblk -d -n -o NAME,RM {device_path}",
            capture_output=True
        )
        
        if code != 0:
            return False
        
        # Parse output: NAME RM
        # e.g., "sda 0" (not removable) or "sdb 1" (removable)
        lines = stdout.strip().split('\n')
        for line in lines:
            parts = line.split()
            if len(parts) >= 2:
                name = parts[0]
                rm_flag = parts[1]
                if name in device_path and rm_flag == "1":
                    return True
        
        return False
    
    @staticmethod
    def check_device_safety(device_path: str, executor: CommandExecutor) -> Tuple[bool, str]:
        """
        Comprehensive safety check for a device.
        
        Args:
            device_path: Device path to check
            executor: CommandExecutor instance
        
        Returns:
            Tuple of (is_safe, error_message)
        """
        # Check if device exists
        if not os.path.exists(device_path):
            return False, f"Device {device_path} does not exist"
        
        # Check if it's a protected device
        if SafetyChecker.is_protected_device(device_path):
            return False, f"Device {device_path} is a protected internal disk"
        
        # Check if it's removable
        if not SafetyChecker.is_removable_device(device_path, executor):
            # Additional check: if it's /dev/sda, be extra cautious
            if device_path.startswith("/dev/sda"):
                return False, f"Device {device_path} appears to be the primary internal drive"
        
        return True, ""


def get_internal_disks(executor: CommandExecutor) -> List[str]:
    """
    Get list of internal (non-removable) disks.
    
    Args:
        executor: CommandExecutor instance
    
    Returns:
        List of device paths that are internal
    """
    code, stdout, _ = executor.run_command(
        "lsblk -d -n -o NAME,RM,TYPE",
        capture_output=True
    )
    
    internal_disks = []
    if code == 0:
        for line in stdout.strip().split('\n'):
            parts = line.split()
            if len(parts) >= 3:
                name = parts[0]
                rm_flag = parts[1]
                disk_type = parts[2]
                
                # Only consider disk type, and if RM=0 (not removable)
                if disk_type == "disk" and rm_flag == "0":
                    device_path = f"/dev/{name}"
                    if not SafetyChecker.is_protected_device(device_path):
                        # Double-check it's not removable
                        if not SafetyChecker.is_removable_device(device_path, executor):
                            internal_disks.append(device_path)
    
    return internal_disks

