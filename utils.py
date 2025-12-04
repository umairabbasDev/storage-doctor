"""
Utility functions for USB Doctor PRO.
Handles command execution, safety checks, and system operations.
"""

import subprocess
import shlex
import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from PyQt6.QtCore import QProcess


class CommandExecutor:
    """Handles execution of system commands with proper error handling."""
    
    def __init__(self, log_callback=None):
        """
        Initialize command executor.
        
        Args:
            log_callback: Optional callback function to log command output
        """
        self.log_callback = log_callback
        self.log_dir = Path.home() / ".usbdoctor"
        self.log_dir.mkdir(exist_ok=True)
        
        # Setup logging
        log_file = self.log_dir / "usbdoctor.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message to both file and GUI."""
        if level == "INFO":
            self.logger.info(message)
        elif level == "ERROR":
            self.logger.error(message)
        elif level == "WARNING":
            self.logger.warning(message)
        else:
            self.logger.debug(message)
        
        if self.log_callback:
            self.log_callback(message, level)
    
    def run_command(self, command: str, use_pkexec: bool = False, 
                   capture_output: bool = True) -> Tuple[int, str, str]:
        """
        Execute a system command.
        
        Args:
            command: Command to execute
            use_pkexec: Whether to use pkexec for privileged operations
            capture_output: Whether to capture stdout/stderr
        
        Returns:
            Tuple of (return_code, stdout, stderr)
        """
        if use_pkexec:
            full_command = f"pkexec {command}"
        else:
            full_command = command
        
        self.log(f"Executing: {full_command}")
        
        try:
            if capture_output:
                result = subprocess.run(
                    shlex.split(full_command),
                    capture_output=True,
                    text=True,
                    timeout=300  # 5 minute timeout
                )
                return result.returncode, result.stdout, result.stderr
            else:
                result = subprocess.run(
                    shlex.split(full_command),
                    timeout=300
                )
                return result.returncode, "", ""
        except subprocess.TimeoutExpired:
            error_msg = f"Command timed out: {full_command}"
            self.log(error_msg, "ERROR")
            return -1, "", error_msg
        except Exception as e:
            error_msg = f"Error executing command: {str(e)}"
            self.log(error_msg, "ERROR")
            return -1, "", error_msg
    
    def run_command_async(self, command: str, use_pkexec: bool = False) -> QProcess:
        """
        Execute a command asynchronously using QProcess.
        
        Args:
            command: Command to execute
            use_pkexec: Whether to use pkexec for privileged operations
        
        Returns:
            QProcess instance
        """
        process = QProcess()
        
        if use_pkexec:
            process.setProgram("pkexec")
            process.setArguments(shlex.split(command))
        else:
            process.setProgram("sh")
            process.setArguments(["-c", command])
        
        return process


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

