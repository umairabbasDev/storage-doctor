"""Application logging: a rotating log file plus a bridge to the GUI log panel."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PyQt6.QtCore import QObject, pyqtSignal

LOG_DIR = Path.home() / ".usbdoctor"
LOG_FILE = LOG_DIR / "usbdoctor.log"
LOGGER_NAME = "usbdoctor"


class LogBridge(QObject):
    """Re-emits log records as a Qt signal (safe across threads)."""

    message = pyqtSignal(str, str)  # level name, text


class _BridgeHandler(logging.Handler):
    def __init__(self, bridge: LogBridge):
        super().__init__()
        self.bridge = bridge

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.bridge.message.emit(record.levelname, record.getMessage())
        except RuntimeError:  # bridge already deleted during shutdown
            pass


def setup_logging() -> LogBridge:
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.handlers.clear()

    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3)
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)-7s %(message)s")
        )
        logger.addHandler(file_handler)
    except OSError:
        pass  # logging to file is optional

    bridge = LogBridge()
    logger.addHandler(_BridgeHandler(bridge))
    return bridge


def get_logger() -> logging.Logger:
    return logging.getLogger(LOGGER_NAME)
