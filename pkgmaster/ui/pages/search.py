"""Ctrl+K: one field for pages, settings and installed programs."""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout, QWidget
from ...i18n import tr
from ..rows import SettingRow

def match(text, entries, limit=40):
    """Entries (title, where, action) containing every word of the text; titles starting with it first."""
    words = text.casefold().split()
    if not words:
        return []
    found = [e for e in entries if all(w in f"{e[0]} {e[1]}".casefold() for w in words)]
    return sorted(found, key=lambda e: not e[0].casefold().startswith(words[0]))[:limit]

def settings_entries(window, page, page_title):
    """Every section and row of a Sections page."""
    result = []
    for i in range(page.menu.count()):
        item = page.menu.item(i)
        index = item.data(Qt.ItemDataRole.UserRole)
        if index is None:
            continue
        def go(row=i):
            window.setCurrentWidget(page)
            page.search.clear()
            page.menu.setCurrentRow(row)
        result.append((item.text(), page_title, go))
        for row in page.stack.widget(index).findChildren(SettingRow):
            result.append((row.title, f"{page_title} · {item.text()}", go))
    return result

class SearchPage(QWidget):
    closed = pyqtSignal()

    def __init__(self, entries):
        super().__init__()
        self.source, self.entries = entries, []
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        self.field = QLineEdit(placeholderText=tr("search_all"), objectName="pill", clearButtonEnabled=True)
        self.results = QListWidget()
        box.addWidget(self.field)
        box.addWidget(self.results, 1)
        self.field.textChanged.connect(self.show_results)
        self.field.returnPressed.connect(lambda: self.choose(self.results.currentRow()))
        self.results.itemActivated.connect(lambda item: self.choose(self.results.row(item)))
        self.results.itemClicked.connect(lambda item: self.choose(self.results.row(item)))
        self.found = []

    def start(self):
        self.entries = self.source()
        self.field.clear()
        self.results.clear()
        self.field.setFocus()

    def show_results(self, text):
        self.found = match(text, self.entries)
        self.results.clear()
        for title, where, _ in self.found:
            QListWidgetItem(f"{title}    —    {where}", self.results)
        self.results.setCurrentRow(0)

    def choose(self, number):
        if 0 <= number < len(self.found):
            self.found[number][2]()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.closed.emit()
        elif event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up):
            step = 1 if event.key() == Qt.Key.Key_Down else -1
            self.results.setCurrentRow(max(0, min(self.results.count() - 1, self.results.currentRow() + step)))
        else:
            super().keyPressEvent(event)
