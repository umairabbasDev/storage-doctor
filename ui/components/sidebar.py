"""
Sidebar component for USB Doctor PRO.
"""

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox
from PyQt6.QtGui import QFont


class Sidebar(QFrame):
    """Left sidebar with actions and device info component."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the sidebar UI."""
        sidebar_layout = QVBoxLayout(self)
        sidebar_layout.setSpacing(20)
        sidebar_layout.setContentsMargins(20, 25, 20, 25)
        
        # Logo/Title Section
        title_section = QFrame()
        title_section.setObjectName("titleSection")
        title_layout = QVBoxLayout(title_section)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(8)
        
        title_label = QLabel("USB Doctor")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #ffffff;")
        title_layout.addWidget(title_label)
        
        subtitle_label = QLabel("PRO")
        subtitle_font = QFont()
        subtitle_font.setPointSize(12)
        subtitle_font.setBold(True)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet("color: #a5b4fc;")
        title_layout.addWidget(subtitle_label)
        
        sidebar_layout.addWidget(title_section)
        sidebar_layout.addStretch()
        
        # Quick Actions Section
        actions_label = QLabel("Quick Actions")
        actions_label.setFont(QFont("", 11, QFont.Weight.Bold))
        actions_label.setStyleSheet("color: #cbd5e1; margin-top: 10px;")
        sidebar_layout.addWidget(actions_label)
        
        # Refresh button (Blue) with icon
        self.refresh_btn = QPushButton("⟳ Refresh Devices")
        self.refresh_btn.setMinimumHeight(50)
        self.refresh_btn.setObjectName("refreshBtn")
        sidebar_layout.addWidget(self.refresh_btn)
        
        sidebar_layout.addSpacing(10)
        
        # Device Actions Section (hidden initially)
        self.device_actions_container = QFrame()
        self.device_actions_container.setVisible(False)
        device_actions_layout = QVBoxLayout(self.device_actions_container)
        device_actions_layout.setSpacing(10)
        device_actions_layout.setContentsMargins(0, 0, 0, 0)
        
        device_actions_label = QLabel("Device Actions")
        device_actions_label.setFont(QFont("", 11, QFont.Weight.Bold))
        device_actions_label.setStyleSheet("color: #cbd5e1; margin-top: 10px;")
        device_actions_layout.addWidget(device_actions_label)
        
        # Unmount button (Yellow/Orange) with icon
        self.unmount_btn = QPushButton("⏏ Unmount")
        self.unmount_btn.setEnabled(False)
        self.unmount_btn.setMinimumHeight(50)
        self.unmount_btn.setObjectName("unmountBtn")
        device_actions_layout.addWidget(self.unmount_btn)
        
        # Format section
        format_label = QLabel("Format Device")
        format_label.setFont(QFont("", 10))
        format_label.setStyleSheet("color: #94a3b8; margin-top: 5px;")
        device_actions_layout.addWidget(format_label)
        
        format_combo_layout = QHBoxLayout()
        format_combo_layout.setSpacing(8)
        self.format_combo = QComboBox()
        self.format_combo.addItems(["exFAT", "FAT32", "NTFS", "EXT4"])
        self.format_combo.setMinimumHeight(45)
        self.format_combo.setObjectName("formatCombo")
        format_combo_layout.addWidget(self.format_combo)
        
        self.format_btn = QPushButton("⌧ Format")
        self.format_btn.setEnabled(False)
        self.format_btn.setMinimumHeight(45)
        self.format_btn.setObjectName("formatBtn")
        format_combo_layout.addWidget(self.format_btn)
        device_actions_layout.addLayout(format_combo_layout)
        
        # Restore capacity button (Green) with icon
        self.restore_btn = QPushButton("⚙ Restore Capacity")
        self.restore_btn.setEnabled(False)
        self.restore_btn.setMinimumHeight(50)
        self.restore_btn.setObjectName("restoreBtn")
        device_actions_layout.addWidget(self.restore_btn)
        
        # Bootable USB button (Red) with icon
        self.bootable_btn = QPushButton("▶ Bootable USB")
        self.bootable_btn.setEnabled(False)
        self.bootable_btn.setMinimumHeight(50)
        self.bootable_btn.setObjectName("bootableBtn")
        device_actions_layout.addWidget(self.bootable_btn)
        
        sidebar_layout.addWidget(self.device_actions_container)
        
        sidebar_layout.addStretch()
        
        # Device Info Panel (shown when device selected)
        self.device_info_frame = QFrame()
        self.device_info_frame.setObjectName("deviceInfoFrame")
        self.device_info_frame.setVisible(False)
        device_info_layout = QVBoxLayout(self.device_info_frame)
        device_info_layout.setContentsMargins(15, 15, 15, 15)
        device_info_layout.setSpacing(10)
        
        info_title = QLabel("Selected Device")
        info_title.setFont(QFont("", 11, QFont.Weight.Bold))
        info_title.setStyleSheet("color: #ffffff;")
        device_info_layout.addWidget(info_title)
        
        self.device_name_label = QLabel("—")
        self.device_name_label.setStyleSheet("color: #cbd5e1; font-size: 10pt;")
        device_info_layout.addWidget(self.device_name_label)
        
        self.device_path_label = QLabel("—")
        self.device_path_label.setStyleSheet("color: #94a3b8; font-size: 9pt;")
        device_info_layout.addWidget(self.device_path_label)
        
        self.device_size_label = QLabel("—")
        self.device_size_label.setStyleSheet("color: #94a3b8; font-size: 9pt;")
        device_info_layout.addWidget(self.device_size_label)
        
        sidebar_layout.addWidget(self.device_info_frame)

