"""Program start: one instance only, theme, main window."""
import os, sys
from PyQt6.QtGui import QIcon
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWidgets import QApplication
from . import desktop, theme
from .pointer import Pointer
from .store import settings
from .window import MainWindow

def main():
    background = "--background" in sys.argv
    app = QApplication([])
    app.setApplicationName("pkgmaster")
    app.setDesktopFileName("pkgmaster")     # Wayland takes the window icon from this
    app.setWindowIcon(QIcon.fromTheme("pkgmaster"))
    name = f"pkgmaster-{os.getuid()}"
    other = QLocalSocket()
    other.connectToServer(name)
    if other.waitForConnected(200):         # already running (maybe in the tray): it shows itself
        return 0
    QLocalServer.removeServer(name)
    server = QLocalServer(app)
    server.listen(name)
    app.installEventFilter(Pointer(app))
    app.setStyleSheet(theme.style())        # before the widgets exist, so they are styled once (loads the theme)
    window = MainWindow()
    window.instance = server
    app.setQuitOnLastWindowClosed(False)    # closeEvent decides
    window.setVisible(not (background and desktop.keep_in_tray()))
    memory = settings()
    if memory.value("geometry"):
        window.restoreGeometry(memory.value("geometry"))
    server.newConnection.connect(
        lambda: (server.nextPendingConnection().close(), window.showNormal(), window.activateWindow()))
    app.aboutToQuit.connect(lambda: memory.setValue("geometry", window.saveGeometry()))
    if not background:
        window.first_start()
    return app.exec()
