"""Tray icon, notifications and keyboard shortcuts."""
from PyQt6.QtCore import QSettings, QTimer
from PyQt6.QtGui import QIcon, QKeySequence, QShortcut
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon
from .i18n import tr

def keep_in_tray():
    return QSystemTrayIcon.isSystemTrayAvailable() and QSettings("pkgmaster", "pkgmaster").value("tray", False, type=bool)

def setup(tabs, window, download, operations, busy):
    def keys(sequence, action):
        QShortcut(QKeySequence(sequence), tabs).activated.connect(action)

    def find():
        page = tabs.currentWidget()
        field = download.field if page is download else window.search
        if page is not download:
            tabs.setCurrentWidget(window)
        field.setFocus()
        field.selectAll()

    keys("Ctrl+F", find)
    keys("F5", window.rescan)
    keys("Delete", lambda: tabs.currentWidget() is window and window.button.isEnabled() and window.button.click())
    keys("Ctrl+Return", lambda: tabs.currentWidget() is operations and operations.confirm.click())
    for number in range(1, 10):
        keys(f"Ctrl+{number}", lambda i=number - 1: tabs.setCurrentIndex(i))

    if not QSystemTrayIcon.isSystemTrayAvailable():
        return
    tray = QSystemTrayIcon(QIcon.fromTheme("pkgmaster"), tabs)
    menu = QMenu(tabs)

    def show():
        tabs.showNormal()
        tabs.activateWindow()

    def leave():
        if busy():
            show()
        else:
            QApplication.quit()

    menu.addAction(tr("t_open"), show)
    menu.addAction(tr("t_quit"), leave)
    tray.setContextMenu(menu)
    tray.activated.connect(lambda reason: reason == QSystemTrayIcon.ActivationReason.Trigger and show())
    tray.show()
    from .external_view import Job
    from .services import check
    jobs = []
    def look():
        if keep_in_tray() and not (jobs and jobs[-1].isRunning()):
            jobs[:] = [Job(check)]
            jobs[-1].start()
    timer = QTimer(tabs, interval=6 * 3600 * 1000)
    timer.timeout.connect(look)
    timer.start()
    QApplication.instance().aboutToQuit.connect(lambda: [j.wait() for j in jobs])
    operations.changed.connect(lambda: tabs.isActiveWindow() or tray.showMessage("pkgmaster", operations.title.text()))
