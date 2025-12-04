#!/usr/bin/env python3
"""
USB Doctor PRO - A comprehensive USB and external storage device management tool
for Parrot OS / Debian Linux.

Author: USB Doctor PRO Development Team
License: GPL-3.0
"""

import sys
import os
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import USBDoctorMainWindow


def main():
    """Main entry point for USB Doctor PRO application."""
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("USB Doctor PRO")
    app.setOrganizationName("USB Doctor")
    
    # Set application icon if available
    icon_path = Path(__file__).parent / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    
    # Create and show main window
    window = USBDoctorMainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

