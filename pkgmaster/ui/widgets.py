from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
from . import theme
from .lineicons import pixmap

def card(picture_name, title, text, button, action):
    frame = QFrame(objectName="card")
    row = QHBoxLayout(frame)
    picture = QLabel(objectName="icon")
    picture.setPixmap(pixmap(picture_name, theme.accent(), 32))
    words = QVBoxLayout()
    words.addWidget(QLabel(title, objectName="title"))
    words.addWidget(QLabel(text, objectName="hint", wordWrap=True))
    push = QPushButton(button, objectName="primary")
    push.clicked.connect(lambda _: action())
    row.addWidget(picture)
    row.addLayout(words, 1)
    row.addWidget(push)
    return frame

class Switch(QCheckBox):
    """A check box drawn as an on/off switch, as in Grafit."""
    W, H = 34, 18

    def sizeHint(self):
        text = self.fontMetrics().horizontalAdvance(self.text()) + 12
        return QSize(self.W + text, max(self.H + 8, self.fontMetrics().height() + 8))

    def minimumSizeHint(self):
        return self.sizeHint()

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        on, live, light = self.isChecked(), self.isEnabled(), theme.light()
        y = (self.height() - self.H) / 2
        off = "#c4c7c6" if light else "#3a3a3a"
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(theme.accent() if on else off))
        p.setOpacity(1.0 if live else 0.45)
        p.drawRoundedRect(QRectF(0, y, self.W, self.H), self.H / 2, self.H / 2)
        p.setBrush(QColor("#f0f0f0"))
        p.drawEllipse(QRectF(self.W - self.H + 2 if on else 2, y + 2, self.H - 4, self.H - 4))
        if self.hasFocus():
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QColor(theme.accent()))
            p.drawRoundedRect(QRectF(0.5, y + 0.5, self.W - 1, self.H - 1), self.H / 2, self.H / 2)
        p.setPen(QColor("#1e2022" if light else "#e4e4e4"))
        p.drawText(self.rect().adjusted(self.W + 12, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, self.text())

class Combo(QComboBox):
    """A drop-down with a drawn chevron (the styled native arrow is a dark block)."""

    def __init__(self):
        super().__init__()
        self.setFixedWidth(260)

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor("#8f8f8f"), 1.6))
        x, y = self.width() - 15, self.height() / 2
        p.drawPolyline(QPolygonF([QPointF(x - 4, y - 2), QPointF(x, y + 2), QPointF(x + 4, y - 2)]))
