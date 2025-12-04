"""
Command execution utilities for USB Doctor PRO.
Handles execution of system commands with proper error handling.
"""

import subprocess
import shlex
import logging
from pathlib import Path
from typing import Tuple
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

