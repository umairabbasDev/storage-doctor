"""
Main UI for USB Doctor PRO.
Modern dark theme PyQt6 interface for USB device management.
"""

import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QComboBox, QTextEdit, QLabel,
    QFileDialog, QMessageBox, QProgressDialog, QHeaderView,
    QAbstractItemView, QFrame, QSplitter
)
from PyQt6.QtCore import Qt, QTimer, pyqtSlot
from PyQt6.QtGui import QFont, QColor, QPalette
from device_manager import DeviceManager, USBDevice
from utils import CommandExecutor


class USBDoctorMainWindow(QMainWindow):
    """Main window for USB Doctor PRO application."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("USB Doctor PRO")
        self.setMinimumSize(1000, 700)
        
        # Initialize command executor with log callback
        self.executor = CommandExecutor(log_callback=self.log_to_gui)
        self.device_manager = DeviceManager(self.executor)
        self.device_manager.devices_updated.connect(self.update_device_table)
        
        # Current selected device
        self.selected_device = None
        
        # Setup UI
        self.setup_ui()
        self.apply_dark_theme()
        
        # Start device monitoring
        self.device_manager.start_monitoring()
        self.device_manager.refresh_devices()
        
        # Refresh timer for periodic updates
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.device_manager.refresh_devices)
        self.refresh_timer.start(5000)  # Refresh every 5 seconds
    
    def setup_ui(self):
        """Setup the user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Title
        title_label = QLabel("USB Doctor PRO")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Device table
        table_label = QLabel("Detected USB / External Storage Devices")
        table_label.setFont(QFont("", 10, QFont.Weight.Bold))
        main_layout.addWidget(table_label)
        
        self.device_table = QTableWidget()
        self.device_table.setColumnCount(5)
        self.device_table.setHorizontalHeaderLabels([
            "Name", "Path", "Size", "Mount Status", "Filesystem"
        ])
        self.device_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.device_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.device_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.device_table.horizontalHeader().setStretchLastSection(True)
        self.device_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.device_table.itemSelectionChanged.connect(self.on_device_selected)
        main_layout.addWidget(self.device_table)
        
        # Buttons layout
        buttons_layout = QHBoxLayout()
        
        # Refresh button
        self.refresh_btn = QPushButton("🔄 Refresh Devices")
        self.refresh_btn.clicked.connect(self.refresh_devices)
        self.refresh_btn.setMinimumHeight(35)
        buttons_layout.addWidget(self.refresh_btn)
        
        # Unmount button
        self.unmount_btn = QPushButton("⏏️ Unmount Selected")
        self.unmount_btn.clicked.connect(self.unmount_selected)
        self.unmount_btn.setEnabled(False)
        self.unmount_btn.setMinimumHeight(35)
        buttons_layout.addWidget(self.unmount_btn)
        
        # Format dropdown and button
        format_layout = QHBoxLayout()
        self.format_combo = QComboBox()
        self.format_combo.addItems(["exFAT", "FAT32", "NTFS", "EXT4"])
        self.format_combo.setMinimumHeight(35)
        format_layout.addWidget(self.format_combo)
        
        self.format_btn = QPushButton("💾 Format Device")
        self.format_btn.clicked.connect(self.format_selected)
        self.format_btn.setEnabled(False)
        self.format_btn.setMinimumHeight(35)
        format_layout.addWidget(self.format_btn)
        buttons_layout.addLayout(format_layout)
        
        # Restore capacity button
        self.restore_btn = QPushButton("🔧 Restore Full Capacity")
        self.restore_btn.clicked.connect(self.restore_capacity)
        self.restore_btn.setEnabled(False)
        self.restore_btn.setMinimumHeight(35)
        buttons_layout.addWidget(self.restore_btn)
        
        # Bootable USB button
        self.bootable_btn = QPushButton("💿 Create Bootable USB")
        self.bootable_btn.clicked.connect(self.create_bootable_usb)
        self.bootable_btn.setEnabled(False)
        self.bootable_btn.setMinimumHeight(35)
        buttons_layout.addWidget(self.bootable_btn)
        
        main_layout.addLayout(buttons_layout)
        
        # Log panel
        log_label = QLabel("Command Execution Log")
        log_label.setFont(QFont("", 10, QFont.Weight.Bold))
        main_layout.addWidget(log_label)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        self.log_text.setFont(QFont("Monospace", 9))
        main_layout.addWidget(self.log_text)
        
        # Initial log message
        self.log_to_gui("USB Doctor PRO initialized. Waiting for devices...", "INFO")
    
    def apply_dark_theme(self):
        """Apply a modern dark theme to the application."""
        dark_palette = QPalette()
        
        # Window colors
        dark_palette.setColor(QPalette.ColorRole.Window, QColor(30, 30, 30))
        dark_palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
        
        # Base colors
        dark_palette.setColor(QPalette.ColorRole.Base, QColor(40, 40, 40))
        dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(50, 50, 50))
        
        # Text colors
        dark_palette.setColor(QPalette.ColorRole.Text, QColor(255, 255, 255))
        dark_palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
        
        # Button colors
        dark_palette.setColor(QPalette.ColorRole.Button, QColor(60, 60, 60))
        dark_palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        
        # Highlight colors
        dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 120, 215))
        dark_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        
        # Tooltip colors
        dark_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(50, 50, 50))
        dark_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        
        self.setPalette(dark_palette)
        
        # Additional styling
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QTableWidget {
                background-color: #282828;
                color: #ffffff;
                gridline-color: #404040;
                border: 1px solid #404040;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #0078d7;
            }
            QHeaderView::section {
                background-color: #2d2d2d;
                color: #ffffff;
                padding: 5px;
                border: 1px solid #404040;
                font-weight: bold;
            }
            QPushButton {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 5px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
                border: 1px solid #666666;
            }
            QPushButton:pressed {
                background-color: #2a2a2a;
            }
            QPushButton:disabled {
                background-color: #2a2a2a;
                color: #888888;
                border: 1px solid #333333;
            }
            QComboBox {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 5px;
            }
            QComboBox:hover {
                border: 1px solid #666666;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3c3c3c;
                color: #ffffff;
                selection-background-color: #0078d7;
            }
            QTextEdit {
                background-color: #1e1e1e;
                color: #00ff00;
                border: 1px solid #404040;
                border-radius: 4px;
            }
            QLabel {
                color: #ffffff;
            }
        """)
    
    @pyqtSlot(list)
    def update_device_table(self, devices: list):
        """Update the device table with new device list."""
        self.device_table.setRowCount(len(devices))
        
        for row, device in enumerate(devices):
            self.device_table.setItem(row, 0, QTableWidgetItem(device.name))
            self.device_table.setItem(row, 1, QTableWidgetItem(device.path))
            self.device_table.setItem(row, 2, QTableWidgetItem(device.size))
            self.device_table.setItem(row, 3, QTableWidgetItem(device.mount_status))
            self.device_table.setItem(row, 4, QTableWidgetItem(device.filesystem))
        
        # Store devices for later reference
        self.devices = devices
    
    def on_device_selected(self):
        """Handle device selection in table."""
        selected_rows = self.device_table.selectedIndexes()
        if not selected_rows:
            self.selected_device = None
            self.unmount_btn.setEnabled(False)
            self.format_btn.setEnabled(False)
            self.restore_btn.setEnabled(False)
            self.bootable_btn.setEnabled(False)
            return
        
        row = selected_rows[0].row()
        if row < len(self.devices):
            self.selected_device = self.devices[row]
            self.unmount_btn.setEnabled(True)
            self.format_btn.setEnabled(True)
            self.restore_btn.setEnabled(True)
            self.bootable_btn.setEnabled(True)
    
    def refresh_devices(self):
        """Manually refresh the device list."""
        self.device_manager.refresh_devices()
        self.log_to_gui("Device list refreshed", "INFO")
    
    def unmount_selected(self):
        """Unmount the selected device."""
        if not self.selected_device:
            return
        
        # Confirm dialog
        reply = QMessageBox.question(
            self,
            "Confirm Unmount",
            f"Are you sure you want to unmount {self.selected_device.path}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, message = self.device_manager.unmount_device(self.selected_device.path)
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)
            
            # Refresh device list
            QTimer.singleShot(1000, self.device_manager.refresh_devices)
    
    def format_selected(self):
        """Format the selected device."""
        if not self.selected_device:
            return
        
        filesystem = self.format_combo.currentText()
        
        # Confirm dialog
        reply = QMessageBox.warning(
            self,
            "Confirm Format",
            f"WARNING: This will erase all data on {self.selected_device.path}!\n\n"
            f"Format as {filesystem}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Show progress dialog
            progress = QProgressDialog("Formatting device...", None, 0, 0, self)
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setCancelButton(None)
            progress.show()
            
            success, message = self.device_manager.format_device(
                self.selected_device.path,
                filesystem
            )
            
            progress.close()
            
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)
            
            # Refresh device list
            QTimer.singleShot(2000, self.device_manager.refresh_devices)
    
    def restore_capacity(self):
        """Restore full capacity of the selected device."""
        if not self.selected_device:
            return
        
        # Confirm dialog
        reply = QMessageBox.warning(
            self,
            "Confirm Restore Capacity",
            f"WARNING: This will delete all partitions and data on {self.selected_device.path}!\n\n"
            "A new partition will be created and formatted as FAT32.\n\n"
            "Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Show progress dialog
            progress = QProgressDialog("Restoring full capacity...", None, 0, 0, self)
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setCancelButton(None)
            progress.show()
            
            success, message = self.device_manager.restore_full_capacity(
                self.selected_device.path
            )
            
            progress.close()
            
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)
            
            # Refresh device list
            QTimer.singleShot(2000, self.device_manager.refresh_devices)
    
    def create_bootable_usb(self):
        """Create a bootable USB from an ISO file."""
        if not self.selected_device:
            return
        
        # Select ISO file
        iso_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select ISO File",
            os.path.expanduser("~"),
            "ISO Files (*.iso);;All Files (*)"
        )
        
        if not iso_path:
            return
        
        # Confirm dialog
        reply = QMessageBox.warning(
            self,
            "Confirm Create Bootable USB",
            f"WARNING: This will erase all data on {self.selected_device.path}!\n\n"
            f"Write {os.path.basename(iso_path)} to {self.selected_device.path}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Show progress dialog
            progress = QProgressDialog(
                f"Writing ISO to {self.selected_device.path}...\nThis may take several minutes.",
                None, 0, 0, self
            )
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setCancelButton(None)
            progress.show()
            
            success, message = self.device_manager.create_bootable_usb(
                self.selected_device.path,
                iso_path
            )
            
            progress.close()
            
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)
            
            # Refresh device list
            QTimer.singleShot(2000, self.device_manager.refresh_devices)
    
    def log_to_gui(self, message: str, level: str = "INFO"):
        """Log a message to the GUI log panel."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Color coding based on level
        if level == "ERROR":
            color = "#ff4444"
        elif level == "WARNING":
            color = "#ffaa00"
        else:
            color = "#00ff00"
        
        formatted_message = f'<span style="color: {color}">[{timestamp}] {message}</span>'
        self.log_text.append(formatted_message)
        
        # Auto-scroll to bottom
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def closeEvent(self, event):
        """Handle window close event."""
        self.device_manager.stop_monitoring()
        event.accept()

