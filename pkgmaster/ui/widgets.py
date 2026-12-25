from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
from . import theme
from .lineicons import pixmap

class Picture(QWidget):
    """A line icon in the accent colour of the current theme."""
    def __init__(self, name, size=32):
        super().__init__()
        self.name, self.size = name, size
        self.setFixedSize(size, size)

    def paintEvent(self, _):
        QPainter(self).drawPixmap(0, 0, pixmap(self.name, theme.accent(), self.size))

def card(picture_name, title, text, button, action):
    frame = QFrame(objectName="card")
    row = QHBoxLayout(frame)
    words = QVBoxLayout()
    words.addWidget(QLabel(title, objectName="title"))
    words.addWidget(QLabel(text, objectName="hint", wordWrap=True))
    push = QPushButton(button, objectName="primary")
    push.clicked.connect(lambda _: action())
    row.addWidget(Picture(picture_name))
    row.addLayout(words, 1)
    row.addWidget(push)
    return frame
