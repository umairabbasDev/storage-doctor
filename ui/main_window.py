"""
Main window for USB Doctor PRO.
"""

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QSplitter, QMessageBox, QProgressDialog, QFileDialog
)
from PyQt6.QtCore import Qt, QTimer, pyqtSlot
from core import DeviceManager
from utils import CommandExecutor
from .components import Sidebar, ScannerScreen, DeviceTable, LogPanel
from .theme import apply_modern_theme
from .animations import AnimationManager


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
        
        # Operation tracking
        self.operation_in_progress = False
        self.current_operation = None
        self.progress_dialog = None
        
        # Setup UI
        self.setup_ui()
        apply_modern_theme(self)
        
        # Make scanner_icon accessible for animations
        self.scanner_icon = self.scanner_screen.scanner_icon
        
        # Setup animations
        self.animation_manager = AnimationManager(self)
        self.animation_manager.setup_animations()
        
        # Start device monitoring
        self.device_manager.start_monitoring()
        
        # Initial device scan
        self.device_manager.refresh_devices()
        
        # Refresh timer for periodic updates (will be stopped once devices are found)
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.device_manager.refresh_devices)
        # Start auto-scanning when on scanner page (every 3 seconds)
        self.refresh_timer.start(3000)  # Scan every 3 seconds while on scanner page
    
    def setup_ui(self):
        """Setup the modern restructured user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout - will switch between scanner and full UI
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Scanner screen (shown initially - full screen)
        self.scanner_screen = ScannerScreen()
        main_layout.addWidget(self.scanner_screen)
        
        # Full UI container (hidden initially)
        self.full_ui_container = QWidget()
        self.full_ui_container.setVisible(False)
        full_ui_layout = QHBoxLayout(self.full_ui_container)
        full_ui_layout.setSpacing(0)
        full_ui_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left Sidebar
        self.sidebar = Sidebar()
        self.sidebar.setFixedWidth(280)
        self.sidebar.refresh_btn.clicked.connect(self.refresh_devices)
        self.sidebar.unmount_btn.clicked.connect(self.unmount_selected)
        self.sidebar.format_btn.clicked.connect(self.format_selected)
        self.sidebar.restore_btn.clicked.connect(self.restore_capacity)
        self.sidebar.bootable_btn.clicked.connect(self.create_bootable_usb)
        full_ui_layout.addWidget(self.sidebar)
        
        # Right Content Area with Splitter
        content_splitter = QSplitter(Qt.Orientation.Vertical)
        content_splitter.setObjectName("contentSplitter")
        
        # Top: Device Table Section
        self.device_table = DeviceTable()
        self.device_table.device_table.itemSelectionChanged.connect(self.on_device_selected)
        # Make status_label accessible for animations
        self.status_label = self.device_table.status_label
        content_splitter.addWidget(self.device_table)
        
        # Bottom: Log Section (collapsible)
        self.log_panel = LogPanel()
        self.log_panel.clear_log_btn.clicked.connect(lambda: self.log_panel.clear())
        content_splitter.addWidget(self.log_panel)
        
        # Set splitter sizes (70% for devices, 30% for log)
        content_splitter.setSizes([700, 300])
        
        full_ui_layout.addWidget(content_splitter)
        main_layout.addWidget(self.full_ui_container)
        
        # Initial log message
        self.log_to_gui("USB Doctor PRO initialized. Waiting for devices...", "INFO")
    
    @pyqtSlot(list)
    def update_device_table(self, devices: list):
        """Update the device table with new device list."""
        has_devices = len(devices) > 0
        
        if has_devices:
            # Switch to full UI view
            self.scanner_screen.setVisible(False)
            self.full_ui_container.setVisible(True)
            
            # Show table and actions
            self.sidebar.device_actions_container.setVisible(True)
            
            # Update table
            self.device_table.update_devices(devices)
            
            # Stop scanner animation and auto-refresh timer
            if hasattr(self, 'scanner_timer'):
                self.scanner_timer.stop()
            if hasattr(self, 'refresh_timer') and self.refresh_timer.isActive():
                self.refresh_timer.stop()
                self.log_to_gui("Devices found. Auto-scanning stopped.", "INFO")
        else:
            # Switch to scanner view
            self.scanner_screen.setVisible(True)
            self.full_ui_container.setVisible(False)
            
            # Start scanner animation and auto-refresh timer
            self.animation_manager.start_scanner_animation()
            
            # Start/restart auto-scanning when on scanner page
            if hasattr(self, 'refresh_timer'):
                if not self.refresh_timer.isActive():
                    self.refresh_timer.start(3000)  # Scan every 3 seconds
                    self.log_to_gui("Auto-scanning started. Scanning for devices...", "INFO")
        
        # Store devices for later reference
        self.devices = devices
    
    def on_device_selected(self):
        """Handle device selection in table."""
        selected_rows = self.device_table.device_table.selectedIndexes()
        if not selected_rows:
            self.selected_device = None
            self.sidebar.unmount_btn.setEnabled(False)
            self.sidebar.format_btn.setEnabled(False)
            self.sidebar.restore_btn.setEnabled(False)
            self.sidebar.bootable_btn.setEnabled(False)
            self.animation_manager.animate_device_info_hide()
            return
        
        row = selected_rows[0].row()
        if row < len(self.devices):
            self.selected_device = self.devices[row]
            self.sidebar.unmount_btn.setEnabled(True)
            self.sidebar.format_btn.setEnabled(True)
            self.sidebar.restore_btn.setEnabled(True)
            self.sidebar.bootable_btn.setEnabled(True)
            
            # Update device info panel with animation
            self.sidebar.device_name_label.setText(f"◉ {self.selected_device.name}")
            self.sidebar.device_path_label.setText(f"Path: {self.selected_device.path}")
            self.sidebar.device_size_label.setText(f"Size: {self.selected_device.size}")
            self.animation_manager.animate_device_info_show()
    
    def refresh_devices(self):
        """Manually refresh the device list with animation."""
        self.animation_manager.animate_refresh_button()
        self.log_to_gui("Manual scan triggered...", "INFO")
        self.device_manager.refresh_devices()
        
        # Auto-refresh timer will continue running if on scanner page
        # The udev monitor will also detect device add/remove events
    
    def unmount_selected(self):
        """Unmount the selected device."""
        if not self.selected_device:
            return
        
        # Check if another operation is in progress
        if self.operation_in_progress:
            QMessageBox.warning(
                self,
                "Operation in Progress",
                "Please wait for the current operation to complete before unmounting.",
                QMessageBox.StandardButton.Ok
            )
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
            # Mark operation as in progress (unmount is quick, but track it anyway)
            self.operation_in_progress = True
            self.current_operation = f"Unmounting {self.selected_device.path}"
            
            try:
                success, message = self.device_manager.unmount_device(self.selected_device.path)
                if success:
                    QMessageBox.information(self, "Success", message)
                else:
                    QMessageBox.critical(self, "Error", message)
                
                # Refresh device list
                QTimer.singleShot(1000, self.device_manager.refresh_devices)
            finally:
                # Always reset operation status
                self.operation_in_progress = False
                self.current_operation = None
    
    def format_selected(self):
        """Format the selected device."""
        if not self.selected_device:
            return
        
        # Check if another operation is in progress
        if self.operation_in_progress:
            QMessageBox.warning(
                self,
                "Operation in Progress",
                "Please wait for the current operation to complete before starting a new one.",
                QMessageBox.StandardButton.Ok
            )
            return
        
        filesystem = self.sidebar.format_combo.currentText()
        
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
            # Mark operation as in progress
            self.operation_in_progress = True
            self.current_operation = f"Formatting {self.selected_device.path} as {filesystem}"
            
            # Show progress dialog
            self.progress_dialog = QProgressDialog("Formatting device...", None, 0, 0, self)
            self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
            self.progress_dialog.setCancelButton(None)
            self.progress_dialog.show()
            
            try:
                success, message = self.device_manager.format_device(
                    self.selected_device.path,
                    filesystem
                )
                
                self.progress_dialog.close()
                self.progress_dialog = None
                
                if success:
                    QMessageBox.information(self, "Success", message)
                else:
                    QMessageBox.critical(self, "Error", message)
                
                # Refresh device list
                QTimer.singleShot(2000, self.device_manager.refresh_devices)
            finally:
                # Always reset operation status
                self.operation_in_progress = False
                self.current_operation = None
                if self.progress_dialog:
                    self.progress_dialog.close()
                    self.progress_dialog = None
    
    def restore_capacity(self):
        """Restore full capacity of the selected device."""
        if not self.selected_device:
            return
        
        # Check if another operation is in progress
        if self.operation_in_progress:
            QMessageBox.warning(
                self,
                "Operation in Progress",
                "Please wait for the current operation to complete before starting a new one.",
                QMessageBox.StandardButton.Ok
            )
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
            # Mark operation as in progress
            self.operation_in_progress = True
            self.current_operation = f"Restoring full capacity of {self.selected_device.path}"
            
            # Show progress dialog
            self.progress_dialog = QProgressDialog("Restoring full capacity...", None, 0, 0, self)
            self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
            self.progress_dialog.setCancelButton(None)
            self.progress_dialog.show()
            
            try:
                success, message = self.device_manager.restore_full_capacity(
                    self.selected_device.path
                )
                
                self.progress_dialog.close()
                self.progress_dialog = None
                
                if success:
                    QMessageBox.information(self, "Success", message)
                else:
                    QMessageBox.critical(self, "Error", message)
                
                # Refresh device list
                QTimer.singleShot(2000, self.device_manager.refresh_devices)
            finally:
                # Always reset operation status
                self.operation_in_progress = False
                self.current_operation = None
                if self.progress_dialog:
                    self.progress_dialog.close()
                    self.progress_dialog = None
    
    def create_bootable_usb(self):
        """Create a bootable USB from an ISO file."""
        if not self.selected_device:
            return
        
        # Check if another operation is in progress
        if self.operation_in_progress:
            QMessageBox.warning(
                self,
                "Operation in Progress",
                "Please wait for the current operation to complete before starting a new one.",
                QMessageBox.StandardButton.Ok
            )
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
            # Mark operation as in progress
            self.operation_in_progress = True
            self.current_operation = f"Creating bootable USB from {os.path.basename(iso_path)}"
            
            # Show progress dialog
            self.progress_dialog = QProgressDialog(
                f"Writing ISO to {self.selected_device.path}...\nThis may take several minutes.",
                None, 0, 0, self
            )
            self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
            self.progress_dialog.setCancelButton(None)
            self.progress_dialog.show()
            
            try:
                success, message = self.device_manager.create_bootable_usb(
                    self.selected_device.path,
                    iso_path
                )
                
                self.progress_dialog.close()
                self.progress_dialog = None
                
                if success:
                    QMessageBox.information(self, "Success", message)
                else:
                    QMessageBox.critical(self, "Error", message)
                
                # Refresh device list
                QTimer.singleShot(2000, self.device_manager.refresh_devices)
            finally:
                # Always reset operation status
                self.operation_in_progress = False
                self.current_operation = None
                if self.progress_dialog:
                    self.progress_dialog.close()
                    self.progress_dialog = None
    
    def log_to_gui(self, message: str, level: str = "INFO"):
        """Log a message to the GUI log panel."""
        self.log_panel.log(message, level)
    
    def closeEvent(self, event):
        """Handle window close event."""
        # Check if any operation is in progress
        if self.operation_in_progress:
            reply = QMessageBox.warning(
                self,
                "Operation in Progress",
                f"A device operation is currently running:\n\n"
                f"{self.current_operation}\n\n"
                "Closing the application now may interrupt this operation and could\n"
                "leave your device in an inconsistent state.\n\n"
                "Do you want to close anyway?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.No:
                # User chose to cancel closing
                event.ignore()
                return
        
        # Stop all animations
        self.animation_manager.stop_all_animations()
        
        # Close progress dialog if still open
        if self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None
        
        self.device_manager.stop_monitoring()
        event.accept()

