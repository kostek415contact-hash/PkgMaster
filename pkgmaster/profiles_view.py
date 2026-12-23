from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QFileDialog, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMessageBox,
    QPushButton, QVBoxLayout, QWidget)
from . import profiles
from .i18n import tr
from .ops import HELPER

FLATHUB = ["flatpak", "remote-add", "--if-not-exists", "flathub", "https://dl.flathub.org/repo/flathub.flatpakrepo"]

class Profiles(QWidget):
    install = pyqtSignal(str, list, list)
    task = pyqtSignal(str, object, list)

    def __init__(self, packages):
        super().__init__()
        self.packages = packages        # callable returning the last scan
        box = QVBoxLayout(self)
        intro = QLabel(tr("welcome"), wordWrap=True)
        box.addWidget(intro)
        sources = QHBoxLayout()
        for key, command in (("rpmfusion", [*HELPER, "run", "rpmfusion"]), ("flathub", FLATHUB)):
            button = QPushButton(tr(key))
            button.clicked.connect(lambda _, k=key, c=command: self.task.emit(k, None, [list(c)]))
            sources.addWidget(button)
        box.addLayout(sources)
        self.list = QListWidget()
        for key, data in profiles.BUILTIN.items():
            item = QListWidgetItem(f"{tr(key)}: {', '.join(data['rpms'])}", self.list)
            item.setData(256, profiles.clean(data))
        box.addWidget(self.list)
        row = QHBoxLayout()
        for key, action in (("p_apply", self.apply), ("p_save", self.save), ("p_load", self.load)):
            button = QPushButton(tr(key))
            button.clicked.connect(action)
            row.addWidget(button)
        box.addLayout(row)

    def apply(self, *_, profile=None):
        item = self.list.currentItem()
        profile = profile or (item and item.data(256))
        if not profile or not self.packages():
            return
        rpms, flatpaks = profiles.missing(profile, self.packages())
        if profile["settings"]:
            profiles.apply_settings(profile)
        if rpms or flatpaks:
            self.install.emit("install", rpms, [(n, "flathub") for n in flatpaks])
        else:
            QMessageBox.information(self, tr("profiles"), tr("nothing"))

    def save(self):
        if not self.packages():
            return
        path, _ = QFileDialog.getSaveFileName(self, tr("p_save"), "profile.json", "*.json")
        if path:
            try:
                profiles.save(path, profiles.current(self.packages()))
            except OSError as error:
                QMessageBox.warning(self, tr("profiles"), str(error))

    def load(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("p_load"), "", "*.json")
        if not path:
            return
        try:
            data = profiles.load(path)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, tr("profiles"), str(error))
            return
        summary = "\n".join(data["rpms"] + data["flatpaks"])
        box = QMessageBox(QMessageBox.Icon.Question, tr("p_load"), tr("p_confirm", len(data["rpms"]) + len(data["flatpaks"])),
                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, self)
        box.setDetailedText(summary)
        if box.exec() == QMessageBox.StandardButton.Yes:
            self.apply(profile=data)
