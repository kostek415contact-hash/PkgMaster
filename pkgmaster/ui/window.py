"""The main window: creates the pages and connects them to each other."""
import subprocess
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication
from .. import __version__
from ..core.scanner import run
from ..i18n import tr
from . import desktop, tasks, toast
from .shell import Shell
from .store import settings
from .pages.diagnostics import DiagnosticsPage
from .pages.download import DownloadPage
from .pages.external import ExternalPage
from .pages.help import HelpPage
from .pages.history import HistoryPage
from .pages.home import HomePage
from .pages.installed import InstalledPage
from .pages.maintenance import MaintenancePage
from .pages.operations import OperationsPage
from .pages.profiles import ProfilesPage
from .pages.search import SearchPage, settings_entries
from .pages.settings import SettingsPage
from .pages.wizard import WizardPage

class MainWindow(Shell):
    def __init__(self):
        super().__init__()
        self.setObjectName("main")
        self.instance = None                # the single-instance server, set by the start code
        self.home = HomePage()
        self.installed = InstalledPage()
        self.download = DownloadPage(lambda: self.installed.packages)
        self.operations = OperationsPage()
        self.maintenance = MaintenancePage()
        self.settings = SettingsPage(lambda: self.installed.packages)
        self.profiles = ProfilesPage(lambda: self.installed.packages)
        self.external = ExternalPage()
        self.history = HistoryPage()
        self.help = HelpPage()
        self.diagnostics = DiagnosticsPage()
        self.finder = SearchPage(self.search_entries)
        self.wizard = WizardPage(lambda: self.installed.packages)
        self.setWindowTitle(tr("title"))
        self.brand.setText(tr("title"))
        self.add_pages()
        self.connect_pages()
        self.resize(1200, 780)
        desktop.setup(self, self.installed, self.download, self.operations, self.busy)

    def add_pages(self):
        for page, title, picture, extra, section in (
                (self.home, "home", "home", None, None),
                (self.installed, "installed", "list", self.installed.side, "nav_programs"),
                (self.download, "download", "download", None, None),
                (self.profiles, "profiles", "profile", None, None),
                (self.external, "x_tab", "globe", None, None),
                (self.maintenance, "maintenance", "tool", None, "nav_system"),
                (self.diagnostics, "diagnostics", "warn", None, None),
                (self.operations, "operations", "play", None, None),
                (self.history, "history", "history", None, None),
                (self.settings, "settings", "settings", None, "nav_program"),
                (self.help, "help", "help", None, None)):
            self.addTab(page, tr(title), picture, extra, section and tr(section))
        self.add_overlay(self.wizard)
        self.add_overlay(self.finder)

    def connect_pages(self):
        for source in (self.installed.remove, self.download.install, self.profiles.install, self.history.undo):
            source.connect(self.plan)
        for source in (self.maintenance.request, self.profiles.task, self.settings.update_box.install):
            source.connect(self.task)
        for done in (self.maintenance.refresh, self.history.refresh, self.installed.rescan):
            self.operations.changed.connect(done)
        self.operations.updated.connect(self.restart)
        self.operations.changed.connect(self.home.refresh)
        self.home.request.connect(self.task)
        self.settings.request.connect(self.task)
        self.diagnostics.request.connect(self.task)
        self.finder.closed.connect(lambda: self.setCurrentWidget(self.home))
        self.home.open.connect(self.go_to)
        self.external.changed.connect(self.installed.rescan)
        self.installed.loaded.connect(self.profiles.refresh)
        self.installed.find_online.connect(self.find_online)
        self.settings.wizard.connect(self.assistant)
        self.settings.restart.connect(self.start_again)
        self.settings.imported.connect(self.show_imported)
        self.wizard.done.connect(self.assisted)
        self.installed.loaded.connect(self.download.show_rows)
        self.settings.update_box.found.connect(
            lambda: self.setTabText(self.indexOf(self.settings), "● " + tr("settings")))

    def busy(self):
        return self.operations.busy() or self.external.busy()

    # ---- requests from the pages ----
    def plan(self, *request):
        self.operate(self.operations.plan, request)

    def task(self, *request):
        self.operate(self.operations.task, request)

    def operate(self, start, request):
        """Show the operation; say so when the click cannot be served because another one runs."""
        if self.operations.busy():
            toast.show(tr("busy_wait"))
        else:
            start(*request)
        self.setCurrentWidget(self.operations)

    def find_online(self, name):
        self.setCurrentWidget(self.download)
        self.download.look_for(name)

    def show_imported(self):
        self.profiles.reload(tr("moved"))
        self.setCurrentWidget(self.profiles)

    def find_anywhere(self):
        self.finder.start()
        self.show_overlay(self.finder, tr("search_title"))
        self.finder.field.setFocus()

    def search_entries(self):
        entries = []
        for index, button in enumerate(self.buttons):
            title = button.text().strip().removeprefix("● ")
            entries.append((title, tr("page"), lambda i=index: self.setCurrentIndex(i)))
        for page, key in ((self.settings, "settings"), (self.diagnostics, "diagnostics")):
            entries += settings_entries(self, page, tr(key))
        for package in self.installed.packages:
            if package.category == "app":
                def go(name=package.name):
                    self.setCurrentWidget(self.installed)
                    self.installed.search.setText(name)
                entries.append((package.name, tr("installed"), go))
        return entries

    def go_to(self, place):
        if place == "profiles":
            self.setCurrentWidget(self.profiles)
        else:
            self.setCurrentWidget(self.maintenance)
            self.maintenance.setCurrentWidget(self.maintenance.drivers) if place == "drivers" else self.maintenance.setCurrentIndex(0)

    def assistant(self):
        self.wizard.start()
        self.show_overlay(self.wizard, tr("wizard"))

    def assisted(self, queue):
        settings().setValue("wizard_done", True)
        self.settings.show_tray()
        self.setCurrentWidget(self.installed)
        if queue:
            self.task("wizard", None, queue)

    def first_start(self):
        if not settings().value("wizard_done", False, type=bool):
            QTimer.singleShot(1500, self.assistant)

    def start_again(self):
        """Close and start a new copy, unless an operation is running."""
        if self.busy():
            return
        if self.instance:
            self.instance.close()           # let the new copy become the only one
        subprocess.Popen(["sh", "-c", "sleep 1; exec pkgmaster"], start_new_session=True)
        QApplication.quit()

    def restart(self):
        """After a self-update: start the new version in place of this one."""
        def restart_if_newer(version):
            if version not in ("", __version__):
                self.start_again()
        tasks.run(lambda: run(["rpm", "-q", "--qf", "%{VERSION}", "pkgmaster"]), restart_if_newer)

    def closeEvent(self, event):
        # never kill a running package transaction
        if desktop.keep_in_tray():
            event.ignore()
            self.hide()
        elif self.busy():
            event.ignore()
        else:
            event.accept()
            QApplication.quit()
