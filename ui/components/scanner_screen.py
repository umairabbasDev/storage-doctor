"""
Scanner screen component for USB Doctor PRO.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class ScannerScreen(QWidget):
    """Full-screen scanner view component."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("scannerScreen")
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the scanner screen UI."""
        scanner_layout = QVBoxLayout(self)
        scanner_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scanner_layout.setSpacing(40)
        scanner_layout.setContentsMargins(0, 0, 0, 0)
        
        # Scanner icon/animation - Big and centered
        self.scanner_icon = QLabel("◉")
        scanner_icon_font = QFont()
        scanner_icon_font.setPointSize(180)
        self.scanner_icon.setFont(scanner_icon_font)
        self.scanner_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scanner_icon.setStyleSheet("color: #3b82f6;")
        self.scanner_icon.setObjectName("scannerIcon")
        scanner_layout.addWidget(self.scanner_icon)
        
        # Scanner text
        scanner_text = QLabel("Scanning for USB Devices...")
        scanner_text_font = QFont()
        scanner_text_font.setPointSize(24)
        scanner_text_font.setBold(True)
        scanner_text.setFont(scanner_text_font)
        scanner_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scanner_text.setStyleSheet("color: #475569; font-weight: 600;")
        scanner_layout.addWidget(scanner_text)
        
        # Subtitle
        scanner_subtitle = QLabel("Please connect a USB or external storage device")
        scanner_subtitle_font = QFont()
        scanner_subtitle_font.setPointSize(14)
        scanner_subtitle.setFont(scanner_subtitle_font)
        scanner_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scanner_subtitle.setStyleSheet("color: #94a3b8;")
        scanner_layout.addWidget(scanner_subtitle)

