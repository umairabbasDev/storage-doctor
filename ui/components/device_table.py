"""
Device table component for USB Doctor PRO.
"""

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class DeviceTable(QFrame):
    """Main device table section component."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("deviceSection")
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the device table UI."""
        device_layout = QVBoxLayout(self)
        device_layout.setSpacing(20)
        device_layout.setContentsMargins(25, 25, 25, 25)
        
        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(15)
        
        title_label = QLabel("◉ USB & External Storage Devices")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #1a1a1a;")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Status indicator with animated dot
        self.status_label = QLabel("● Ready")
        self.status_label.setFont(QFont("", 10))
        self.status_label.setStyleSheet("color: #10b981; font-weight: bold;")
        self.status_label.setObjectName("statusLabel")
        header_layout.addWidget(self.status_label)
        
        device_layout.addLayout(header_layout)
        
        # Device table (hidden initially)
        table_card = QFrame()
        table_card.setObjectName("tableCard")
        table_card.setVisible(False)
        self.table_card = table_card
        table_card_layout = QVBoxLayout(table_card)
        table_card_layout.setContentsMargins(20, 20, 20, 20)
        table_card_layout.setSpacing(0)
        
        self.device_table = QTableWidget()
        self.device_table.setColumnCount(5)
        self.device_table.setHorizontalHeaderLabels([
            "Device Name", "Path", "Size", "Status", "Filesystem"
        ])
        self.device_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.device_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.device_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.device_table.horizontalHeader().setStretchLastSection(True)
        self.device_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.device_table.setAlternatingRowColors(True)
        
        # Enable vertical header (row numbers)
        self.device_table.verticalHeader().setVisible(True)
        self.device_table.verticalHeader().setDefaultSectionSize(45)  # Set proper row height
        self.device_table.verticalHeader().setMinimumSectionSize(40)  # Minimum height
        self.device_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.device_table.verticalHeader().setMinimumWidth(50)
        self.device_table.verticalHeader().setMaximumWidth(50)
        
        # Style the vertical header
        self.device_table.verticalHeader().setStyleSheet("""
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f3f4f6, stop:1 #e5e7eb);
                color: #6b7280;
                padding: 12px 8px;
                border: none;
                border-right: 1px solid #e5e7eb;
                font-weight: bold;
                font-size: 10pt;
                text-align: center;
            }
        """)
        
        table_card_layout.addWidget(self.device_table)
        
        device_layout.addWidget(table_card)
    
    def update_devices(self, devices):
        """Update the device table with new device list."""
        has_devices = len(devices) > 0
        
        if has_devices:
            # Show table
            self.table_card.setVisible(True)
            
            # Update table
            self.device_table.setRowCount(len(devices))
            
            for row, device in enumerate(devices):
                # Set row number (starts from 1, not 0)
                self.device_table.setVerticalHeaderItem(row, QTableWidgetItem(str(row + 1)))
                
                # Set table items
                self.device_table.setItem(row, 0, QTableWidgetItem(device.name))
                self.device_table.setItem(row, 1, QTableWidgetItem(device.path))
                self.device_table.setItem(row, 2, QTableWidgetItem(device.size))
                self.device_table.setItem(row, 3, QTableWidgetItem(device.mount_status))
                self.device_table.setItem(row, 4, QTableWidgetItem(device.filesystem))
                
                # Ensure proper row height (45px) so numbers don't get squished
                self.device_table.setRowHeight(row, 45)
            
            # Update status
            self.status_label.setText(f"● {len(devices)} Device(s) Found")
            self.status_label.setStyleSheet("color: #10b981; font-weight: bold;")
        else:
            # Hide table
            self.table_card.setVisible(False)
            self.status_label.setText("● Ready")
            self.status_label.setStyleSheet("color: #10b981; font-weight: bold;")

