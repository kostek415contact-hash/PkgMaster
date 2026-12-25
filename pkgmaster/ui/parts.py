"""Small pieces shared by the settings and diagnostics sections."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
from ..i18n import tr
from .rows import SettingRow

def buttons(*pairs):
    """A row of buttons: (translation key, action)."""
    holder = QWidget()
    row = QHBoxLayout(holder)
    row.setContentsMargins(0, 10, 0, 0)
    for key, action in pairs:
        button = QPushButton(tr(key))
        button.clicked.connect(lambda _=False, f=action: f())
        row.addWidget(button)
    row.addStretch()
    return holder

def button(text, action):
    push = QPushButton(text)
    push.clicked.connect(lambda _=False: action())
    return push

def note(text=""):
    label = QLabel(text, objectName="hint", wordWrap=True)
    label.setContentsMargins(0, 6, 0, 6)
    label.setTextFormat(Qt.TextFormat.PlainText)        # much of it comes from the system
    return label

def value(text):
    label = QLabel(text)
    label.setTextFormat(Qt.TextFormat.PlainText)
    return label

class Listing(QWidget):
    """Rows that are replaced when new data arrives."""
    def __init__(self):
        super().__init__()
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(0)

    def clear(self):
        while self.box.count():
            widget = self.box.takeAt(0).widget()
            if widget:
                widget.hide()
                widget.deleteLater()

    def add(self, title, control=None):
        self.box.addWidget(SettingRow(title, control or QWidget()))

    def text(self, text):
        self.box.addWidget(note(text))
