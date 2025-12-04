"""
Animation utilities for USB Doctor PRO.
"""

from PyQt6.QtCore import QTimer, QPropertyAnimation, QEasingCurve


class AnimationManager:
    """Manages UI animations."""
    
    def __init__(self, window):
        """
        Initialize animation manager.
        
        Args:
            window: Main window instance
        """
        self.window = window
        self.animations = {}
        self.status_pulse_state = True
        self.scanner_pulse_state = True
    
    def setup_animations(self):
        """Setup animations for UI elements."""
        # Device info panel fade animation
        if hasattr(self.window, 'device_info_frame'):
            self.window.device_info_animation = QPropertyAnimation(
                self.window.device_info_frame, b"maximumHeight"
            )
            self.window.device_info_animation.setDuration(300)
            self.window.device_info_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # Status indicator pulse animation using style changes
        if hasattr(self.window, 'status_label'):
            self.window.status_timer = QTimer()
            self.window.status_timer.timeout.connect(self.pulse_status_indicator)
            self.window.status_timer.start(1500)  # Pulse every 1.5 seconds
        
        # Start scanner animation (scanner is visible by default)
        # Delay to ensure UI is fully loaded
        QTimer.singleShot(100, self.start_scanner_animation)
    
    def animate_device_info_show(self):
        """Animate device info panel showing."""
        if hasattr(self.window, 'device_info_frame'):
            frame = self.window.device_info_frame
            if not frame.isVisible():
                frame.setVisible(True)
                frame.setMaximumHeight(0)
                self.window.device_info_animation.setStartValue(0)
                self.window.device_info_animation.setEndValue(150)
                self.window.device_info_animation.start()
    
    def animate_device_info_hide(self):
        """Animate device info panel hiding."""
        if hasattr(self.window, 'device_info_frame'):
            frame = self.window.device_info_frame
            if frame.isVisible():
                self.window.device_info_animation.setStartValue(frame.height())
                self.window.device_info_animation.setEndValue(0)
                # Disconnect previous connections
                try:
                    self.window.device_info_animation.finished.disconnect()
                except:
                    pass
                self.window.device_info_animation.finished.connect(
                    lambda: frame.setVisible(False)
                )
                self.window.device_info_animation.start()
    
    def pulse_status_indicator(self):
        """Pulse the status indicator."""
        if hasattr(self.window, 'status_label'):
            if self.status_pulse_state:
                # Lighter green for pulse effect
                self.window.status_label.setStyleSheet("color: #34d399; font-weight: bold;")
            else:
                # Normal green
                self.window.status_label.setStyleSheet("color: #10b981; font-weight: bold;")
            self.status_pulse_state = not self.status_pulse_state
    
    def start_scanner_animation(self):
        """Start the scanner icon pulsing animation."""
        # Try to get scanner_icon from scanner_screen if not directly on window
        if not hasattr(self.window, 'scanner_icon') and hasattr(self.window, 'scanner_screen'):
            if hasattr(self.window.scanner_screen, 'scanner_icon'):
                self.window.scanner_icon = self.window.scanner_screen.scanner_icon
        
        if hasattr(self.window, 'scanner_icon'):
            # Create opacity animation effect using style changes
            self.window.scanner_timer = QTimer()
            self.window.scanner_timer.timeout.connect(self.pulse_scanner_icon)
            self.window.scanner_timer.start(1000)  # Pulse every second
    
    def pulse_scanner_icon(self):
        """Pulse the scanner icon."""
        if (hasattr(self.window, 'scanner_icon') and 
            hasattr(self.window, 'scanner_screen') and 
            self.window.scanner_screen.isVisible()):
            if self.scanner_pulse_state:
                # Brighter blue
                self.window.scanner_icon.setStyleSheet("color: #60a5fa;")
            else:
                # Normal blue
                self.window.scanner_icon.setStyleSheet("color: #3b82f6;")
            self.scanner_pulse_state = not self.scanner_pulse_state
    
    def animate_refresh_button(self):
        """Animate refresh button rotation."""
        if hasattr(self.window, 'refresh_btn'):
            # Create rotation animation
            rotation_anim = QPropertyAnimation(self.window.refresh_btn, b"geometry")
            rotation_anim.setDuration(500)
            rotation_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            
            # Store original geometry
            original_geom = self.window.refresh_btn.geometry()
            
            # Slight scale effect
            rotation_anim.setStartValue(original_geom)
            scaled_geom = original_geom.adjusted(-2, -2, 2, 2)
            rotation_anim.setKeyValueAt(0.5, scaled_geom)
            rotation_anim.setEndValue(original_geom)
            rotation_anim.start()
    
    def stop_all_animations(self):
        """Stop all animations."""
        if hasattr(self.window, 'status_timer'):
            self.window.status_timer.stop()
        if hasattr(self.window, 'device_info_animation'):
            self.window.device_info_animation.stop()
        if hasattr(self.window, 'scanner_timer'):
            self.window.scanner_timer.stop()

