"""A short message at the bottom of the window: a click was taken, is waiting, or failed."""
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QLabel

def show(text, milliseconds=2600):
    app = QApplication.instance()
    window = next((w for w in app.topLevelWidgets() if w.objectName() == "main" and w.isVisible()), None)
    if window is None:
        return
    label = window.findChild(QLabel, "toast")
    if label is None:
        label = QLabel(window, objectName="toast")
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)     # never in the way of a click
        label.timer = QTimer(label, singleShot=True)
        label.timer.timeout.connect(label.hide)
    label.setText(text)
    label.adjustSize()
    label.move((window.width() - label.width()) // 2, window.height() - label.height() - 24)
    label.show()
    label.raise_()
    label.timer.start(milliseconds)
