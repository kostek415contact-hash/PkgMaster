"""Graphite look of the Grafit family: dark, calm, rounded, muted blue."""
import re
from html import escape
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import (QApplication, QLabel, QStyle, QStyledItemDelegate,
    QStyleOptionViewItem)
from .i18n import tr

# Graphite colours shared with the Grafit application
STYLE = """
QWidget{background:#1a1a1a;color:#e4e4e4;font-size:14px}
QLabel,QCheckBox{background:transparent}
QFrame#side,QFrame#side QWidget{background:#212121}
QLabel#brand{font-size:20px;font-weight:600;padding:4px 8px 12px 8px}
QPushButton{background:transparent;border:1px solid #353535;border-radius:14px;padding:7px 16px}
QPushButton:hover{background:#2d2d2d}
QPushButton:disabled{color:#666666;border-color:#2c2c2c}
QPushButton#primary{background:#6f8fb0;border-color:#6f8fb0;color:#111418;font-weight:600}
QPushButton#primary:disabled{background:#3a4654;border-color:#3a4654;color:#8b95a1}
QPushButton#nav{border:0;border-radius:10px;text-align:left;padding:9px 10px;background:transparent}
QPushButton#nav:hover{background:#2d2d2d}
QPushButton#nav:checked{background:#2f3a46;font-weight:600}
QLineEdit,QSpinBox,QComboBox,QPlainTextEdit,QTextBrowser{background:#222222;border:1px solid #353535;border-radius:8px;padding:6px 8px;selection-background-color:#3d5873}
QLineEdit#pill{background:#242424;border-radius:17px;padding:8px 16px}
QPlainTextEdit#term{font-family:monospace;background:#141414}
QComboBox{padding-right:24px}
QComboBox::drop-down{border:0;width:0}
QComboBox::down-arrow{image:none;width:0}
QComboBox QAbstractItemView{background:#2a2a2a;selection-background-color:#353535}
QListWidget{background:#1a1a1a;border:0;outline:0}
QListWidget::item{padding:8px;border-radius:9px}
QListWidget::item:selected{background:#2f2f2f;color:#e4e4e4}
QFrame#side QListWidget{background:#212121}
QTableView{border:0;background:#1a1a1a;outline:0;selection-background-color:#2f3a46;selection-color:#ffffff}
QTableView::item{border-bottom:1px solid #2b2b2b;padding:4px}
QHeaderView::section{background:#1a1a1a;border:0;border-bottom:1px solid #353535;padding:8px;color:#8f8f8f}
QTabWidget::pane{border:0}
QTabBar{background:transparent}
QTabBar::tab{background:transparent;color:#8f8f8f;border:0;border-radius:14px;padding:6px 18px;margin:2px 4px 10px 0}
QTabBar::tab:hover{background:#2d2d2d}
QTabBar::tab:selected{background:#2f3a46;color:#e4e4e4;font-weight:600}
QScrollArea{border:0}
QProgressBar{background:#333333;border:0;border-radius:3px;max-height:6px;color:transparent}
QProgressBar::chunk{background:#6f8fb0;border-radius:3px}
QProgressBar#disk{background:#232323;border-radius:8px;max-height:30px;color:#e4e4e4;text-align:center}
QProgressBar#disk::chunk{background:#3d5873;border-radius:8px}
QCheckBox::indicator,QTableView::indicator,QListWidget::indicator{width:14px;height:14px;border:1px solid #6b6b6b;border-radius:4px;background:transparent}
QCheckBox::indicator:checked,QTableView::indicator:checked,QListWidget::indicator:checked{background:#6f8fb0;border-color:#6f8fb0}
QFrame#card,QGroupBox{background:#232323;border:1px solid #2b2b2b;border-radius:16px}
QFrame#card QWidget,QGroupBox QWidget{background:#232323}
QFrame#card QLabel,QGroupBox QLabel,QGroupBox QCheckBox,QFrame#card QLabel#icon{background:transparent}
QFrame#card QPushButton#primary{background:#6f8fb0}
QGroupBox QPushButton#primary{background:#6f8fb0}
QFrame#card{padding:8px}
QGroupBox{margin-top:30px;padding:14px 10px 10px}
QGroupBox::title{subcontrol-origin:margin;subcontrol-position:top left;left:6px;top:6px;font-weight:600}
QScrollBar:vertical{background:transparent;width:10px}
QScrollBar::handle:vertical{background:#3a3a3a;border-radius:5px;min-height:30px}
QScrollBar:horizontal{background:transparent;height:8px}
QScrollBar::handle:horizontal{background:#3a3a3a;border-radius:4px;min-width:30px}
QScrollBar::add-line,QScrollBar::sub-line{width:0;height:0}
QScrollBar::add-page,QScrollBar::sub-page{background:transparent}
QMenu{background:#262626;border:1px solid #353535;border-radius:10px;padding:4px}
QMenu::item{padding:6px 18px 6px 24px;border-radius:7px}
QMenu::item:selected{background:#333333}
QToolTip{background:#0e0e0e;color:#eeeeee;border:1px solid #454545;padding:8px 10px}
QLabel#title{font-size:16px;font-weight:600}
QLabel#heading{font-size:22px;font-weight:600}
QLabel#hint{color:#8f8f8f;font-size:13px}
QLabel#group{color:#8a8a8a;font-size:11px;padding:14px 8px 4px 8px}
QLabel#details{background:#232323;border:1px solid #2b2b2b;border-radius:16px;padding:18px}
"""

LIGHT = {"#1a1a1a": "#f7f7f5", "#212121": "#ededea", "#222222": "#ffffff", "#232323": "#ffffff",
         "#242424": "#ffffff", "#262626": "#ffffff", "#2a2a2a": "#ffffff", "#2b2b2b": "#e3e3df",
         "#2c2c2c": "#e3e3df", "#2d2d2d": "#e4e6e6", "#2f2f2f": "#e0e2e3", "#2f3a46": "#d3dfec",
         "#333333": "#dcdfe0", "#353535": "#d2d4d2", "#3a3a3a": "#c4c7c6", "#3a4654": "#c5d0dc",
         "#3d5873": "#b8cde4", "#141414": "#efefec", "#e4e4e4": "#1e2022", "#ffffff": "#111111",
         "#8f8f8f": "#5f6468", "#8a8a8a": "#5f6468", "#666666": "#a0a4a6", "#8b95a1": "#5b6670"}

ACCENTS = ("#6f8fb0", "#a583c6", "#7fa86b", "#d9822b")     # the first one is Grafit's blue

def setting(key, default):
    return QSettings("pkgmaster", "pkgmaster").value(key, default)

def light():
    return setting("mode", "dark") == "light"

def accent():
    value = setting("accent", ACCENTS[0])
    return value if value in ACCENTS else ACCENTS[0]

def shade(color):
    """A status colour, darkened on the light theme so it stays readable."""
    return QColor(color).darker(175).name() if light() else color

def style():
    css = STYLE
    if light():
        css = re.sub("|".join(k + r"\b" for k in LIGHT), lambda m: LIGHT[m[0]], css)
    return css.replace("#6f8fb0", accent())

class Pill(QStyledItemDelegate):
    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        text, opt.text = opt.text, ""
        style = opt.widget.style() if opt.widget else QApplication.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, opt.widget)
        if not text:
            return
        brush = index.data(Qt.ItemDataRole.ForegroundRole)
        color = QColor(brush) if brush is not None else QColor("#b4b4b4")
        if light():
            color = color.darker(175)
        back = QColor(color)
        back.setAlpha(45)
        width = min(opt.fontMetrics.horizontalAdvance(text) + 20, option.rect.width() - 6)
        box = option.rect.adjusted(4, 5, 0, -5)
        box.setWidth(width)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(back)
        painter.drawRoundedRect(box, box.height() / 2, box.height() / 2)
        painter.setPen(color)
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, text)
        painter.restore()

def describe(p):
    rows = (("source", p.source), ("version", p.version or "—"), ("size", f"{p.size / 1e6:.1f} MB" if p.size else "—"),
            ("category", tr(p.category)), ("rating", tr(p.rating)))
    return (f"<h3>{escape(p.name)}</h3><p>{escape(p.summary)}</p>"
            + "".join(f"<p><b>{escape(tr(k))}:</b> {escape(str(v))}</p>" for k, v in rows))

def decorate(window, download, operations, external):
    for button in (window.button, download.apply, operations.confirm, external.go):
        button.setObjectName("primary")
    for table in (window.table, download.table):
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(42)
        table.setShowGrid(False)
        table.setSelectionBehavior(table.SelectionBehavior.SelectRows)
        table.setVerticalScrollMode(table.ScrollMode.ScrollPerPixel)
    pill = Pill(window.table)
    for column in (4, 5):
        window.table.setItemDelegateForColumn(column, pill)
    details = QLabel(objectName="details", wordWrap=True)
    details.setFixedWidth(280)
    details.setAlignment(Qt.AlignmentFlag.AlignTop)
    details.setTextFormat(Qt.TextFormat.RichText)
    window.middle.addWidget(details)

    def clear():
        details.setText(f"<p>{escape(tr('pick_one'))}</p>")

    def show(index, *_):
        package = index.data(Qt.ItemDataRole.UserRole)
        details.setText(describe(package)) if package else clear()

    window.table.selectionModel().currentRowChanged.connect(show)
    window.model.modelReset.connect(clear)
    clear()
