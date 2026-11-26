#!/usr/bin/env python3
"""
USB Doctor PRO - manage USB and external storage devices on Linux.

License: GPL-3.0
"""

import argparse
import os
import signal
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtGui import QIcon  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from core import setup_logging  # noqa: E402
from core.logging_setup import get_logger  # noqa: E402
from core.single_instance import InstanceServer, notify_running  # noqa: E402
from ui import MainWindow, ThemeManager  # noqa: E402
from ui.tray import attach_tray, tray_available, wait_for_tray  # noqa: E402

ICON_PATH = Path(__file__).parent / "icon.png"


def parse_args():
    parser = argparse.ArgumentParser(description="USB Doctor PRO")
    parser.add_argument("--tray", action="store_true",
                        help="start hidden in the system tray (used at login)")
    args, _qt_args = parser.parse_known_args()
    return args


def app_icon() -> QIcon:
    if ICON_PATH.exists():
        return QIcon(str(ICON_PATH))
    return QIcon.fromTheme("drive-removable-media")


def main() -> int:
    # Let Ctrl+C in a terminal quit the app.
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    args = parse_args()

    app = QApplication(sys.argv)
    app.setApplicationName("USB Doctor PRO")
    app.setOrganizationName("USB Doctor")
    app.setDesktopFileName("usbdoctor")
    app.setWindowIcon(app_icon())

    # Already running (e.g. in the tray)? Ask that copy to show its window.
    if notify_running("tray" if args.tray else "show"):
        return 0
    # The tray icon keeps the app alive while the window is hidden.
    app.setQuitOnLastWindowClosed(False)

    log_bridge = setup_logging()
    log = get_logger()
    theme = ThemeManager(app)
    theme.apply()

    window = MainWindow(log_bridge)
    server = InstanceServer(app)
    server.message.connect(lambda msg: window.show_drive() if msg == "show" else None)

    holder = {}

    def enable_tray() -> None:
        holder["tray"] = attach_tray(window, app_icon())

    if args.tray:
        def no_tray() -> None:
            log.warning("No system tray found; exiting the background copy.")
            window.quit_app()
        wait_for_tray(enable_tray, no_tray)
    else:
        if tray_available():
            enable_tray()
        window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
