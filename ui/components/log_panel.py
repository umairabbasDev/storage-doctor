"""
Log panel component for USB Doctor PRO.
"""

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit
from PyQt6.QtGui import QFont


class LogPanel(QFrame):
    """Log panel section component."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("logSection")
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the log panel UI."""
        log_layout = QVBoxLayout(self)
        log_layout.setSpacing(15)
        log_layout.setContentsMargins(25, 25, 25, 25)
        
        # Log header
        log_header = QHBoxLayout()
        
        log_title = QLabel("▣ Activity Log")
        log_title.setFont(QFont("", 16, QFont.Weight.Bold))
        log_title.setStyleSheet("color: #1a1a1a;")
        log_header.addWidget(log_title)
        
        log_header.addStretch()
        
        self.clear_log_btn = QPushButton("Clear")
        self.clear_log_btn.setObjectName("clearLogBtn")
        self.clear_log_btn.setMaximumWidth(80)
        log_header.addWidget(self.clear_log_btn)
        
        log_layout.addLayout(log_header)
        
        # Log text area
        log_card = QFrame()
        log_card.setObjectName("logCard")
        log_card_layout = QVBoxLayout(log_card)
        log_card_layout.setContentsMargins(15, 15, 15, 15)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Monospace", 9))
        self.log_text.setObjectName("logText")
        log_card_layout.addWidget(self.log_text)
        
        log_layout.addWidget(log_card)
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message to the GUI log panel."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Modern color coding based on level with better shades
        if level == "ERROR":
            color = "#ef4444"  # Red
        elif level == "WARNING":
            color = "#f59e0b"  # Yellow/Orange
        else:
            color = "#10b981"  # Green
        
        formatted_message = f'<span style="color: {color}; font-weight: 500;">[{timestamp}] {message}</span>'
        self.log_text.append(formatted_message)
        
        # Auto-scroll to bottom
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def clear(self):
        """Clear the log text."""
        self.log_text.clear()

