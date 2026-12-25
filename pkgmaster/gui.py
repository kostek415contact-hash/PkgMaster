import os, subprocess, sys
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import QTimer, QSettings, Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMenu, QScrollArea, QMessageBox, QFileDialog, QPushButton, QTableView, QVBoxLayout, QWidget)
from .catalog import export_script
from .download import Download
from .i18n import tr
from . import __version__, cache, desktop, theme
from .model import PackageModel
from .shell import Shell
from .wizard import Wizard
from .scanner import run
from .history import duplicates
from .history_view import History
from .maintenance_view import Maintenance
from .settings_view import Settings
from .profiles_view import Profiles
from .external_view import External
from .ops import Operations
from .scanner import scan_all

class Scan(QThread):
    step = pyqtSignal(str)
    done = pyqtSignal(list)
    def run(self):
        self.done.emit(scan_all(self.step.emit))

class Window(QWidget):
    remove = pyqtSignal(str, list, list)
    def __init__(self, autoscan=True):
        super().__init__()
        self.packages, self.doubles = [], set()
        self.search = QLineEdit(placeholderText=tr("search"), objectName="pill", clearButtonEnabled=True)
        self.side = QListWidget()               # categories, shown in the main sidebar
        self.side.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.model = PackageModel()
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        head = self.table.horizontalHeader()
        for column, width in enumerate((0, 90, 100, 120, 130, 110)):
            if column:
                self.table.setColumnWidth(column, width)
        head.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        head.setSortIndicator(0, Qt.SortOrder.AscendingOrder)
        self.table.setSortingEnabled(True)
        self.status = QLabel(objectName="hint")
        self.button = QPushButton(tr("delete"), enabled=False)
        row = self.middle = QHBoxLayout()
        row.addWidget(self.table, 1)
        foot = QHBoxLayout()
        foot.addWidget(self.status, 1)
        self.export_button = QPushButton(tr("export"), enabled=False)
        self.export_button.clicked.connect(self.export)
        foot.addWidget(self.export_button)
        foot.addWidget(self.button)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(10)
        box.addWidget(self.search)
        box.addLayout(row)
        box.addLayout(foot)
        self.search.textChanged.connect(self.filter)
        self.side.currentRowChanged.connect(self.filter)
        self.model.dataChanged.connect(lambda *_: self.selection())
        self.button.clicked.connect(self.ask_remove)
        self.scan = Scan()
        self.scan.step.connect(lambda s: self.status.setText(tr("scanning", s)))
        self.scan.done.connect(self.fill)
        if autoscan:
            saved = cache.load()
            if saved:
                self.fill(saved)
            self.scan.start()

    def fill(self, packages):
        if packages == self.packages and packages:
            self.filter()
            return
        cache.save(packages)
        self.packages = packages
        self.doubles = duplicates(packages)
        self.export_button.setEnabled(bool(packages))
        previous = self.side.currentItem()
        previous = previous.data(Qt.ItemDataRole.UserRole) if previous else "app"
        self.side.blockSignals(True)
        self.side.clear()
        select = 1
        for head, keys in (("sec_apps", ("app", "mine", "flatpak", "duplicates")),
                           ("sec_system", ("driver", "codec", "library", "other", "all"))):
            title = QListWidgetItem(tr(head).upper(), self.side)
            title.setFlags(Qt.ItemFlag.NoItemFlags)
            for key in keys:
                item = QListWidgetItem(f"{tr(key)}  ({sum(self.matches(p, key) for p in packages)})", self.side)
                item.setData(Qt.ItemDataRole.UserRole, key)
                if key == previous:
                    select = self.side.count() - 1
        self.side.setCurrentRow(select)
        self.side.blockSignals(False)
        self.model.load(packages)
        self.filter()
        self.button.setEnabled(bool(self.model.picked))

    def matches(self, p, key):
        if key == "flatpak":
            return p.source in ("flatpak", "snap", "appimage") and p.category == "app"
        if key == "duplicates":
            return (p.source, p.name) in self.doubles
        return key == "all" or (p.mine if key == "mine" else p.category == key)

    def filter(self, *_):
        item, text = self.side.currentItem(), self.search.text().lower()
        key = item.data(Qt.ItemDataRole.UserRole) if item else "all"
        self.model.filter(lambda p: text in p.name.lower() and self.matches(p, key))
        self.status.setText(tr("count", self.model.rowCount(), len(self.packages)))

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("export"), "programs.sh", "Shell (*.sh)")
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(export_script(self.packages))
            except OSError as error:
                QMessageBox.warning(self, tr("export"), str(error))
            else:
                self.status.setText(tr("saved", path))

    def ask_remove(self):
        picked = self.checked()
        self.remove.emit("remove", [p.name for p in picked if p.source == "rpm"],
                         [(p.name, "") for p in picked if p.source == "flatpak"])

    def rescan(self):
        if not self.scan.isRunning():
            self.button.setEnabled(False)
            self.scan.start()

    def checked(self):
        return self.model.checked()

    def selection(self):
        picked = self.checked()
        self.button.setEnabled(bool(picked))
        self.status.setText(tr("selected", len(picked), sum(p.size for p in picked) / 1e6))

def main():
    background = "--background" in sys.argv
    app = QApplication([])
    app.setApplicationName("pkgmaster")
    app.setDesktopFileName("pkgmaster")     # Wayland takes the window icon from this
    app.setWindowIcon(QIcon.fromTheme("pkgmaster"))
    name = f"pkgmaster-{os.getuid()}"
    other = QLocalSocket()
    other.connectToServer(name)
    if other.waitForConnected(200):     # already running (maybe in the tray): it shows itself
        return 0
    QLocalServer.removeServer(name)
    server = QLocalServer(app)
    server.listen(name)
    app.setStyleSheet(theme.style())     # before the widgets exist, so they are styled once
    window, download = Window(), Download()
    class Main(Shell):          # "outside" is bound before any close
        def closeEvent(self, event):
            # never kill a running package transaction
            if desktop.keep_in_tray():
                event.ignore()
                self.hide()
            elif operations.busy() or outside.busy():
                event.ignore()
            else:
                event.accept()
                QApplication.quit()

    operations = Operations()
    tabs = Main()
    tabs.brand.setText(tr("title"))
    tabs.addTab(window, tr("installed"), "list", window.side)
    tabs.addTab(download, tr("download"), "download")
    tabs.addTab(operations, tr("operations"), "play")
    def plan(*request):
        operations.plan(*request)
        tabs.setCurrentWidget(operations)
    window.remove.connect(plan)
    download.install.connect(plan)
    care = Maintenance()
    tabs.addTab(care, tr("maintenance"), "tool")
    def task(*request):
        operations.task(*request)
        tabs.setCurrentWidget(operations)
    care.request.connect(task)
    operations.changed.connect(care.refresh)
    prefs = Settings()
    scroll = QScrollArea(widgetResizable=True)
    scroll.setWidget(prefs)
    tabs.addTab(scroll, tr("settings"), "settings")
    prefs.update_box.install.connect(task)
    prefs.update_box.found.connect(lambda: tabs.setTabText(tabs.indexOf(scroll), "● " + tr("settings")))
    sets = Profiles(lambda: window.packages)
    tabs.addTab(sets, tr("profiles"), "profile")
    sets.install.connect(plan)
    sets.task.connect(task)
    window.scan.done.connect(lambda *_: sets.refresh())
    store = QSettings("pkgmaster", "pkgmaster")
    def assistant():
        wizard = Wizard(window.packages, tabs)
        if wizard.exec():
            wizard.apply_settings()
            queue = wizard.result_queue()
            if queue:
                task("wizard", None, queue)
        store.setValue("wizard_done", True)

    def restart():
        if run(["rpm", "-q", "--qf", "%{VERSION}", "pkgmaster"]) not in ("", __version__):
            server.close()      # let the new copy become the only one
            subprocess.Popen(["sh", "-c", "sleep 1; exec pkgmaster"], start_new_session=True)
            app.quit()

    operations.updated.connect(restart)
    prefs.wizard.connect(assistant)
    if not background and not store.value("wizard_done", False, type=bool):
        QTimer.singleShot(1500, assistant)
    outside = External()
    tabs.addTab(outside, tr("x_tab"), "globe")
    outside.changed.connect(window.rescan)
    past = History()
    tabs.addTab(past, tr("history"), "history")
    past.undo.connect(plan)
    operations.changed.connect(past.refresh)
    operations.changed.connect(window.rescan)
    theme.decorate(window, download, operations, outside)
    window.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    def menu(pos):
        index = window.table.indexAt(pos)
        if not index.isValid():
            return
        name = index.data(Qt.ItemDataRole.UserRole).name
        def find():
            download.field.setText(name)
            tabs.setCurrentWidget(download)
            download.start()
        popup = QMenu(tabs)
        popup.addAction(QIcon.fromTheme("edit-copy"), tr("copy_name"), lambda: app.clipboard().setText(name))
        popup.addAction(QIcon.fromTheme("search"), tr("find_online"), find)
        popup.exec(window.table.viewport().mapToGlobal(pos))
    window.table.customContextMenuRequested.connect(menu)
    tabs.setWindowTitle(tr("title"))
    tabs.resize(1200, 780)
    desktop.setup(tabs, window, download, operations, lambda: operations.busy() or outside.busy())
    app.setQuitOnLastWindowClosed(False)    # closeEvent decides
    tabs.setVisible(not (background and desktop.keep_in_tray()))
    memory = QSettings("pkgmaster", "pkgmaster")
    if memory.value("geometry"):
        tabs.restoreGeometry(memory.value("geometry"))
    server.newConnection.connect(lambda: (server.nextPendingConnection().close(), tabs.showNormal(), tabs.activateWindow()))
    app.aboutToQuit.connect(lambda: memory.setValue("geometry", tabs.saveGeometry()))
    code = app.exec()
    for thread in (window.scan, download.worker, care.loader, prefs.update_box.job):
        if thread:
            thread.wait()
    return code
