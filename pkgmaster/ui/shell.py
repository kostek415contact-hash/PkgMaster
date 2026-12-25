"""Main window: a sidebar with navigation (as in Grafit) next to the pages."""
from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget)
from .lineicons import icon

class Shell(QWidget):
    """Behaves like the parts of QTabWidget the program uses, with the tabs on the left."""
    currentChanged = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.buttons, self.extras = [], []
        self.group = QButtonGroup(self)
        side = QFrame(objectName="side")
        side.setFixedWidth(250)
        column = QVBoxLayout(side)
        column.setContentsMargins(10, 14, 10, 10)
        column.setSpacing(2)
        self.brand = QLabel(objectName="brand")
        column.addWidget(self.brand)
        self.nav, self.below = QVBoxLayout(), QVBoxLayout()
        self.nav.setSpacing(2)
        column.addLayout(self.nav)
        column.addLayout(self.below, 1)
        column.addStretch()
        main = QVBoxLayout()
        main.setContentsMargins(24, 18, 24, 16)
        main.setSpacing(12)
        self.heading = QLabel(objectName="heading")
        self.pages = QStackedWidget()
        main.addWidget(self.heading)
        main.addWidget(self.pages, 1)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        row.addWidget(side)
        row.addLayout(main, 1)

    def addTab(self, page, text, picture, extra=None, section=None):
        """`extra` is a widget shown under the navigation while this page is open."""
        index = self.pages.addWidget(page)
        button = QPushButton("  " + text, objectName="nav", checkable=True)
        button.setIcon(icon(picture))
        button.setIconSize(QSize(18, 18))
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda _=False, i=index: self.setCurrentIndex(i))
        self.group.addButton(button)
        if section is not None:             # a heading before the first button of a group
            self.nav.addWidget(QLabel(section.upper(), objectName="navgroup"))
        self.nav.addWidget(button)
        self.buttons.append(button)
        self.extras.append(extra)
        if extra:
            self.below.addWidget(extra, 1)
            extra.setVisible(False)
        if index == 0:
            self.setCurrentIndex(0)

    def setCurrentIndex(self, index):
        if not 0 <= index < len(self.buttons):
            return
        self.pages.setCurrentIndex(index)
        self.buttons[index].setChecked(True)
        self.heading.setText(self.buttons[index].text().strip().removeprefix("● "))
        for number, extra in enumerate(self.extras):
            if extra:
                extra.setVisible(number == index)
        self.currentChanged.emit(index)

    def add_overlay(self, page):
        """A page without its own button (the first start)."""
        self.pages.addWidget(page)

    def show_overlay(self, page, title):
        self.pages.setCurrentWidget(page)
        self.group.setExclusive(False)
        for button in self.buttons:
            button.setChecked(False)
        self.group.setExclusive(True)
        for extra in self.extras:
            if extra:
                extra.setVisible(False)
        self.heading.setText(title)

    def setCurrentWidget(self, page):
        self.setCurrentIndex(self.pages.indexOf(page))

    def currentWidget(self):
        return self.pages.currentWidget()

    def indexOf(self, page):
        return self.pages.indexOf(page)

    def setTabText(self, index, text):
        self.buttons[index].setText("  " + text)
