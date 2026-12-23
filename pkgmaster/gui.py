import os, subprocess, sys
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import QTimer, QSettings, Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMenu, QScrollArea, QMessageBox, QFileDialog, QTabWidget, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from .catalog import export_script
from .download import Download
from .i18n import tr
from . import __version__, cache, desktop, icons, theme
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

COLORS = {"system": "#c4cad0", "unneeded": "#ffc65c", "optional": "#6cc4f0", "mine": "#6fe0a0",
          "used": "#6fe0a0", "unused": "#ffc65c"}

class Item(QTableWidgetItem):
    def __init__(self, text, key=None, color=None):
        super().__init__(text)
        self.key = text.lower() if key is None else key
        if color in COLORS:
            self.setForeground(QColor(COLORS[color]))
    def __lt__(self, other):
        return self.key < other.key

class Scan(QThread):
    step = pyqtSignal(str)
    done = pyqtSignal(list)
    def run(self):
        self.done.emit(scan_all(self.step.emit))

class Window(QWidget):
    remove = pyqtSignal(str, list, list)
    def __init__(self, autoscan=True):
        super().__init__()
        self.setWindowTitle(tr("title"))
        self.resize(1200, 750)
        self.packages = []
        self.search = QLineEdit(placeholderText=tr("search"))
        self.side = QListWidget()
        self.side.setFixedWidth(260)
        self.side.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([tr(k) for k in ("name", "source", "size", "category", "rating", "hardware")])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.status = QLabel()
        self.button = QPushButton(tr("delete"), enabled=False)
        row = self.middle = QHBoxLayout()
        row.addWidget(self.side)
        row.addWidget(self.table, 1)
        foot = QHBoxLayout()
        foot.addWidget(self.status, 1)
        self.export_button = QPushButton(tr("export"), enabled=False)
        self.export_button.clicked.connect(self.export)
        foot.addWidget(self.export_button)
        foot.addWidget(self.button)
        box = QVBoxLayout(self)
        box.addWidget(self.search)
        box.addLayout(row)
        box.addLayout(foot)
        self.search.textChanged.connect(self.filter)
        self.side.currentRowChanged.connect(self.filter)
        self.table.itemChanged.connect(self.selection)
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
            self.status.setText(tr("count", len(packages), len(packages)))
            return
        cache.save(packages)
        self.packages = packages
        self.doubles = duplicates(packages)
        self.export_button.setEnabled(bool(packages))
        self.table.blockSignals(True)
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(packages))
        for row, p in enumerate(packages):
            rating = "mine" if p.mine and p.rating == "unrated" else p.rating
            cells = [Item(p.name), Item(p.source), Item(f"{p.size / 1e6:.1f} MB" if p.size else "—", p.size),
                     Item(tr(p.category)), Item(tr(rating), color=rating),
                     Item(tr(p.hardware) if p.hardware else "", color=p.hardware)]
            cells[0].setToolTip(p.summary)
            cells[0].setIcon(icons.icon(p.name, p.category))
            cells[0].setData(Qt.ItemDataRole.UserRole, p)
            # only RPMs that are not protected can be picked for a removal preview
            if p.rating != "system" and (p.source == "rpm" or (p.source == "flatpak" and p.category == "app")):
                cells[0].setCheckState(Qt.CheckState.Unchecked)
            for col, cell in enumerate(cells):
                self.table.setItem(row, col, cell)
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self.table.blockSignals(False)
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
        self.side.blockSignals(False)
        self.side.setCurrentRow(select)
        self.filter()

    def matches(self, p, key):
        if key == "flatpak":
            return p.source in ("flatpak", "snap", "appimage") and p.category == "app"
        if key == "duplicates":
            return (p.source, p.name) in self.doubles
        return key == "all" or (p.mine if key == "mine" else p.category == key)

    def filter(self):
        item, text, shown = self.side.currentItem(), self.search.text().lower(), 0
        key = item.data(Qt.ItemDataRole.UserRole) if item else "all"
        for row in range(self.table.rowCount()):
            p = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
            visible = text in p.name.lower() and self.matches(p, key)
            self.table.setRowHidden(row, not visible)
            shown += visible
        self.status.setText(tr("count", shown, self.table.rowCount()))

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
        cells = (self.table.item(r, 0) for r in range(self.table.rowCount()))
        return [c.data(Qt.ItemDataRole.UserRole) for c in cells if c.checkState() == Qt.CheckState.Checked]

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
    window, download = Window(), Download()
    class Tabs(QTabWidget):          # "outside" is bound before any close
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
    tabs = Tabs()
    tabs.addTab(window, tr("installed"))
    tabs.addTab(download, tr("download"))
    tabs.addTab(operations, tr("operations"))
    def plan(*request):
        operations.plan(*request)
        tabs.setCurrentWidget(operations)
    window.remove.connect(plan)
    download.install.connect(plan)
    care = Maintenance()
    tabs.addTab(theme.with_sidebar(care, [care.tabText(i) for i in range(care.count())]), tr("maintenance"))
    def task(*request):
        operations.task(*request)
        tabs.setCurrentWidget(operations)
    care.request.connect(task)
    operations.changed.connect(care.refresh)
    prefs = Settings()
    scroll = QScrollArea(widgetResizable=True)
    scroll.setWidget(prefs)
    tabs.addTab(scroll, tr("settings"))
    prefs.update_box.install.connect(task)
    prefs.update_box.found.connect(lambda: tabs.setTabText(tabs.indexOf(scroll), "● " + tr("settings")))
    sets = Profiles(lambda: window.packages)
    tabs.addTab(sets, tr("profiles"))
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
    tabs.addTab(outside, tr("x_tab"))
    outside.changed.connect(window.rescan)
    past = History()
    tabs.addTab(past, tr("history"))
    past.undo.connect(plan)
    operations.changed.connect(past.refresh)
    operations.changed.connect(window.rescan)
    theme.decorate(window, download, operations, outside)
    app.setStyleSheet(theme.style())
    for index, name in enumerate(("view-list-details", "download", "system-run", "tools", "configure",
                                  "bookmarks", "internet-web-browser", "view-history")):
        tabs.setTabIcon(index, QIcon.fromTheme(name))
    for button, name in ((window.button, "edit-delete"), (window.export_button, "document-save"),
                         (download.apply, "download"), (download.copy, "edit-copy"), (download.go, "search"),
                         (operations.confirm, "dialog-ok-apply"), (operations.cancel, "dialog-cancel")):
        button.setIcon(QIcon.fromTheme(name))
    window.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    def menu(pos):
        cell = window.table.item(window.table.rowAt(pos.y()), 0)
        if not cell:
            return
        def find():
            download.field.setText(cell.text())
            tabs.setCurrentWidget(download)
            download.start()
        popup = QMenu(tabs)
        popup.addAction(QIcon.fromTheme("edit-copy"), tr("copy_name"), lambda: app.clipboard().setText(cell.text()))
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
