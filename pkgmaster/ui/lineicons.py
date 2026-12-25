"""Line icons drawn with QPainter, in the style used by Grafit (no image files needed)."""
from functools import lru_cache
from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QIcon, QIconEngine, QPainter, QPainterPath, QPen, QPixmap
from . import theme

_P = {
    "list": [[(8, 6), (20, 6)], [(8, 12), (20, 12)], [(8, 18), (20, 18)], [(4, 6), (4.2, 6)], [(4, 12), (4.2, 12)], [(4, 18), (4.2, 18)]],
    "download": [[(12, 4), (12, 15)], [(7, 10), (12, 15), (17, 10)], [(4, 17), (4, 20), (20, 20), (20, 17)]],
    "play": [[(7, 4), (19, 12), (7, 20), (7, 4)]],
    "tool": [[(14, 4), (11, 7), (11, 10), (3, 18), (6, 21), (14, 13), (17, 13), (21, 9), (20, 7), (17, 10), (14, 7), (17, 4), (14, 4)]],
    "settings": [[(4, 7), (13, 7)], [(17, 7), (20, 7)], [(15, 5), (17, 7), (15, 9), (13, 7), (15, 5)],
                 [(4, 17), (7, 17)], [(11, 17), (20, 17)], [(9, 15), (11, 17), (9, 19), (7, 17), (9, 15)]],
    "profile": [[(6, 3), (18, 3), (18, 21), (12, 16), (6, 21), (6, 3)]],
    "globe": [[(12, 3), (18, 6), (21, 12), (18, 18), (12, 21), (6, 18), (3, 12), (6, 6), (12, 3)], [(3, 12), (21, 12)],
              [(12, 3), (8, 12), (12, 21), (16, 12), (12, 3)]],
    "history": [[(12, 3), (18, 6), (21, 12), (18, 18), (12, 21), (6, 18), (3, 12), (6, 6), (12, 3)], [(12, 7), (12, 12), (16, 14)]],
    "update": [[(20, 12), (18, 7), (12, 4), (6, 7), (4, 12)], [(4, 12), (6, 17), (12, 20), (18, 17)], [(18, 3), (18, 7), (14, 7)], [(6, 21), (6, 17), (10, 17)]],
    "box": [[(12, 3), (20, 7), (20, 17), (12, 21), (4, 17), (4, 7), (12, 3)], [(4, 7), (12, 11), (20, 7)], [(12, 11), (12, 21)]],
    "trash": [[(5, 7), (19, 7)], [(9, 7), (9, 4), (15, 4), (15, 7)], [(7, 7), (8, 20), (16, 20), (17, 7)]],
    "help": [[(12, 3), (18, 6), (21, 12), (18, 18), (12, 21), (6, 18), (3, 12), (6, 6), (12, 3)], [(9, 9), (11, 7), (14, 8), (14, 10), (12, 12), (12, 14)], [(12, 17), (12.2, 17)]],
    "home": [[(3, 11), (12, 3), (21, 11)], [(5, 10), (5, 21), (19, 21), (19, 10)], [(10, 21), (10, 15), (14, 15), (14, 21)]],
    "check": [[(5, 12), (10, 17), (19, 7)]],
    "warn": [[(12, 4), (21, 20), (3, 20), (12, 4)], [(12, 10), (12, 14)], [(12, 17), (12.2, 17)]],
    "broom": [[(19, 4), (11, 12)], [(8, 10), (14, 16), (9, 21), (3, 15), (8, 10)], [(6, 18), (9, 15)]],
}

@lru_cache(maxsize=None)
def pixmap(name, color="#8f8f8f", size=18):
    result = QPixmap(size * 2, size * 2)
    result.fill(Qt.GlobalColor.transparent)
    p = QPainter(result)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(size * 2 / 24, size * 2 / 24)
    p.setPen(QPen(QColor(color), 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    for line in _P[name]:
        path = QPainterPath(QPointF(*line[0]))
        for point in line[1:]:
            path.lineTo(QPointF(*point))
        p.drawPath(path)
    p.end()
    result.setDevicePixelRatio(2)
    return result

class _Themed(QIconEngine):
    """Draws the icon when it is shown, so it follows the current theme."""
    def __init__(self, name, color):
        super().__init__()
        self.args = name, color

    def pixmap(self, wanted, mode, state):
        name, color = self.args
        return pixmap(name, theme.c(color), 32).scaled(wanted, Qt.AspectRatioMode.KeepAspectRatio,
                                                      Qt.TransformationMode.SmoothTransformation)

    def paint(self, painter, rect, mode, state):
        painter.drawPixmap(rect, self.pixmap(rect.size() * 2, mode, state))

    def clone(self):
        return _Themed(*self.args)

def icon(name, color="#8f8f8f"):
    return QIcon(_Themed(name, color))
