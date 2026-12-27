"""Download speed over time."""
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QWidget
from . import theme
from ..i18n import tr

class Chart(QWidget):
    def __init__(self):
        super().__init__()
        self.values = []
        self.setMinimumHeight(90)

    def add(self, value):
        self.values = (self.values + [value])[-120:]
        self.update()

    def clear(self):
        self.values = []
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        top = max(self.values, default=0) or 1
        p.drawText(8, 16, f"{tr('peak')}: {top / 1048576:.2f} MiB/s" if self.values else tr("speed"))
        step = self.width() / 119
        points = [QPointF(i * step, self.height() - 4 - v / top * (self.height() - 28)) for i, v in enumerate(self.values)]
        p.setPen(QPen(QColor(theme.accent()), 2))
        p.drawPolyline(QPolygonF(points))
