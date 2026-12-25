from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QIcon
from PyQt6.QtWidgets import (QFileDialog, QHBoxLayout, QHeaderView, QInputDialog, QLabel, QListWidget,
    QListWidgetItem, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from . import about, profiles, theme
from .icons import icon, index
from .i18n import tr
from .ops import HELPER

FLATHUB = ["flatpak", "remote-add", "--if-not-exists", "flathub", "https://dl.flathub.org/repo/flathub.flatpakrepo"]
ICONS = {"p_games": "applications-games", "p_office": "applications-office", "p_media": "applications-multimedia",
         "p_graphics": "applications-graphics", "p_dev": "applications-development",
         "p_cad": "applications-engineering", "p_net": "applications-internet", "p_tools": "applications-utilities"}

class Profiles(QWidget):
    install = pyqtSignal(str, list, list)
    task = pyqtSignal(str, object, list)

    def __init__(self, packages):
        super().__init__()
        self.packages = packages        # callable returning the last scan
        outer = QHBoxLayout(self)
        left, right = QVBoxLayout(), QVBoxLayout()
        outer.addLayout(left)
        outer.addLayout(right, 1)
        self.list = QListWidget()
        self.list.setFixedWidth(260)
        left.addWidget(self.list, 1)
        self.button(left, "p_new", "list-add", self.new)
        self.button(left, "p_save", "document-save", self.snapshot)
        self.button(left, "p_load", "document-open", self.load)
        self.title = QLabel(objectName="heading")
        right.addWidget(self.title)
        right.addWidget(QLabel(tr("welcome"), objectName="hint", wordWrap=True))
        sources = QHBoxLayout()
        for key, command in (("rpmfusion", [*HELPER, "run", "rpmfusion"]), ("flathub", FLATHUB)):
            self.button(sources, key, "list-add", lambda k=key, c=command: self.task.emit(k, None, [list(c)]))
        sources.addStretch()
        self.button(sources, "p_all", "edit-select-all", lambda: self.mark(True))
        self.button(sources, "p_none", "edit-select-none", lambda: self.mark(False))
        right.addLayout(sources)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([tr(k) for k in ("name", "description", "source", "p_status")])
        head = self.table.horizontalHeader()
        head.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        head.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        head.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self.table.setColumnWidth(0, 250)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(42)
        self.table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        right.addWidget(self.table, 1)
        foot = QHBoxLayout()
        self.button(foot, "p_add", "list-add", self.add)
        self.button(foot, "p_remove", "list-remove", self.remove)
        self.button(foot, "p_export", "document-export", self.export)
        self.drop = self.button(foot, "p_delete", "edit-delete", self.delete)
        foot.addStretch()
        self.go = self.button(foot, "p_apply", "download", self.apply)
        self.go.setObjectName("primary")
        right.addLayout(foot)
        self.list.currentRowChanged.connect(self.show_profile)
        self.table.itemChanged.connect(self.count)
        self.reload()

    def button(self, layout, key, theme_icon, action):
        button = QPushButton(tr(key))
        button.setIcon(icon(theme_icon))
        button.clicked.connect(lambda _: action())
        layout.addWidget(button)
        return button

    def reload(self, select=None):
        self.entries = [(tr(k), profiles.clean(v), ICONS[k], False) for k, v in profiles.BUILTIN.items()]
        self.entries += [(n, p, "bookmarks", True) for n, p in profiles.own().items()]
        self.list.blockSignals(True)
        self.list.clear()
        for name, _, picture, mine in self.entries:
            QListWidgetItem(icon(picture), f"{name} {tr('p_own')}" if mine else name, self.list)
        self.list.blockSignals(False)
        row = next((i for i, e in enumerate(self.entries) if e[0] == select and e[3]), 0)
        self.list.setCurrentRow(row)
        self.show_profile()

    def current(self):
        row = self.list.currentRow()
        return self.entries[row] if 0 <= row < len(self.entries) else None

    def show_profile(self, *_):
        entry = self.current()
        if not entry:
            return
        name, profile, picture, mine = entry
        self.title.setText(f"{name} · {len(profile['rpms']) + len(profile['flatpaks'])}")
        self.drop.setEnabled(mine)
        have = {(p.source, p.name) for p in self.packages()}
        rows = [(n, "rpm") for n in profile["rpms"]] + [(n, "flatpak") for n in profile["flatpaks"]]
        self.table.blockSignals(True)
        self.table.setRowCount(len(rows))
        for r, (program, source) in enumerate(rows):
            there = (source, program) in have
            title, text = about.program(program)
            first = QTableWidgetItem(QIcon.fromTheme(index().get(program.lower(), program), icon(picture)), title)
            first.setData(Qt.ItemDataRole.UserRole, (program, source, there))
            first.setCheckState(Qt.CheckState.Unchecked if there else Qt.CheckState.Checked)
            self.table.setItem(r, 0, first)
            first.setToolTip(program)
            state = QTableWidgetItem(tr("p_have" if there else "p_lack"))
            state.setForeground(QColor(theme.shade("#8fb89a" if there else "#e3c58a")))
            for column, item in ((1, QTableWidgetItem(text)), (2, QTableWidgetItem(source)), (3, state)):
                self.table.setItem(r, column, item)
        self.table.blockSignals(False)
        self.count()

    refresh = show_profile

    def mark(self, on):
        for r in range(self.table.rowCount()):
            cell = self.table.item(r, 0)
            if not cell.data(Qt.ItemDataRole.UserRole)[2]:      # installed ones stay unticked
                cell.setCheckState(Qt.CheckState.Checked if on else Qt.CheckState.Unchecked)

    def wanted(self):
        cells = (self.table.item(r, 0) for r in range(self.table.rowCount()))
        picked = [c.data(Qt.ItemDataRole.UserRole) for c in cells if c.checkState() == Qt.CheckState.Checked]
        return [(n, s) for n, s, there in picked if not there]

    def count(self, *_):
        number = len(self.wanted())
        self.go.setText(tr("p_install", number))
        self.go.setEnabled(bool(number) and bool(self.packages()))

    def keep(self, name, profile):
        try:
            profiles.store(name, profile)
        except OSError as error:
            QMessageBox.warning(self, tr("profiles"), str(error))
        self.reload(profiles.safe_name(name))

    def ask_name(self, default=""):
        name, ok = QInputDialog.getText(self, tr("p_new"), tr("p_name"), text=default)
        return profiles.safe_name(name) if ok else ""

    def new(self):
        name = self.ask_name()
        if name:
            self.keep(name, {})

    def snapshot(self):
        name = self.ask_name()
        if name and self.packages():
            self.keep(name, profiles.current(self.packages()))

    def change(self, edit):
        """Edit the current profile; a built-in one is first copied to the user's own."""
        name, profile, _, mine = self.current()
        name = name if mine else self.ask_name(name)
        if name:
            edit(profile)
            self.keep(name, profile)

    def add(self):
        program, ok = QInputDialog.getText(self, tr("p_add"), tr("find"))
        program = program.strip()
        if ok and profiles.NAME.fullmatch(program):
            kind = "flatpaks" if program.count(".") >= 2 else "rpms"
            self.change(lambda p: p[kind].append(program) if program not in p[kind] else None)

    def remove(self):
        cell = self.table.item(self.table.currentRow(), 0)
        if cell:
            program, source, _ = cell.data(Qt.ItemDataRole.UserRole)
            self.change(lambda p: p[source + "s"].remove(program))

    def delete(self):
        name, _, _, mine = self.current()
        if mine and QMessageBox.question(self, tr("p_delete"), name) == QMessageBox.StandardButton.Yes:
            (profiles.FOLDER / f"{name}.json").unlink(missing_ok=True)
            self.reload()

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("p_export"), "profile.json", "*.json")
        if path:
            try:
                profiles.save(path, self.current()[1])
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
        name = self.ask_name(path.rsplit("/", 1)[-1][:-5])
        if name:
            self.keep(name, data)

    def apply(self):
        profile = self.current()[1]
        if profile["settings"]:
            profiles.apply_settings(profile)
        wanted = self.wanted()
        self.install.emit("install", [n for n, s in wanted if s == "rpm"],
                          [(n, "flathub") for n, s in wanted if s == "flatpak"])
