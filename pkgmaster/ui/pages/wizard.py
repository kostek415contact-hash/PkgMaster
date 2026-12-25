"""First-run assistant: sources, profiles, a few settings, then one installation queue."""
import os
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QCheckBox, QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWizard, QWizardPage
from ...core import about, maintenance, profiles, services
from ...core.commands import wizard_queue
from ...core.scanner import run
from ...i18n import tr
from .. import tasks
from ..store import settings

class Wizard(QWizard):
    def __init__(self, packages, parent=None):
        super().__init__(parent)
        self.packages = packages
        self.setWindowTitle(tr("wizard"))
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)
        self.resize(720, 560)
        box = self.page("w_sources", "w_sources_hint")
        self.fusion = QCheckBox("RPM Fusion", checked=True)
        if os.path.exists("/etc/yum.repos.d/rpmfusion-free.repo"):
            self.fusion.setChecked(False)
            self.fusion.setEnabled(False)
        self.flathub = QCheckBox("Flathub", checked=True)
        tasks.run(lambda: run(["flatpak", "remotes"]), self.known_remotes)
        box.addWidget(self.fusion)
        box.addWidget(self.flathub)
        box = self.page("w_profiles", "w_profiles_hint")
        self.list = QListWidget()
        for key, data in profiles.BUILTIN.items():
            titles = ", ".join(about.program(n)[0] for n in data["rpms"] + data["flatpaks"])
            item = QListWidgetItem(f"{tr(key)}\n{titles}", self.list)
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setCheckState(Qt.CheckState.Unchecked)
        self.list.setWordWrap(True)
        box.addWidget(self.list)
        box = self.page("w_settings", "w_settings_hint")
        self.background = QCheckBox(tr("t_keep"), checked=settings().value("tray", False, type=bool))
        self.weekly = QCheckBox(tr("weekly"), checked=services.scheduled())
        box.addWidget(self.background)
        box.addWidget(self.weekly)

    def known_remotes(self, remotes):
        if "flathub" in remotes:
            self.flathub.setChecked(False)

    def page(self, title, hint):
        page = QWizardPage()
        page.setTitle(tr(title))
        box = QVBoxLayout(page)
        box.addWidget(QLabel(tr(hint), wordWrap=True))
        self.addPage(page)
        return box

    def result_queue(self):
        items = (self.list.item(i) for i in range(self.list.count()))
        chosen = [i.data(Qt.ItemDataRole.UserRole) for i in items if i.checkState() == Qt.CheckState.Checked]
        return wizard_queue(self.fusion.isChecked(), self.flathub.isChecked(), chosen, self.packages)

    def apply_settings(self):
        settings().setValue("tray", self.background.isChecked())
        maintenance.background(self.background.isChecked())
        weekly = self.weekly.isChecked()
        tasks.run(lambda: services.schedule(weekly))
