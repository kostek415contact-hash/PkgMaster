"""Search dnf and Flatpak; results as cards."""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QLabel, QLineEdit, QMenu, QPushButton, QVBoxLayout, QWidget
from ...core.catalog import install_command, search
from ...i18n import tr
from .. import tasks
from ..cards import Card, CardList
from ..details import Details

class DownloadPage(QWidget):
    install = pyqtSignal(str, list, list)

    def __init__(self, packages=lambda: ()):
        super().__init__()
        self.packages, self.rows, self.failed = packages, [], []
        self.field = QLineEdit(placeholderText=tr("find"), objectName="pill", clearButtonEnabled=True)
        self.go = QPushButton(tr("search"), objectName="primary")
        self.copy = QPushButton(tr("copy"), enabled=False)
        self.status = QLabel(objectName="hint")
        self.list = CardList()
        top, foot, box = QHBoxLayout(), QHBoxLayout(), QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        top.addWidget(self.field, 1)
        top.addWidget(self.go)
        foot.addWidget(self.status, 1)
        foot.addWidget(self.copy)
        box.addLayout(top)
        box.addWidget(self.list, 1)
        self.details = Details()
        box.addWidget(self.details)
        self.list.opened.connect(lambda c: self.details.show_program(c.data[0], c.data[1], c.title, c.text))
        box.addLayout(foot)
        self.go.clicked.connect(self.start)
        self.field.returnPressed.connect(self.start)
        self.copy.clicked.connect(self.copy_command)
        self.list.pressed_button.connect(self.ask_install)
        self.list.selectionModel().currentChanged.connect(lambda index, _: self.copy.setEnabled(index.isValid()))
        self.list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self.menu)

    def start(self):
        if not self.go.isEnabled():
            return
        self.go.setEnabled(False)
        self.status.setText(tr("searching"))
        text = self.field.text()
        tasks.run(lambda: search(text), lambda found: self.fill(*found), lambda error: self.fill([], [error]))

    def look_for(self, name):
        self.field.setText(name)
        self.start()

    def fill(self, rows, failed):
        self.go.setEnabled(True)
        self.copy.setEnabled(False)
        self.details.hide()
        self.rows, self.failed = rows, failed
        self.show_rows()
        text = tr("results", len(rows))
        if failed:
            text += " · " + tr("failed", ", ".join(failed))
        self.status.setText(text)

    def show_rows(self):
        have = {(p.source, p.name) for p in self.packages()}
        cards = []
        for name, source, size, origin, summary in self.rows:
            there = (source, name) in have
            chips = [(f"{source} · {origin.split(',')[0]}", "#9db6d0")]
            if size:
                chips.append((f"{size / 1e6:.1f} MB", "#8f8f8f"))
            title = name if source == "rpm" else summary.split(":", 1)[0] or name
            text = summary if source == "rpm" else summary.split(":", 1)[-1].strip()
            cards.append(Card(name, title, text, chips, button=tr("have" if there else "install_one"),
                              live=not there, data=(name, source, origin)))
        self.list.show_cards(cards)

    def ask_install(self, card):
        name, source, origin = card.data
        if source == "rpm":
            self.install.emit("install", [name], [])
        else:
            self.install.emit("install", [], [(name, origin.split(",")[0])])

    def menu(self, position):
        index = self.list.indexAt(position)
        if index.isValid():
            self.list.setCurrentIndex(index)
            popup = QMenu(self)
            popup.addAction(tr("copy"), self.copy_command)
            popup.exec(self.list.viewport().mapToGlobal(position))

    def copy_command(self):
        card = self.list.current()
        if card:
            command = install_command(*card.data)
            QApplication.clipboard().setText(command)
            self.status.setText(tr("copied", command))
