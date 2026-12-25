"""First start, inside the main window: sources, profiles, a few settings, then one installation queue."""
import os
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QFileDialog, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget)
from ...core import about, kde, maintenance, profiles, services, transfer
from ...core.commands import wizard_queue
from ...core.scanner import run
from ...i18n import tr
from .. import tasks
from ..rows import SettingRow, Switch
from ..store import settings

class WizardPage(QWidget):
    done = pyqtSignal(list)         # commands to run; empty when skipped

    def __init__(self, packages):
        super().__init__()
        self.packages = packages        # callable returning the last scan
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.title = QLabel(objectName="title")
        self.hint = QLabel(objectName="hint", wordWrap=True)
        self.steps = QStackedWidget()
        self.titles = []
        outer.addWidget(self.title)
        outer.addWidget(self.hint)
        outer.addWidget(self.steps, 1)

        box = self.step("w_sources", "w_sources_hint")
        self.fusion, self.flathub = Switch(), Switch()
        box.addWidget(SettingRow("RPM Fusion", self.fusion))
        box.addWidget(SettingRow("Flathub", self.flathub))
        box.addStretch()
        box = self.step("w_profiles", "w_profiles_hint")
        self.list = QListWidget()
        self.list.setWordWrap(True)
        for key, data in profiles.BUILTIN.items():
            titles = ", ".join(about.program(n)[0] for n in data["rpms"] + data["flatpaks"])
            item = QListWidgetItem(f"{tr(key)}\n{titles}", self.list)
            item.setData(Qt.ItemDataRole.UserRole, key)
        box.addWidget(self.list)
        self.from_file = QPushButton(tr("move_load"))
        self.from_file.clicked.connect(lambda _: self.load_file())
        box.addWidget(self.from_file)
        self.moved_from = None
        box = self.step("w_settings", "w_settings_hint")
        self.background, self.weekly = Switch(), Switch()
        box.addWidget(SettingRow(tr("t_keep"), self.background))
        box.addWidget(SettingRow(tr("weekly"), self.weekly))
        box.addStretch()

        row = QHBoxLayout()
        self.skip, self.back = QPushButton(tr("skip")), QPushButton(tr("back"))
        self.forward = QPushButton(objectName="primary")
        row.addWidget(self.skip)
        row.addStretch()
        row.addWidget(self.back)
        row.addWidget(self.forward)
        outer.addLayout(row)
        self.skip.clicked.connect(lambda _: self.done.emit([]))
        self.back.clicked.connect(lambda _: self.show_step(self.steps.currentIndex() - 1))
        self.forward.clicked.connect(lambda _: self.next())

    def step(self, title, hint):
        page = QWidget()
        box = QVBoxLayout(page)
        box.setContentsMargins(0, 8, 0, 8)
        self.steps.addWidget(page)
        self.titles.append((title, hint))
        return box

    def load_file(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("move_load"), "", "*.pkgmaster")
        if path:
            try:
                self.add_moved(path, transfer.read(path))
            except (OSError, ValueError) as error:
                self.hint.setText(str(error))

    def add_moved(self, path, data):
        self.moved_from = path
        names = ", ".join(about.program(n)[0] for n in data["rpms"] + data["flatpaks"])
        item = QListWidgetItem(f"{tr('moved')}\n{names}", self.list)
        item.setData(Qt.ItemDataRole.UserRole, data)
        item.setCheckState(Qt.CheckState.Checked)

    def start(self):
        """From the first step, with the current state of the system."""
        added = os.path.exists("/etc/yum.repos.d/rpmfusion-free.repo")
        self.fusion.setChecked(not added)
        self.fusion.setEnabled(not added)
        self.flathub.setChecked(True)
        tasks.run(lambda: run(["flatpak", "remotes"]), self.known_remotes)
        while self.list.count() > len(profiles.BUILTIN):
            self.list.takeItem(self.list.count() - 1)
        self.moved_from = None
        for i in range(self.list.count()):
            self.list.item(i).setCheckState(Qt.CheckState.Unchecked)
        self.background.setChecked(settings().value("tray", False, type=bool))
        self.weekly.setChecked(services.scheduled())
        self.show_step(0)

    def known_remotes(self, remotes):
        if "flathub" in remotes:
            self.flathub.setChecked(False)

    def show_step(self, number):
        self.steps.setCurrentIndex(number)
        title, hint = self.titles[number]
        self.title.setText(tr(title))
        self.hint.setText(tr(hint))
        self.back.setEnabled(number > 0)
        self.forward.setText(tr("finish" if number == len(self.titles) - 1 else "next"))

    def next(self):
        if self.steps.currentIndex() < len(self.titles) - 1:
            self.show_step(self.steps.currentIndex() + 1)
        else:
            self.apply_settings()
            self.done.emit(self.result_queue())

    def result_queue(self):
        items = (self.list.item(i) for i in range(self.list.count()))
        chosen = [i.data(Qt.ItemDataRole.UserRole) for i in items if i.checkState() == Qt.CheckState.Checked]
        return wizard_queue(self.fusion.isChecked(), self.flathub.isChecked(), chosen, self.packages())

    def apply_settings(self):
        settings().setValue("tray", self.background.isChecked())
        maintenance.background(self.background.isChecked())
        if self.moved_from and any(self.list.item(i).checkState() == Qt.CheckState.Checked
                                   for i in range(len(profiles.BUILTIN), self.list.count())):
            try:
                kde.restore(self.moved_from)
            except (OSError, ValueError):
                pass
        weekly = self.weekly.isChecked()
        tasks.run(lambda: services.schedule(weekly))
