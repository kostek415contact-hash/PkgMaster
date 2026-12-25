from PyQt6.QtCore import Qt, QProcess, QThread, pyqtSignal
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QInputDialog, QLabel, QListWidget, QListWidgetItem, QProgressBar, QPushButton, QTabWidget, QVBoxLayout, QWidget
from pathlib import Path
from . import about
from .icons import icon
from . import maintenance as m, services as s
from .i18n import tr
from .ops import HELPER
from .widgets import Switch, card

FLATPAK_UPDATE = ["flatpak", "update", "-y", "--noninteractive"]
FLATPAK_UNUSED = ["flatpak", "uninstall", "--unused", "-y", "--noninteractive"]

class Load(QThread):
    done = pyqtSignal(list, list, list)
    disk = False
    def run(self):
        self.done.emit(m.repos(), m.disk_usage() if self.disk else [], s.services())

class Maintenance(QTabWidget):
    request = pyqtSignal(str, object, list)     # title key, preview command, commands

    def __init__(self):
        super().__init__()
        tasks = QWidget()
        box = QVBoxLayout(tasks)
        grid = QGridLayout()
        box.addLayout(grid)
        for n, (key, icon, preview, commands) in enumerate((
                ("m_upgrade", "update", [*HELPER, "preview", "upgrade"], [[*HELPER, "run", "upgrade"]]),
                ("m_flatpak", "box", None, [FLATPAK_UPDATE]),
                ("m_clean", "broom", None, [[*HELPER, "run", "clean"]]),
                ("m_orphans", "trash", [*HELPER, "preview", "autoremove"], [[*HELPER, "run", "autoremove"]]),
                ("m_unused", "box", None, [FLATPAK_UNUSED]))):
            act = lambda a=(key, preview, commands): self.request.emit(a[0], a[1], list(a[2]))
            grid.addWidget(card(icon, tr(key), tr("d" + key), tr("run"), act), n // 2, n % 2)
        weekly = Switch(tr("weekly"))
        weekly.setChecked(s.scheduled())
        weekly.toggled.connect(s.schedule)
        box.addWidget(weekly)
        box.addStretch()
        self.services = QListWidget()
        self.repos, self.auto, self.disk = QListWidget(), QListWidget(), QListWidget()
        repo_page = QWidget()
        layout = QVBoxLayout(repo_page)
        layout.addWidget(QLabel(tr("repo_hint")))
        layout.addWidget(self.repos)
        self.technical = Switch(tr("repo_all"))
        self.technical.toggled.connect(lambda _: self.refresh())
        layout.addWidget(self.technical)
        self.addTab(tasks, tr("m_tasks"))
        self.addTab(repo_page, tr("m_repos"))
        auto_page = QWidget()
        auto_box, buttons = QVBoxLayout(auto_page), QHBoxLayout()
        auto_box.addWidget(self.auto)
        for key, action in (("auto_add", self.add_auto), ("auto_remove", self.remove_auto)):
            button = QPushButton(tr(key))
            button.clicked.connect(action)
            buttons.addWidget(button)
        auto_box.addLayout(buttons)
        self.addTab(auto_page, tr("m_auto"))
        self.addTab(self.disk, tr("m_disk"))
        self.addTab(self.services, tr("m_services"))
        self.services.itemChanged.connect(self.toggle_service)
        self.repos.itemChanged.connect(self.toggle_repo)
        for view in (self.repos, self.auto, self.disk, self.services):
            view.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        self.change = QProcess(self)
        self.change.finished.connect(lambda *_: self.refresh())
        # measuring folders is slow disk work: only when the page is opened
        self.currentChanged.connect(lambda i: i == 3 and self.refresh())
        self.auto.itemChanged.connect(self.toggle_auto)
        self.loader = Load()
        self.loader.done.connect(self.fill)
        self.refresh()

    def refresh(self):
        self.auto.blockSignals(True)
        self.auto.clear()
        for path, name, on in m.autostart():
            item = QListWidgetItem(icon(path.stem), f"{name}\n{path.name}", self.auto)
            item.setData(Qt.ItemDataRole.UserRole, path)
            item.setCheckState(Qt.CheckState.Checked if on else Qt.CheckState.Unchecked)
        self.auto.blockSignals(False)
        if not self.loader.isRunning():
            self.loader.disk = self.currentIndex() == 3
            self.loader.start()

    def fill(self, repos, usage, units):
        self.services.blockSignals(True)
        self.services.clear()
        for unit, on in units:
            name = unit.removesuffix(".service")
            item = QListWidgetItem(icon("preferences-system-services"), f"{tr('s_' + name)}\n{about.service(name)}\n{unit}", self.services)
            item.setData(Qt.ItemDataRole.UserRole, unit)
            item.setCheckState(Qt.CheckState.Checked if on else Qt.CheckState.Unchecked)
        self.services.blockSignals(False)
        self.services.setEnabled(True)
        self.repos.blockSignals(True)
        self.repos.clear()
        for repo, name, on in repos:
            if not self.technical.isChecked() and repo.endswith(("-debuginfo", "-source", "-testing")):
                continue
            item = QListWidgetItem(icon("folder-cloud"), f"{name}\n{about.repo(repo)}\n{repo}", self.repos)
            item.setData(Qt.ItemDataRole.UserRole, repo)
            if repo not in m.CORE_REPOS:
                item.setCheckState(Qt.CheckState.Checked if on else Qt.CheckState.Unchecked)
        self.repos.blockSignals(False)
        self.repos.setEnabled(True)
        self.disk.clear()
        for size, folder in usage:
            item = QListWidgetItem(self.disk)
            line = QProgressBar(objectName="disk", maximum=1000, value=int(1000 * size / usage[0][0]))
            line.setFormat(f"{folder.replace(str(Path.home()), '~')}   ·   {size / 1e9:.2f} GB")
            line.setFixedHeight(30)
            item.setSizeHint(line.sizeHint())
            self.disk.setItemWidget(item, line)

    def toggle_repo(self, item):
        repo = item.data(Qt.ItemDataRole.UserRole)
        if repo not in m.CORE_REPOS and self.change.state() == QProcess.ProcessState.NotRunning:
            action = "enable" if item.checkState() == Qt.CheckState.Checked else "disable"
            self.repos.setEnabled(False)
            self.change.start(HELPER[0], [*HELPER[1:], "repo", action, repo])

    def toggle_service(self, item):
        if self.change.state() == QProcess.ProcessState.NotRunning:
            action = "enable" if item.checkState() == Qt.CheckState.Checked else "disable"
            self.services.setEnabled(False)
            self.change.start(HELPER[0], [*HELPER[1:], "service", action, item.data(Qt.ItemDataRole.UserRole)])

    def add_auto(self):
        apps = m.applications()
        name, ok = QInputDialog.getItem(self, tr("auto_add"), tr("name"), sorted(apps, key=str.lower), 0, False)
        if ok and name in apps:
            try:
                m.add_autostart(apps[name])
            except (OSError, ValueError) as error:
                self.auto.setToolTip(str(error))
            self.refresh()

    def remove_auto(self):
        item = self.auto.currentItem()
        if item:
            item.data(Qt.ItemDataRole.UserRole).unlink(missing_ok=True)
            self.refresh()

    def toggle_auto(self, item):
        try:
            m.set_autostart(item.data(Qt.ItemDataRole.UserRole), item.checkState() == Qt.CheckState.Checked)
        except (OSError, ValueError) as error:
            item.setToolTip(str(error))
            self.refresh()
