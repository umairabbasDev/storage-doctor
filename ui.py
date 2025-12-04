"""
Main UI for USB Doctor PRO.
Modern white theme PyQt6 interface for USB device management.
"""

import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QComboBox, QTextEdit, QLabel,
    QFileDialog, QMessageBox, QProgressDialog, QHeaderView,
    QAbstractItemView, QFrame, QSplitter, QScrollArea, QGridLayout,
    QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSlot, QSize, QPropertyAnimation, QEasingCurve, pyqtProperty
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
        
        # Operation tracking
        self.operation_in_progress = False
        self.current_operation = None
        self.progress_dialog = None
        
        # Animation properties
        self.animations = {}
        self.refresh_rotation = 0
        
        # Setup UI
        self.setup_ui()
        self.apply_modern_theme()
        self.setup_animations()
        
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
        self.scanner_screen = self.create_scanner_screen()
        main_layout.addWidget(self.scanner_screen)
        
        # Full UI container (hidden initially)
        self.full_ui_container = QWidget()
        self.full_ui_container.setVisible(False)
        full_ui_layout = QHBoxLayout(self.full_ui_container)
        full_ui_layout.setSpacing(0)
        full_ui_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left Sidebar
        sidebar = self.create_sidebar()
        sidebar.setFixedWidth(280)
        full_ui_layout.addWidget(sidebar)
        
        # Right Content Area with Splitter
        content_splitter = QSplitter(Qt.Orientation.Vertical)
        content_splitter.setObjectName("contentSplitter")
        
        # Top: Device Table Section
        device_section = self.create_device_section()
        content_splitter.addWidget(device_section)
        
        # Bottom: Log Section (collapsible)
        log_section = self.create_log_section()
        content_splitter.addWidget(log_section)
        
        # Set splitter sizes (70% for devices, 30% for log)
        content_splitter.setSizes([700, 300])
        
        full_ui_layout.addWidget(content_splitter)
        main_layout.addWidget(self.full_ui_container)
        
        # Initial log message
        self.log_to_gui("USB Doctor PRO initialized. Waiting for devices...", "INFO")
    
    def create_sidebar(self):
        """Create the left sidebar with actions and device info."""
        sidebar_frame = QFrame()
        sidebar_frame.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar_frame)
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
        self.refresh_btn.clicked.connect(self.refresh_devices)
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
        self.unmount_btn.clicked.connect(self.unmount_selected)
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
        self.format_btn.clicked.connect(self.format_selected)
        self.format_btn.setEnabled(False)
        self.format_btn.setMinimumHeight(45)
        self.format_btn.setObjectName("formatBtn")
        format_combo_layout.addWidget(self.format_btn)
        device_actions_layout.addLayout(format_combo_layout)
        
        # Restore capacity button (Green) with icon
        self.restore_btn = QPushButton("⚙ Restore Capacity")
        self.restore_btn.clicked.connect(self.restore_capacity)
        self.restore_btn.setEnabled(False)
        self.restore_btn.setMinimumHeight(50)
        self.restore_btn.setObjectName("restoreBtn")
        device_actions_layout.addWidget(self.restore_btn)
        
        # Bootable USB button (Red) with icon
        self.bootable_btn = QPushButton("▶ Bootable USB")
        self.bootable_btn.clicked.connect(self.create_bootable_usb)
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
        
        return sidebar_frame
    
    def create_scanner_screen(self):
        """Create the full-screen scanner view."""
        scanner_widget = QWidget()
        scanner_widget.setObjectName("scannerScreen")
        scanner_layout = QVBoxLayout(scanner_widget)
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
        
        return scanner_widget
    
    def create_device_section(self):
        """Create the main device table section."""
        device_frame = QFrame()
        device_frame.setObjectName("deviceSection")
        device_layout = QVBoxLayout(device_frame)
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
        self.device_table.itemSelectionChanged.connect(self.on_device_selected)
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
        
        return device_frame
    
    def create_log_section(self):
        """Create the log panel section."""
        log_frame = QFrame()
        log_frame.setObjectName("logSection")
        log_layout = QVBoxLayout(log_frame)
        log_layout.setSpacing(15)
        log_layout.setContentsMargins(25, 25, 25, 25)
        
        # Log header
        log_header = QHBoxLayout()
        
        log_title = QLabel("▣ Activity Log")
        log_title.setFont(QFont("", 16, QFont.Weight.Bold))
        log_title.setStyleSheet("color: #1a1a1a;")
        log_header.addWidget(log_title)
        
        log_header.addStretch()
        
        clear_log_btn = QPushButton("Clear")
        clear_log_btn.setObjectName("clearLogBtn")
        clear_log_btn.setMaximumWidth(80)
        clear_log_btn.clicked.connect(lambda: self.log_text.clear())
        log_header.addWidget(clear_log_btn)
        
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
        
        return log_frame
    
    def apply_modern_theme(self):
        """Apply a modern white theme with rounded corners and colorful accents."""
        # Set white palette
        white_palette = QPalette()
        
        # Window colors - white theme
        white_palette.setColor(QPalette.ColorRole.Window, QColor(250, 250, 252))
        white_palette.setColor(QPalette.ColorRole.WindowText, QColor(26, 26, 26))
        
        # Base colors
        white_palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        white_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(248, 248, 250))
        
        # Text colors
        white_palette.setColor(QPalette.ColorRole.Text, QColor(26, 26, 26))
        white_palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 255, 255))
        
        # Button colors
        white_palette.setColor(QPalette.ColorRole.Button, QColor(255, 255, 255))
        white_palette.setColor(QPalette.ColorRole.ButtonText, QColor(26, 26, 26))
        
        # Highlight colors - blue
        white_palette.setColor(QPalette.ColorRole.Highlight, QColor(59, 130, 246))
        white_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        
        # Tooltip colors
        white_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
        white_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(26, 26, 26))
        
        self.setPalette(white_palette)
        
        # Modern restructured theme with sidebar and improved layout - Soft & Modern
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8fafc;
            }
            
            /* Sidebar styling - Softer gradient */
            QFrame#sidebar {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #818cf8);
                border: none;
            }
            
            /* Scanner screen - Full white background */
            QWidget#scannerScreen {
                background-color: #ffffff;
                border: none;
            }
            
            QLabel#scannerIcon {
                color: #3b82f6;
            }
            
            QFrame#titleSection {
                background: transparent;
                border: none;
            }
            
            QFrame#deviceInfoFrame {
                background-color: rgba(255, 255, 255, 0.15);
                border-radius: 16px;
                border: 1px solid rgba(255, 255, 255, 0.3);
            }
            
            /* Content sections */
            QFrame#deviceSection {
                background-color: #f5f7fa;
                border: none;
            }
            
            QFrame#logSection {
                background-color: #f5f7fa;
                border: none;
            }
            
            QFrame#tableCard {
                background-color: #ffffff;
                border-radius: 16px;
                border: none;
            }
            
            /* Ensure table widget corners are properly rounded */
            QFrame#tableCard QTableWidget {
                border-radius: 12px;
                background-color: #ffffff;
            }
            
            /* Fix for black corners in table - corner button */
            QTableWidget::corner {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3b82f6, stop:1 #2563eb);
                border-top-left-radius: 12px;
                border: none;
            }
            
            /* Table viewport to ensure proper background */
            QTableWidget::viewport {
                background-color: #ffffff;
            }
            
            /* Ensure header view has transparent background */
            QTableWidget QHeaderView {
                background-color: transparent;
            }
            
            QFrame#logCard {
                background-color: #ffffff;
                border-radius: 16px;
                border: none;
            }
            
            /* Splitter styling */
            QSplitter#contentSplitter::handle {
                background-color: #e5e7eb;
                height: 3px;
            }
            
            QSplitter#contentSplitter::handle:hover {
                background-color: #3b82f6;
            }
            
            /* Modern table styling - Softer colors */
            QTableWidget {
                background-color: #ffffff;
                color: #1a1a1a;
                gridline-color: #e2e8f0;
                border: none;
                border-radius: 16px;
                selection-background-color: #e0f2fe;
                selection-color: #0c4a6e;
                alternate-background-color: #f8fafc;
            }
            
            QTableWidget::item {
                padding: 12px;
                border: none;
                background-color: transparent;
            }
            
            QTableWidget::item:selected {
                background-color: #dbeafe;
                color: #1e40af;
            }
            
            QTableWidget::item:hover {
                background-color: #f0f9ff;
                transition: background-color 0.2s ease;
            }
            
            /* Header view styling */
            QHeaderView {
                background-color: transparent;
                border: none;
            }
            
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #60a5fa, stop:1 #3b82f6);
                color: #ffffff;
                padding: 14px;
                border: none;
                border-radius: 0px;
                font-weight: 600;
                font-size: 11pt;
            }
            
            QHeaderView::section:first {
                border-top-left-radius: 12px;
            }
            
            QHeaderView::section:last {
                border-top-right-radius: 12px;
            }
            
            /* Ensure header corners are properly rounded */
            QTableWidget QHeaderView::section:first {
                border-top-left-radius: 12px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3b82f6, stop:1 #2563eb);
            }
            
            QTableWidget QHeaderView::section:last {
                border-top-right-radius: 12px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3b82f6, stop:1 #2563eb);
            }
            
            
            /* Sidebar buttons - Softer, more modern */
            QPushButton#refreshBtn {
                background: rgba(255, 255, 255, 0.12);
                color: #ffffff;
                border: 1.5px solid rgba(255, 255, 255, 0.25);
                border-radius: 14px;
                padding: 12px 20px;
                font-weight: 600;
                font-size: 11pt;
                text-align: left;
            }
            
            QPushButton#refreshBtn:hover {
                background: rgba(255, 255, 255, 0.22);
                border: 1.5px solid rgba(255, 255, 255, 0.4);
                transform: translateY(-1px);
            }
            
            QPushButton#refreshBtn:pressed {
                background: rgba(255, 255, 255, 0.3);
                transform: translateY(0px);
            }
            
            /* Sidebar action buttons - Softer colors */
            QPushButton#unmountBtn {
                background: rgba(251, 191, 36, 0.18);
                color: #ffffff;
                border: 1.5px solid rgba(251, 191, 36, 0.35);
                border-radius: 14px;
                padding: 12px 20px;
                font-weight: 600;
                font-size: 11pt;
                text-align: left;
            }
            
            QPushButton#unmountBtn:hover {
                background: rgba(251, 191, 36, 0.28);
                border: 1.5px solid rgba(251, 191, 36, 0.5);
                transform: translateY(-1px);
            }
            
            QPushButton#unmountBtn:pressed {
                background: rgba(251, 191, 36, 0.38);
                transform: translateY(0px);
            }
            
            QPushButton#unmountBtn:disabled {
                background: rgba(255, 255, 255, 0.05);
                color: #94a3b8;
                border: 1.5px solid rgba(255, 255, 255, 0.1);
            }
            
            QPushButton#restoreBtn {
                background: rgba(16, 185, 129, 0.18);
                color: #ffffff;
                border: 1.5px solid rgba(16, 185, 129, 0.35);
                border-radius: 14px;
                padding: 12px 20px;
                font-weight: 600;
                font-size: 11pt;
                text-align: left;
            }
            
            QPushButton#restoreBtn:hover {
                background: rgba(16, 185, 129, 0.28);
                border: 1.5px solid rgba(16, 185, 129, 0.5);
                transform: translateY(-1px);
            }
            
            QPushButton#restoreBtn:pressed {
                background: rgba(16, 185, 129, 0.38);
                transform: translateY(0px);
            }
            
            QPushButton#restoreBtn:disabled {
                background: rgba(255, 255, 255, 0.05);
                color: #94a3b8;
                border: 1.5px solid rgba(255, 255, 255, 0.1);
            }
            
            QPushButton#bootableBtn {
                background: rgba(239, 68, 68, 0.18);
                color: #ffffff;
                border: 1.5px solid rgba(239, 68, 68, 0.35);
                border-radius: 14px;
                padding: 12px 20px;
                font-weight: 600;
                font-size: 11pt;
                text-align: left;
            }
            
            QPushButton#bootableBtn:hover {
                background: rgba(239, 68, 68, 0.28);
                border: 1.5px solid rgba(239, 68, 68, 0.5);
                transform: translateY(-1px);
            }
            
            QPushButton#bootableBtn:pressed {
                background: rgba(239, 68, 68, 0.38);
                transform: translateY(0px);
            }
            
            QPushButton#bootableBtn:disabled {
                background: rgba(255, 255, 255, 0.05);
                color: #94a3b8;
                border: 1.5px solid rgba(255, 255, 255, 0.1);
            }
            
            QPushButton#formatBtn {
                background: rgba(139, 92, 246, 0.18);
                color: #ffffff;
                border: 1.5px solid rgba(139, 92, 246, 0.35);
                border-radius: 14px;
                padding: 12px 20px;
                font-weight: 600;
                font-size: 11pt;
            }
            
            QPushButton#formatBtn:hover {
                background: rgba(139, 92, 246, 0.28);
                border: 1.5px solid rgba(139, 92, 246, 0.5);
                transform: translateY(-1px);
            }
            
            QPushButton#formatBtn:pressed {
                background: rgba(139, 92, 246, 0.38);
                transform: translateY(0px);
            }
            
            QPushButton#formatBtn:disabled {
                background: rgba(255, 255, 255, 0.05);
                color: #94a3b8;
                border: 1.5px solid rgba(255, 255, 255, 0.1);
            }
            
            QPushButton#clearLogBtn {
                background-color: #ffffff;
                color: #3b82f6;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                padding: 6px 15px;
                font-weight: bold;
                font-size: 10pt;
            }
            
            QPushButton#clearLogBtn:hover {
                background-color: #f0f9ff;
                border: 2px solid #3b82f6;
                transform: scale(1.05);
            }
            
            QPushButton#clearLogBtn:pressed {
                transform: scale(0.98);
            }
            
            /* Smooth transitions for buttons */
            QPushButton {
                transition: background-color 0.2s ease, border-color 0.2s ease;
            }
            
            /* Table row hover with smooth transition */
            QTableWidget::item {
                transition: background-color 0.15s ease;
            }
            
            /* Device info frame smooth appearance */
            QFrame#deviceInfoFrame {
                transition: opacity 0.3s ease;
            }
            
            /* ComboBox styling for sidebar */
            QComboBox#formatCombo {
                background-color: rgba(255, 255, 255, 0.12);
                color: #ffffff;
                border: 1.5px solid rgba(255, 255, 255, 0.25);
                border-radius: 14px;
                padding: 10px 15px;
                font-size: 11pt;
                font-weight: 500;
            }
            
            QComboBox#formatCombo:hover {
                background-color: rgba(255, 255, 255, 0.2);
                border: 1.5px solid rgba(255, 255, 255, 0.4);
            }
            
            QComboBox#formatCombo::drop-down {
                border: none;
                border-top-right-radius: 12px;
                border-bottom-right-radius: 12px;
                padding-right: 10px;
                background-color: transparent;
            }
            
            QComboBox#formatCombo::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #ffffff;
                width: 0;
                height: 0;
            }
            
            QComboBox QAbstractItemView {
                background-color: #4f46e5;
                color: #ffffff;
                selection-background-color: #6366f1;
                selection-color: #ffffff;
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                padding: 4px;
                outline: none;
            }
            
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 4px;
                background-color: transparent;
                border: none;
            }
            
            QComboBox QAbstractItemView::item:hover {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 4px;
            }
            
            QComboBox QAbstractItemView::item:selected {
                background-color: #6366f1;
                border-radius: 4px;
            }
            
            /* Log text area */
            QTextEdit#logText {
                background-color: #f9fafb;
                color: #1a1a1a;
                border: 2px solid #e5e7eb;
                border-radius: 12px;
                padding: 12px;
            }
            
            /* Labels */
            QLabel {
                color: #1a1a1a;
            }
            
            /* Message boxes styling */
            QMessageBox {
                background-color: #ffffff;
            }
            
            QMessageBox QLabel {
                color: #1a1a1a;
            }
            
            QMessageBox QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 8px 20px;
                font-weight: bold;
                min-width: 80px;
            }
            
            QMessageBox QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            
            /* Progress dialog */
            QProgressDialog {
                background-color: #ffffff;
                border-radius: 12px;
            }
            
            QProgressDialog QLabel {
                color: #1a1a1a;
            }
        """)
    
    @pyqtSlot(list)
    def update_device_table(self, devices: list):
        """Update the device table with new device list."""
        has_devices = len(devices) > 0
        
        if has_devices:
            # Switch to full UI view
            self.scanner_screen.setVisible(False)
            self.full_ui_container.setVisible(True)
            
            # Show table and actions
            self.table_card.setVisible(True)
            self.device_actions_container.setVisible(True)
            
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
            if hasattr(self, 'status_label'):
                self.status_label.setText(f"● {len(devices)} Device(s) Found")
                self.status_label.setStyleSheet("color: #10b981; font-weight: bold;")
            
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
            if hasattr(self, 'scanner_icon'):
                self.start_scanner_animation()
            
            # Start/restart auto-scanning when on scanner page
            if hasattr(self, 'refresh_timer'):
                if not self.refresh_timer.isActive():
                    self.refresh_timer.start(3000)  # Scan every 3 seconds
                    self.log_to_gui("Auto-scanning started. Scanning for devices...", "INFO")
        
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
            self.animate_device_info_hide()
            return
        
        row = selected_rows[0].row()
        if row < len(self.devices):
            self.selected_device = self.devices[row]
            self.unmount_btn.setEnabled(True)
            self.format_btn.setEnabled(True)
            self.restore_btn.setEnabled(True)
            self.bootable_btn.setEnabled(True)
            
            # Update device info panel with animation
            self.device_name_label.setText(f"◉ {self.selected_device.name}")
            self.device_path_label.setText(f"Path: {self.selected_device.path}")
            self.device_size_label.setText(f"Size: {self.selected_device.size}")
            self.animate_device_info_show()
    
    def refresh_devices(self):
        """Manually refresh the device list with animation."""
        self.animate_refresh_button()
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
    
    def setup_animations(self):
        """Setup animations for UI elements."""
        # Device info panel fade animation
        self.device_info_animation = QPropertyAnimation(self.device_info_frame, b"maximumHeight")
        self.device_info_animation.setDuration(300)
        self.device_info_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # Status indicator pulse animation using style changes
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.pulse_status_indicator)
        self.status_timer.start(1500)  # Pulse every 1.5 seconds
        self.status_pulse_state = True
        
        # Scanner icon animation (pulsing/rotating effect)
        self.scanner_animation = QPropertyAnimation(self.scanner_icon, b"geometry")
        self.scanner_animation.setDuration(2000)
        self.scanner_animation.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.scanner_animation.setLoopCount(-1)  # Infinite
        
        # Start scanner animation (scanner is visible by default)
        # Delay to ensure UI is fully loaded
        QTimer.singleShot(100, self.start_scanner_animation)
    
    def animate_device_info_show(self):
        """Animate device info panel showing."""
        if not self.device_info_frame.isVisible():
            self.device_info_frame.setVisible(True)
            self.device_info_frame.setMaximumHeight(0)
            self.device_info_animation.setStartValue(0)
            self.device_info_animation.setEndValue(150)
            self.device_info_animation.start()
    
    def animate_device_info_hide(self):
        """Animate device info panel hiding."""
        if self.device_info_frame.isVisible():
            self.device_info_animation.setStartValue(self.device_info_frame.height())
            self.device_info_animation.setEndValue(0)
            # Disconnect previous connections
            try:
                self.device_info_animation.finished.disconnect()
            except:
                pass
            self.device_info_animation.finished.connect(
                lambda: self.device_info_frame.setVisible(False)
            )
            self.device_info_animation.start()
    
    def pulse_status_indicator(self):
        """Pulse the status indicator."""
        if self.status_pulse_state:
            # Lighter green for pulse effect
            self.status_label.setStyleSheet("color: #34d399; font-weight: bold;")
        else:
            # Normal green
            self.status_label.setStyleSheet("color: #10b981; font-weight: bold;")
        self.status_pulse_state = not self.status_pulse_state
    
    def start_scanner_animation(self):
        """Start the scanner icon pulsing animation."""
        if hasattr(self, 'scanner_icon'):
            # Create opacity animation effect using style changes
            self.scanner_timer = QTimer()
            self.scanner_timer.timeout.connect(self.pulse_scanner_icon)
            self.scanner_timer.start(1000)  # Pulse every second
            self.scanner_pulse_state = True
    
    def pulse_scanner_icon(self):
        """Pulse the scanner icon."""
        if hasattr(self, 'scanner_icon') and hasattr(self, 'scanner_screen') and self.scanner_screen.isVisible():
            if self.scanner_pulse_state:
                # Brighter blue
                self.scanner_icon.setStyleSheet("color: #60a5fa;")
            else:
                # Normal blue
                self.scanner_icon.setStyleSheet("color: #3b82f6;")
            self.scanner_pulse_state = not self.scanner_pulse_state
    
    def animate_refresh_button(self):
        """Animate refresh button rotation."""
        # Create rotation animation
        rotation_anim = QPropertyAnimation(self.refresh_btn, b"geometry")
        rotation_anim.setDuration(500)
        rotation_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # Store original geometry
        original_geom = self.refresh_btn.geometry()
        
        # Slight scale effect
        rotation_anim.setStartValue(original_geom)
        scaled_geom = original_geom.adjusted(-2, -2, 2, 2)
        rotation_anim.setKeyValueAt(0.5, scaled_geom)
        rotation_anim.setEndValue(original_geom)
        rotation_anim.start()
    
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
        if hasattr(self, 'status_timer'):
            self.status_timer.stop()
        if hasattr(self, 'device_info_animation'):
            self.device_info_animation.stop()
        if hasattr(self, 'scanner_timer'):
            self.scanner_timer.stop()
        
        # Close progress dialog if still open
        if self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None
        
        self.device_manager.stop_monitoring()
        event.accept()

