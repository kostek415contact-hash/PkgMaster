"""Guide and list of changes, inside the program."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel
from ...core.news import GUIDE, NEWS
from ...i18n import LANG, tr
from ..rows import Sections

def local(pair):
    return pair[1] if LANG == "pl" else pair[0]

def text(html):
    label = QLabel(html, wordWrap=True)
    label.setTextFormat(Qt.TextFormat.RichText)
    label.setContentsMargins(0, 0, 0, 10)
    label.setOpenExternalLinks(True)
    return label

class HelpPage(Sections):
    def __init__(self):
        super().__init__()
        self.add_group(tr("guide"))
        for title, paragraphs in GUIDE:
            column = self.add(local(title), "help")
            for paragraph in paragraphs:
                column.addWidget(text(local(paragraph)))
        self.add_group(tr("news"))
        column = self.add(tr("news"), "history")
        for version, changes in NEWS:
            column.addWidget(QLabel(version, objectName="title"))
            column.addWidget(text("".join(f"• {local(change)}<br>" for change in changes)))
