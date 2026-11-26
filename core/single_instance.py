"""
Keep one running copy per user.

Launching the app again (from the menu, or autostart while it already runs)
hands the request to the running copy instead of starting a second tray icon.
"""

import os

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtNetwork import QLocalServer, QLocalSocket

SERVER_NAME = f"usbdoctor-{os.getuid()}"
TIMEOUT_MS = 500


def notify_running(message: str) -> bool:
    """Send `message` to a running copy. Returns False if none is running."""
    socket = QLocalSocket()
    socket.connectToServer(SERVER_NAME)
    if not socket.waitForConnected(TIMEOUT_MS):
        return False
    socket.write(message.encode() + b"\n")
    socket.waitForBytesWritten(TIMEOUT_MS)
    socket.disconnectFromServer()
    return True


class InstanceServer(QObject):
    """Receives messages ("show", "tray") from later launches."""

    message = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.server = QLocalServer(self)
        self.server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        QLocalServer.removeServer(SERVER_NAME)  # left over after a crash
        self.server.listen(SERVER_NAME)
        self.server.newConnection.connect(self._on_connection)

    def _on_connection(self) -> None:
        while self.server.hasPendingConnections():
            socket = self.server.nextPendingConnection()
            socket.readyRead.connect(lambda s=socket: self._read(s))
            socket.disconnected.connect(socket.deleteLater)

    def _read(self, socket: QLocalSocket) -> None:
        while socket.canReadLine():
            text = bytes(socket.readLine()).decode(errors="replace").strip()
            if text:
                self.message.emit(text)
