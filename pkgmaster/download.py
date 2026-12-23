from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from .catalog import install_command, search
from .i18n import tr
from .icons import icon

class Search(QThread):
    done = pyqtSignal(list, list)
    def __init__(self, text):
        super().__init__()
        self.text = text
    def run(self):
        self.done.emit(*search(self.text))

class Download(QWidget):
    install = pyqtSignal(str, list, list)
    def __init__(self):
        super().__init__()
        self.worker = None
        self.field = QLineEdit(placeholderText=tr("find"))
        self.go = QPushButton(tr("search"))
        self.copy = QPushButton(tr("copy"), enabled=False)
        self.status = QLabel()
        self.apply = QPushButton(tr("install"), enabled=False)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([tr(k) for k in ("name", "source", "size", "summary")])
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        top, foot, box = QHBoxLayout(), QHBoxLayout(), QVBoxLayout(self)
        top.addWidget(self.field, 1)
        top.addWidget(self.go)
        foot.addWidget(self.status, 1)
        foot.addWidget(self.copy)
        foot.addWidget(self.apply)
        box.addLayout(top)
        box.addWidget(self.table)
        box.addLayout(foot)
        self.go.clicked.connect(self.start)
        self.field.returnPressed.connect(self.start)
        self.table.verticalHeader().hide()
        self.table.itemSelectionChanged.connect(self.picked)
        self.apply.clicked.connect(self.ask_install)
        self.copy.clicked.connect(self.copy_command)

    def start(self):
        if self.worker and self.worker.isRunning():
            return
        self.go.setEnabled(False)
        self.status.setText(tr("searching"))
        self.worker = Search(self.field.text())
        self.worker.done.connect(self.fill)
        self.worker.start()

    def fill(self, rows, failed):
        self.go.setEnabled(True)
        self.table.clearSelection()
        self.table.setRowCount(len(rows))
        for r, (name, source, size, origin, summary) in enumerate(rows):
            for c, text in enumerate((name, f"{source} ({origin})", f"{size / 1e6:.1f} MB" if size else "—", summary)):
                self.table.setItem(r, c, QTableWidgetItem(text))
            self.table.item(r, 0).setIcon(icon(name))
            self.table.item(r, 0).setData(Qt.ItemDataRole.UserRole, (name, source, origin))
        self.table.resizeColumnToContents(0)
        text = tr("results", len(rows))
        if failed:
            text += " · " + tr("failed", ", ".join(failed))
        self.status.setText(text)

    def picked(self):
        on = bool(self.table.selectedItems())
        self.copy.setEnabled(on)
        self.apply.setEnabled(on)

    def ask_install(self):
        name, source, origin = self.table.item(self.table.currentRow(), 0).data(Qt.ItemDataRole.UserRole)
        if source == "rpm":
            self.install.emit("install", [name], [])
        else:
            self.install.emit("install", [], [(name, origin.split(",")[0])])

    def copy_command(self):
        row = self.table.currentRow()
        command = install_command(*self.table.item(row, 0).data(Qt.ItemDataRole.UserRole))
        QApplication.clipboard().setText(command)
        self.status.setText(tr("copied", command))
