"""A hand cursor over everything that can be clicked."""
from PyQt6.QtCore import QEvent, QObject, Qt
from PyQt6.QtWidgets import QAbstractButton, QComboBox, QTabBar

class Pointer(QObject):
    def eventFilter(self, widget, event):
        if (event.type() == QEvent.Type.Polish and isinstance(widget, (QAbstractButton, QComboBox, QTabBar))
                and not widget.testAttribute(Qt.WidgetAttribute.WA_SetCursor)):
            widget.setCursor(Qt.CursorShape.PointingHandCursor)
        return False
