"""Settings building blocks, as in Grafit: switches, rows with help, the grouped section list."""
import html
from PyQt6.QtCore import QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import (QAbstractButton, QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QToolTip,
    QVBoxLayout, QWidget)
from . import theme
from .lineicons import icon
from ..i18n import tr

CONTROL_WIDTH = 250
LABEL_WIDTH = 220

class Switch(QCheckBox):
    """A check box drawn as an on/off switch; the text, if any, follows it."""
    W, H = 34, 18

    def sizeHint(self):
        text = self.fontMetrics().horizontalAdvance(self.text()) + 12 if self.text() else 0
        return QSize(self.W + text + 2, max(self.H + 8, self.fontMetrics().height() + 8))

    def minimumSizeHint(self):
        return self.sizeHint()

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        on, live = self.isChecked(), self.isEnabled()
        y = (self.height() - self.H) / 2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(theme.c("#6f8fb0" if on else "#3a3a3a")))
        p.setOpacity(1.0 if live else 0.45)
        p.drawRoundedRect(QRectF(0, y, self.W, self.H), self.H / 2, self.H / 2)
        p.setBrush(QColor("#f0f0f0"))
        p.drawEllipse(QRectF(self.W - self.H + 2 if on else 2, y + 2, self.H - 4, self.H - 4))
        if self.hasFocus():
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QColor(theme.c("#9db6d0")))
            p.drawRoundedRect(QRectF(0.5, y + 0.5, self.W - 1, self.H - 1), self.H / 2, self.H / 2)
        if self.text():
            p.setPen(QColor(theme.c("#e4e4e4")))
            p.drawText(self.rect().adjusted(self.W + 12, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, self.text())

class Combo(QComboBox):
    """A drop-down with a drawn chevron (the styled native arrow is a dark block)."""
    def __init__(self):
        super().__init__()
        self.setFixedWidth(CONTROL_WIDTH)

    def wheelEvent(self, event):
        event.ignore()          # scrolling the page must not change settings

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(theme.c("#8f8f8f")), 1.6))
        x, y = self.width() - 15, self.height() / 2
        p.drawPolyline(QPolygonF([QPointF(x - 4, y - 2), QPointF(x, y + 2), QPointF(x + 4, y - 2)]))

class Swatch(QAbstractButton):
    def __init__(self, color):
        super().__init__()
        self.setCheckable(True)
        self.color = color
        self.setFixedSize(24, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(color)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QColor(self.color))
        p.setPen(QPen(QColor(theme.c("#e4e4e4" if self.isChecked() else "#6b6b6b")), 2.0 if self.isChecked() else 1.0))
        p.drawEllipse(2, 2, 20, 20)

class ColorRow(QWidget):
    """A few ready colours and a field for any other one (no colour dialog window)."""
    picked = pyqtSignal(str)

    def __init__(self, colors):
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2)
        self.swatches = [Swatch(color) for color in colors]
        for swatch in self.swatches:
            swatch.clicked.connect(lambda _=False, color=swatch.color: self.pick(color))
            row.addWidget(swatch)
        self.field = QLineEdit()
        self.field.setFixedWidth(92)
        self.field.editingFinished.connect(lambda: self.pick(self.field.text()))
        row.addWidget(self.field)
        self.color = ""

    def show_value(self, color):
        self.color = color.lower()
        self.field.setText(self.color)
        for swatch in self.swatches:
            swatch.setChecked(swatch.color == self.color)

    def pick(self, text):
        color = "#" + text.strip().lstrip("#").lower()
        valid = len(color) == 7 and all(ch in "0123456789abcdef" for ch in color[1:])
        if valid and color != self.color:
            self.show_value(color)
            self.picked.emit(color)
        else:
            self.show_value(self.color)

class Info(QPushButton):
    """The (i) next to a setting: hover or click to read what it does."""
    def __init__(self, text):
        super().__init__("ⓘ", objectName="info")
        self.setToolTip("<qt>%s</qt>" % html.escape(text))
        self.setCursor(Qt.CursorShape.WhatsThisCursor)
        self.clicked.connect(lambda _=False: QToolTip.showText(
            self.mapToGlobal(self.rect().bottomLeft()), self.toolTip(), self))

class SettingRow(QWidget):
    """One setting on one line: name, (i) and restore on the left, the control on the right."""
    def __init__(self, title, control, desc=""):
        super().__init__(objectName="setrow")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)       # for the line under the row
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        self.title, self.search_text = title, (title + " " + desc).casefold()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 9, 0, 9)
        row.setSpacing(14)
        name = QWidget()
        head = QHBoxLayout(name)
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(4)
        label = QLabel(title, objectName="rowtitle", wordWrap=True)
        head.addWidget(label, 1)
        if desc:
            head.addWidget(Info(desc))
        self.reset = QPushButton("↩", objectName="info")
        self.reset.setToolTip(tr("reset"))
        self.reset.hide()
        head.addWidget(self.reset)
        name.setMinimumWidth(LABEL_WIDTH)
        row.addWidget(name, 1)
        row.addWidget(control)
        self.control = control
        if isinstance(control, Switch):         # the whole line flips the switch
            self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if (isinstance(self.control, Switch) and event.button() == Qt.MouseButton.LeftButton
                and self.rect().contains(event.position().toPoint())):
            self.control.click()        # does nothing while the switch is disabled

    def default(self, get, put, value, changed):
        """Show the restore button while get() differs from value."""
        update = lambda *_: self.reset.setVisible(get() != value)
        changed.connect(update)
        self.reset.clicked.connect(lambda _=False: (put(value), update()))
        update()

class Sections(QWidget):
    """Grouped list of sections with a search field on the left, the chosen section on the right."""
    def __init__(self):
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(18)
        side = QFrame(objectName="setnav")
        side.setFixedWidth(230)
        column = QVBoxLayout(side)
        column.setContentsMargins(10, 12, 10, 10)
        self.search = QLineEdit(placeholderText=tr("search_box"), objectName="pill", clearButtonEnabled=True)
        self.search.textChanged.connect(self._filter)
        column.addWidget(self.search)
        self.menu = QListWidget(objectName="setlist")
        self.menu.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.menu.currentRowChanged.connect(self._show)
        column.addWidget(self.menu, 1)
        row.addWidget(side)
        self.stack = QStackedWidget()
        row.addWidget(self.stack, 1)

    def add_group(self, title):
        item = QListWidgetItem(title.upper())
        item.setFlags(Qt.ItemFlag.NoItemFlags)
        self.menu.addItem(item)

    def add(self, name, picture="", subtitle=""):
        """A new section; returns the column its rows go into."""
        page, outer = QWidget(), None
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 4, 14, 14)
        outer.addWidget(QLabel(name, objectName="title"))
        if subtitle:
            outer.addWidget(QLabel(subtitle, objectName="hint", wordWrap=True))
        outer.addSpacing(8)
        panel = QFrame(objectName="panel")
        column = QVBoxLayout(panel)
        column.setContentsMargins(18, 8, 18, 12)
        column.setSpacing(0)
        outer.addWidget(panel)
        outer.addStretch(1)
        page.setMaximumWidth(820)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(page)
        item = QListWidgetItem(name)
        if picture:
            item.setIcon(icon(picture))
        item.setData(Qt.ItemDataRole.UserRole, self.stack.count())
        self.stack.addWidget(area)
        self.menu.addItem(item)
        if self.menu.currentRow() < 0:
            self.menu.setCurrentItem(item)
        return column

    def open(self, name):
        for i in range(self.menu.count()):
            if self.menu.item(i).text() == name:
                self.menu.setCurrentRow(i)

    def _show(self, row):
        item = self.menu.item(row)
        if item is not None and item.data(Qt.ItemDataRole.UserRole) is not None:
            self.stack.setCurrentIndex(item.data(Qt.ItemDataRole.UserRole))

    def _filter(self, text):
        """Keep the sections that contain the text, and in them only the matching rows."""
        needle, first = text.strip().casefold(), None
        for i in range(self.menu.count()):
            item = self.menu.item(i)
            index = item.data(Qt.ItemDataRole.UserRole)
            if index is None:
                item.setHidden(bool(needle))
                continue
            area = self.stack.widget(index)
            rows = area.findChildren(SettingRow)
            named = needle in item.text().casefold()
            hits = [r for r in rows if named or needle in r.search_text]
            for r in rows:
                r.setVisible(not needle or r in hits)
            labels = " ".join(l.text() for l in area.findChildren(QLabel)).casefold()
            match = not needle or named or bool(hits) or (not rows and needle in labels)
            item.setHidden(not match)
            if match and first is None:
                first = i
        current = self.menu.currentItem()
        if needle and first is not None and (current is None or current.isHidden()):
            self.menu.setCurrentRow(first)
