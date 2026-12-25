"""Panel with what is known about one program. Stays inside the window."""
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
from ..core import about
from ..core.catalog import details
from ..i18n import tr
from . import tasks

class Details(QFrame):
    def __init__(self):
        super().__init__(objectName="ask")
        self.url, self.wanted = "", None
        box, top = QVBoxLayout(self), QHBoxLayout()
        self.title = QLabel(objectName="title")
        self.web = QPushButton(tr("website"))
        self.shut = QPushButton(tr("close"))
        top.addWidget(self.title, 1)
        top.addWidget(self.web)
        top.addWidget(self.shut)
        box.addLayout(top)
        self.text = QLabel(wordWrap=True)
        self.meta = QLabel(objectName="hint", wordWrap=True)
        for label in (self.text, self.meta):
            label.setTextFormat(Qt.TextFormat.PlainText)      # package data is not markup
            box.addWidget(label)
        self.web.clicked.connect(lambda _: QDesktopServices.openUrl(QUrl(self.url)))
        self.shut.clicked.connect(lambda _: self.hide())
        self.hide()

    def show_program(self, name, source, title, short):
        self.wanted = (name, source)
        self.title.setText(title)
        base = "\n".join(t for t in (short, about.when(name)) if t)
        self.text.setText(base)
        origin = f"{source} · {name}"
        self.meta.setText(origin + " · " + tr("searching"))
        self.web.setEnabled(False)
        self.show()
        def fill(info):
            if self.wanted != (name, source):       # another card was opened meanwhile
                return
            self.url = info["url"]
            self.web.setEnabled(bool(self.url))
            self.meta.setText(" · ".join(t for t in (origin, info["size"] and tr("size_installed", info["size"])) if t))
            if info["description"]:
                self.text.setText(base + "\n\n" + info["description"])
        tasks.run(lambda: details(name, source), fill, lambda _: self.meta.setText(origin))
