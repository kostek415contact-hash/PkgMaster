"""Settings: sections for this program, and separately sections that change the computer and KDE."""
import tarfile
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFileDialog, QLabel
from ...core import kde, maintenance, profiles, transfer
from ...i18n import chosen, choose, tr
from .. import root, tasks, toast
from ..rows import Combo, SettingRow, Sections, Switch
from ..inline import InlineBar
from ..parts import buttons
from ..store import jobs, settings
from . import appearance, desktop, hardware, system

class SettingsPage(Sections):
    wizard = pyqtSignal()
    restart = pyqtSignal()
    imported = pyqtSignal()
    request = pyqtSignal(str, object, list)     # an operation to show and confirm

    def __init__(self, packages=lambda: ()):
        super().__init__()
        self.packages = packages
        self.loaders = []
        self.add_group(tr("g_program"))
        self.general(self.add(tr("s_general"), "settings", tr("h_program")))
        appearance.build(self.add(tr("look"), "profile", tr("h_program")))
        self.update_box = system.SelfUpdate()
        self.add(tr("s_update"), "update").addWidget(self.update_box)
        self.add_group(tr("g_computer"))
        desktop.about_computer(self.add(tr("x_about"), "help"))
        desktop.default_programs(self.add(tr("x_defaults"), "globe", tr("h_system")))
        desktop.kde_sections(self)
        hardware.sections(self)
        self.add_group(tr("g_system"))
        self.kde(self.add(tr("kde_basic"), "tool", tr("h_system")))
        themes = self.add(tr("themes"), "globe", tr("h_system"))
        system.kde_themes(themes)
        desktop.icon_themes(themes)
        system.auto_update(self.add(tr("auto"), "update", tr("h_system")))
        self.moving(self.add(tr("move"), "box", tr("h_system")))

    def on_first_show(self, load):
        """Reading monitors, devices and the like waits until the page is opened."""
        self.loaders.append(load)

    def showEvent(self, event):
        super().showEvent(event)
        loaders, self.loaders = self.loaders, []
        for load in loaders:
            load()

    # ---- this program ----
    def general(self, column):
        store = settings()
        count = Combo()
        count.addItems([str(n) for n in range(1, 21)])
        count.setCurrentIndex(jobs() - 1)
        count.currentIndexChanged.connect(lambda i: store.setValue("jobs", i + 1))
        row = SettingRow(tr("jobs"), count, tr("d_jobs"))
        row.default(count.currentIndex, count.setCurrentIndex, 4, count.currentIndexChanged)
        column.addWidget(row)

        tray = Switch()
        tray.setChecked(store.value("tray", False, type=bool))
        def background(on):
            settings().setValue("tray", on)
            maintenance.background(on)
        tray.toggled.connect(background)
        self.tray = tray
        row = SettingRow(tr("t_keep"), tray, tr("d_tray"))
        row.default(tray.isChecked, tray.setChecked, False, tray.toggled)
        column.addWidget(row)

        language = Combo()
        for value, text in (("", tr("lang_auto")), ("pl", "Polski"), ("en", "English")):
            language.addItem(text, value)
        language.setCurrentIndex(max(0, language.findData(chosen())))
        again = buttons(("restart", self.restart.emit))
        again.hide()
        def changed(_):
            try:
                choose(language.currentData())
            except OSError:
                return
            again.show()
        language.currentIndexChanged.connect(changed)
        column.addWidget(SettingRow(tr("language"), language, tr("d_language")))
        column.addWidget(again)
        column.addWidget(buttons(("w_again", self.wizard.emit)))

        ask = Switch()
        ask.setChecked(root.every_time())
        def every(on):
            settings().setValue("ask_every_time", on)
            if on:
                if not root.session().jobs:
                    root.session().close()
        ask.toggled.connect(every)
        row = SettingRow(tr("ask_every"), ask, tr("d_ask_every"))
        row.default(ask.isChecked, ask.setChecked, False, ask.toggled)
        column.insertWidget(column.count() - 1, row)

    def show_tray(self):
        """The first-start page may have changed it."""
        self.tray.blockSignals(True)
        self.tray.setChecked(settings().value("tray", False, type=bool))
        self.tray.blockSignals(False)
        self.tray.update()

    # ---- another computer ----
    def moving(self, column):
        column.addWidget(QLabel(tr("d_move"), objectName="hint", wordWrap=True))
        self.ask = InlineBar()
        column.addWidget(self.ask)
        column.addWidget(buttons(("move_save", self.move_out), ("move_load", self.move_in)))

    def move_out(self):
        packages = self.packages()
        if not packages:
            self.ask.message(tr("searching"))
            return
        path, _ = QFileDialog.getSaveFileName(self, tr("move_save"), "moj-system.pkgmaster", "*.pkgmaster")
        if path:
            try:
                transfer.export(path, profiles.current(packages))
                self.ask.message(tr("saved", path))
            except OSError as error:
                self.ask.message(str(error))

    def move_in(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("move_load"), "", "*.pkgmaster")
        if not path:
            return
        try:
            data = transfer.read(path)
        except (OSError, ValueError) as error:
            self.ask.message(str(error))
            return
        def load():
            try:
                profiles.store(tr("moved"), data)
                kde.restore(path)
            except (OSError, ValueError, tarfile.TarError) as error:
                self.ask.message(str(error))
                return
            self.imported.emit()
        self.ask.confirm(tr("move_confirm"), load)

    # ---- KDE ----
    def kde(self, column):
        self.status = QLabel(objectName="hint", wordWrap=True)
        self.switches, self.rows = [], []
        for key, file, group, entry, default, on, off in kde.SETTINGS:
            check = Switch()
            check.setEnabled(False)         # until the current value is read
            row = SettingRow(tr(key), check, tr("d_kde"))
            column.addWidget(row)
            self.switches.append(check)
            self.rows.append(row)
        if kde.available():                 # reading takes a process per setting: not on the UI thread
            tasks.run(lambda: [kde.read(f, g, e, d) != off for _, f, g, e, d, _, off in kde.SETTINGS],
                      self.show_kde, self.status.setText)
        column.addWidget(buttons(("k_backup", self.save), ("k_restore", self.load)))
        column.addWidget(self.status)

    def show_kde(self, states):
        for check, row, on, (_, file, group, entry, default, yes, no) in zip(self.switches, self.rows, states, kde.SETTINGS):
            check.setChecked(on)
            check.setEnabled(True)
            check.toggled.connect(lambda state, a=(file, group, entry), v=(yes, no): self.change(a, v[0] if state else v[1]))
            row.default(check.isChecked, check.setChecked, default != no, check.toggled)     # KDE's own default

    def change(self, where, value):
        self.status.setText(tr("relogin"))
        tasks.run(lambda: kde.write(*where, value), lambda _: toast.show(tr("saved_now")), self.status.setText)

    def save(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("k_backup"), "kde-backup.tar.gz", "*.tar.gz")
        if path:
            try:
                kde.backup(path)
                self.status.setText(tr("saved", path))
            except OSError as error:
                self.status.setText(str(error))

    def load(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("k_restore"), "", "*.tar.gz")
        if path:
            try:
                kde.restore(path)
                self.status.setText(tr("relogin"))
            except (OSError, tarfile.TarError) as error:
                self.status.setText(str(error))
