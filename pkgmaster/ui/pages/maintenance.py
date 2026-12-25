from pathlib import Path
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QProgressBar, QPushButton, QTabWidget, QVBoxLayout, QWidget)
from ...core import about, maintenance as m, services as s
from ...core.commands import FLATPAK_UNUSED, FLATPAK_UPDATE, HELPER
from ...i18n import tr
from .. import root, tasks
from ..icons import icon
from ..inline import InlineBar
from ..rows import Switch
from ..widgets import card
from .drivers import DriversPage

DISK = 3        # index of the disk usage tab

class MaintenancePage(QTabWidget):
    request = pyqtSignal(str, object, list)     # title key, preview command, commands

    def __init__(self):
        super().__init__()
        actions = QWidget()
        box = QVBoxLayout(actions)
        grid = QGridLayout()
        box.addLayout(grid)
        for n, (key, picture, preview, commands) in enumerate((
                ("m_all", "update", [*HELPER, "preview", "upgrade"], [[*HELPER, "run", "upgrade"], FLATPAK_UPDATE]),
                ("m_upgrade", "update", [*HELPER, "preview", "upgrade"], [[*HELPER, "run", "upgrade"]]),
                ("m_flatpak", "box", None, [FLATPAK_UPDATE]),
                ("m_clean", "broom", None, [[*HELPER, "run", "clean"]]),
                ("m_orphans", "trash", [*HELPER, "preview", "autoremove"], [[*HELPER, "run", "autoremove"]]),
                ("m_unused", "box", None, [FLATPAK_UNUSED]))):
            act = lambda a=(key, preview, commands): self.request.emit(a[0], a[1], list(a[2]))
            grid.addWidget(card(picture, tr(key), tr("d" + key), tr("run"), act), n // 2, n % 2)
        weekly = Switch(tr("weekly"))
        weekly.setChecked(s.scheduled())
        weekly.toggled.connect(lambda on: tasks.run(lambda: s.schedule(on)))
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
        self.addTab(actions, tr("m_tasks"))
        self.addTab(repo_page, tr("m_repos"))
        auto_page = QWidget()
        auto_box, buttons = QVBoxLayout(auto_page), QHBoxLayout()
        self.ask = InlineBar()
        auto_box.addWidget(self.ask)
        auto_box.addWidget(self.auto)
        for key, action in (("auto_add", self.add_auto), ("auto_remove", self.remove_auto)):
            button = QPushButton(tr(key))
            button.clicked.connect(action)
            buttons.addWidget(button)
        auto_box.addLayout(buttons)
        self.addTab(auto_page, tr("m_auto"))
        self.addTab(self.disk, tr("m_disk"))
        self.addTab(self.services, tr("m_services"))
        self.drivers = DriversPage()
        self.drivers.request.connect(self.request)
        self.addTab(self.drivers, tr("m_drivers"))
        self.services.itemChanged.connect(self.toggle_service)
        self.repos.itemChanged.connect(self.toggle_repo)
        for view in (self.repos, self.auto, self.disk, self.services):
            view.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        self.change = None                  # the running repository or service change
        self.auto.itemChanged.connect(self.toggle_auto)
        # each list loads by itself: a slow dnf does not hold back the others
        self.load_repos = tasks.Task(m.repos, self.fill_repos)
        self.load_services = tasks.Task(s.services, self.fill_services)
        self.load_disk = tasks.Task(m.disk_usage, self.fill_disk)
        # measuring folders is slow disk work: only when the page is opened
        self.currentChanged.connect(lambda i: i == DISK and self.load_disk.start())
        self.refresh()

    def refresh(self):
        self.drivers.refresh()
        self.fill_autostart()
        self.load_repos.start()
        self.load_services.start()
        if self.currentIndex() == DISK:
            self.load_disk.start()

    def fill_autostart(self):
        self.auto.blockSignals(True)
        self.auto.clear()
        for path, name, on in m.autostart():
            item = QListWidgetItem(icon(path.stem), f"{name}\n{path.name}", self.auto)
            item.setData(Qt.ItemDataRole.UserRole, path)
            item.setCheckState(Qt.CheckState.Checked if on else Qt.CheckState.Unchecked)
        self.auto.blockSignals(False)

    def fill_services(self, units):
        self.services.blockSignals(True)
        self.services.clear()
        for unit, on in units:
            name = unit.removesuffix(".service")
            item = QListWidgetItem(icon("preferences-system-services"), f"{tr('s_' + name)}\n{about.service(name)}\n{unit}", self.services)
            item.setData(Qt.ItemDataRole.UserRole, unit)
            item.setCheckState(Qt.CheckState.Checked if on else Qt.CheckState.Unchecked)
        self.services.blockSignals(False)
        self.services.setEnabled(True)

    def fill_repos(self, repos):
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

    def fill_disk(self, usage):
        self.disk.clear()
        for size, folder in usage:
            item = QListWidgetItem(self.disk)
            line = QProgressBar(objectName="disk", maximum=1000, value=int(1000 * size / (usage[0][0] or 1)))
            line.setFormat(f"{folder.replace(str(Path.home()), '~')}   ·   {size / 1e9:.2f} GB")
            line.setFixedHeight(30)
            item.setSizeHint(line.sizeHint())
            self.disk.setItemWidget(item, line)

    def toggle_repo(self, item):
        repo = item.data(Qt.ItemDataRole.UserRole)
        if repo not in m.CORE_REPOS and self.change is None:
            action = "enable" if item.checkState() == Qt.CheckState.Checked else "disable"
            self.repos.setEnabled(False)
            self.ask_root(["repo", action, repo])

    def toggle_service(self, item):
        if self.change is None:
            action = "enable" if item.checkState() == Qt.CheckState.Checked else "disable"
            self.services.setEnabled(False)
            self.ask_root(["service", action, item.data(Qt.ItemDataRole.UserRole)])

    def ask_root(self, argv):
        self.change = root.submit(argv)
        def done(_):
            self.change = None
            self.refresh()
        self.change.done.connect(done)

    def add_auto(self):
        apps = m.applications()
        def add(name):
            if name in apps:
                try:
                    m.add_autostart(apps[name])
                except (OSError, ValueError) as error:
                    self.ask.message(str(error))
                self.refresh()
        self.ask.ask_choice(tr("auto_add"), sorted(apps, key=str.lower), add)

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
