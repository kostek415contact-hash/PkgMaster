"""Look from the mockups: Breeze-like dark theme, rating pills, detail and side panels."""
import re
from html import escape
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QListWidget, QStyle, QStyledItemDelegate,
    QStyleOptionViewItem, QWidget)
from .i18n import tr

STYLE = """
QWidget{background:#1b1e20;color:#eff0f1;font-size:14px}
QTabWidget::pane{border:0;border-top:1px solid #31363b}
QTabBar{background:#232629}
QTabBar::tab{background:transparent;color:#a1a9b1;padding:10px 16px;margin:6px 2px;border-radius:6px}
QTabBar::tab:selected{background:#31363b;color:#fff}
QLineEdit,QSpinBox,QPlainTextEdit,QListWidget{background:#232629;border:1px solid #31363b;border-radius:6px;padding:8px}
QListWidget::item{padding:9px;border-radius:6px}
QListWidget::item:selected{background:#31363b;color:#fff}
QPushButton{background:#31363b;border:1px solid #3a4046;border-radius:6px;padding:10px 18px}
QPushButton:hover{border-color:#3daee9}
QPushButton:disabled{color:#6b7279}
QPushButton#primary:enabled{background:#3daee9;border-color:#3daee9;color:#0b1a22;font-weight:600}
QTableWidget{border:0;gridline-color:transparent;selection-background-color:#1f3a4d;selection-color:#fff}
QTableWidget::item{border-bottom:1px solid #262a2d;padding:4px}
QHeaderView::section{background:#202326;border:0;padding:8px;color:#a1a9b1}
QProgressBar{background:#31363b;border:0;border-radius:6px;height:14px;text-align:center}
QProgressBar::chunk{background:#3daee9;border-radius:6px}
QCheckBox::indicator,QTableWidget::indicator,QListWidget::indicator{width:16px;height:16px;border:1px solid #a1a9b1;border-radius:4px}
QCheckBox::indicator:checked,QTableWidget::indicator:checked,QListWidget::indicator:checked{background:#3daee9;border-color:#3daee9}
QFrame#card,QGroupBox{background:#202326;border:1px solid #31363b;border-radius:12px}
QFrame#card QLabel,QGroupBox QLabel,QGroupBox QCheckBox{background:transparent}
QFrame#card{padding:8px}
QGroupBox{margin-top:30px;padding:14px 10px 10px}
QGroupBox::title{subcontrol-origin:margin;subcontrol-position:top left;left:6px;top:6px;font-weight:600}
QLabel#title{font-size:16px;font-weight:600}
QLabel#heading{font-size:20px;font-weight:600}
QLabel#hint{color:#a1a9b1;font-size:13px}
QLabel#details{background:#202326;border-left:1px solid #31363b;padding:18px}
"""

LIGHT = {"#1b1e20": "#fbfcfd", "#232629": "#eff1f3", "#31363b": "#dde2e7", "#3a4046": "#c3cad1", "#262a2d": "#e6e9ec",
         "#202326": "#f4f6f8", "#eff0f1": "#1b1e20", "#a1a9b1": "#4d565e", "#1f3a4d": "#cfe8f8", "#fff": "#111"}

def accent():
    return QSettings("pkgmaster", "pkgmaster").value("accent", "#3daee9")

def style():
    css = STYLE.replace("#3daee9", accent())
    if QSettings("pkgmaster", "pkgmaster").value("mode", "dark") == "light":
        css = re.sub("|".join(k + r"\b" for k in LIGHT), lambda m: LIGHT[m[0]], css)
    return css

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
        color = brush.color() if brush else QColor("#c4cad0")
        if opt.palette.window().color().lightness() > 128:
            color = color.darker(180)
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

def with_sidebar(tabbed, names):
    """Show a QTabWidget's pages with a side list instead of a second tab row."""
    page, side = QWidget(), QListWidget()
    side.addItems(names)
    side.setFixedWidth(230)
    side.setCurrentRow(0)
    side.currentRowChanged.connect(tabbed.setCurrentIndex)
    tabbed.tabBar().hide()
    layout = QHBoxLayout(page)
    layout.addWidget(side)
    layout.addWidget(tabbed, 1)
    return page

def decorate(window, download, operations, external):
    for button in (window.button, download.apply, operations.confirm, external.go):
        button.setObjectName("primary")
    for table in (window.table, download.table):
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(40)
        table.setShowGrid(False)
        table.setSelectionBehavior(table.SelectionBehavior.SelectRows)
    pill = Pill(window.table)
    for column in (4, 5):
        window.table.setItemDelegateForColumn(column, pill)
    details = QLabel(objectName="details", wordWrap=True)
    details.setFixedWidth(280)
    details.setAlignment(Qt.AlignmentFlag.AlignTop)
    details.setTextFormat(Qt.TextFormat.RichText)
    window.table.parentWidget()
    window.middle.addWidget(details)

    def show(row, *_):
        cell = window.table.item(row, 0)
        details.setText(describe(cell.data(Qt.ItemDataRole.UserRole)) if cell else "")

    window.table.currentCellChanged.connect(show)
