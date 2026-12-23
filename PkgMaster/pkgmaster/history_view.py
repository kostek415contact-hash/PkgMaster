from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHeaderView, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
from .history import inverse, load
from .i18n import tr

class History(QWidget):
    undo = pyqtSignal(str, list, list)

    def __init__(self):
        super().__init__()
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels([tr(k) for k in ("when", "action", "packages")])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.button = QPushButton(tr("undo"), enabled=False)
        box = QVBoxLayout(self)
        box.addWidget(self.table)
        box.addWidget(self.button)
        self.table.itemSelectionChanged.connect(lambda: self.button.setEnabled(bool(self.table.selectedItems())))
        self.button.clicked.connect(lambda: self.undo.emit(*map_lists(inverse(self.entries[self.table.currentRow()]))))
        self.refresh()

    def refresh(self):
        self.entries = load()
        self.table.clearSelection()
        self.table.setRowCount(len(self.entries))
        for row, e in enumerate(self.entries):
            names = e["rpms"] + [f[0] for f in e["flatpaks"]]
            for col, text in enumerate((e["time"], tr("did_" + e["action"]), ", ".join(names))):
                self.table.setItem(row, col, QTableWidgetItem(text))
        self.table.resizeColumnToContents(0)

def map_lists(request):
    action, rpms, flatpaks = request
    return action, list(rpms), list(flatpaks)
