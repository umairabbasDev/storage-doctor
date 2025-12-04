"""
Theme and styling for USB Doctor PRO.
"""

from PyQt6.QtGui import QPalette, QColor


def apply_modern_theme(window):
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
    
    window.setPalette(white_palette)
    
    # Modern restructured theme with sidebar and improved layout - Soft & Modern
    window.setStyleSheet(get_modern_stylesheet())


def get_modern_stylesheet() -> str:
    """Get the modern stylesheet for the application."""
    return """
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
    """

