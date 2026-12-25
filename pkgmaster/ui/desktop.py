"""Tray icon, notifications and keyboard shortcuts."""
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QIcon, QKeySequence, QShortcut
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon
from ..core.services import check
from ..i18n import tr
from . import tasks
from .store import settings

def keep_in_tray():
    return QSystemTrayIcon.isSystemTrayAvailable() and settings().value("tray", False, type=bool)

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
    keys("F1", lambda: tabs.setCurrentWidget(tabs.help))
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
    updates = tasks.Task(check)
    timer = QTimer(tabs, interval=6 * 3600 * 1000)
    timer.timeout.connect(lambda: keep_in_tray() and not updates.busy() and updates.start())
    timer.start()
    operations.changed.connect(lambda: tabs.isActiveWindow() or tray.showMessage("pkgmaster", operations.title.text()))
