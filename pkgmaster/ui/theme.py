"""Look of the Grafit family. The style is written in the graphite theme; every other theme is derived
from it, from three colours (background, text, accent) and a contrast value (as in Grafit)."""
import re
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QApplication, QStyle, QStyledItemDelegate, QStyleOptionViewItem
from .store import settings

BASE = {"bg": "#1a1a1a", "fg": "#e4e4e4", "accent": "#6f8fb0"}
PRESETS = {
    "graphite": BASE,
    "graphite_light": {"bg": "#f7f7f5", "fg": "#1e2022", "accent": "#3f6690"},
    "christmas": {"bg": "#0c1a12", "fg": "#f5efe2", "accent": "#e0313f"},
    "forest": {"bg": "#111610", "fg": "#e2e8de", "accent": "#7fa86b"},
    "ocean": {"bg": "#0e141d", "fg": "#e1e8f0", "accent": "#4f97d8"},
    "plum": {"bg": "#18121d", "fg": "#ede7f1", "accent": "#a583c6"},
    "black": {"bg": "#000000", "fg": "#dedede", "accent": "#8f9bab"},
}
CUSTOM = "custom"
DEFAULTS = {"name": "graphite", "contrast": 50, "font": 14}
SEMANTIC = ("#8fb89a", "#e3c58a", "#d4a5a5")
TINTS = {"#2f3a46": (None, .25), "#3a4654": (None, .35), "#3d5873": (None, .55)}
ACCENT_TEXT = ("#9db6d0",)
_current = dict(BASE, **DEFAULTS)

def stored():
    """The theme saved in the settings."""
    store = settings()
    old = "graphite_light" if store.value("mode", "dark") == "light" else "graphite"     # before 0.19
    name = store.value("theme/name", old)
    name = name if name in PRESETS or name == CUSTOM else "graphite"
    result = {"name": name, "contrast": store.value("theme/contrast", 50, type=int),
              "font": store.value("theme/font", 14, type=int)}
    colors = PRESETS.get(name)
    if colors is None:
        colors = {}
        for key, default in BASE.items():
            value = str(store.value("theme/" + key, default))
            colors[key] = value if re.fullmatch(r"#[0-9a-fA-F]{6}", value) else default
    return {**result, **colors}

def save(**values):
    store = settings()
    for key, value in values.items():
        store.setValue("theme/" + key, value)

def use():
    _current.clear()
    _current.update(stored())

def apply():
    """Show the saved theme at once."""
    QApplication.instance().setStyleSheet(style())
    for widget in QApplication.instance().allWidgets():
        widget.update()

def _rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(_rgb(a), _rgb(b)))

def _lum(color):
    r, g, b = _rgb(color)
    return .299 * r + .587 * g + .114 * b

def light():
    return _lum(_current["bg"]) >= 128

def accent():
    return _current["accent"]

def c(color):
    """A colour of the graphite design as it looks in the current theme."""
    color = color.lower()
    bg, fg, accent = _current["bg"], _current["fg"], _current["accent"]
    contrast = _current["contrast"]
    if (bg, fg, accent, contrast) == (BASE["bg"], BASE["fg"], BASE["accent"], 50) or color == "#ffffff":
        return color
    dark = _lum(bg) < 128
    if color == BASE["accent"]:
        return accent
    if color == "#84a2c0":                                  # pointer over a primary button
        return mix(accent, "#ffffff", .16)
    if color == "#5a7796":                                  # the same while pressed
        return mix(accent, "#000000", .22)
    if color == "#111418":                                  # text on the accent colour
        return "#111418" if _lum(accent) > 110 else "#ffffff"
    if color in ACCENT_TEXT:
        return mix(accent, fg, .4)
    if color in SEMANTIC:
        return color if dark else mix(color, "#000000", .45)
    if color in TINTS:
        source, amount = TINTS[color]
        return mix(bg, source or accent, amount * (.5 + contrast / 100))
    r, g, b = _rgb(color)
    if max(r, g, b) - min(r, g, b) > 30:
        return color
    t = (_lum(color) - 26) / 202                            # 0 = background, 1 = text
    if t < 0:
        return mix(bg, "#000000", -t * 3) if dark else mix(bg, fg, -t * .6)
    if t < .35:                                             # surfaces and borders follow the contrast
        t *= .4 + contrast * .012
    elif t < .9:
        t += (contrast - 50) / 250
    return mix(bg, fg, t)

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
QPushButton#nav{border:0;border-radius:10px;text-align:left;padding:6px 10px;background:transparent}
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
QTableView{border:0;background:#1a1a1a;outline:0;selection-background-color:#2f3a46;selection-color:#e4e4e4}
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
QCheckBox::indicator,QTableView::indicator,QListWidget::indicator{width:18px;height:18px;border:1px solid #6b6b6b;border-radius:4px;background:transparent}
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
QFrame#ask,QFrame#ask QWidget{background:#232323}
QFrame#ask{border:1px solid #6f8fb0;border-radius:14px}
QFrame#ask QPushButton#primary{background:#6f8fb0}
QPushButton#chip{border:1px solid #2b2b2b;border-radius:13px;padding:4px 14px}
QPushButton#chip:checked{background:#2f3a46;border-color:#6f8fb0}
QLabel#stat{background:#232323;border:1px solid #2b2b2b;border-radius:12px;padding:6px 12px}
QListWidget#steps{background:transparent;border:0;outline:0}
QProgressBar#big{max-height:10px;border-radius:5px}
QProgressBar#big::chunk{border-radius:5px}
QLabel#huge{font-size:22px;font-weight:600}
QFrame#panel,QFrame#tile{background:#232323;border:1px solid #2b2b2b;border-radius:16px}
QFrame#panel QWidget,QFrame#tile QWidget{background:#232323}
QFrame#panel QComboBox,QFrame#panel QLineEdit,QFrame#panel QPushButton{background:#2f2f2f}
QFrame#panel QPushButton#primary{background:#6f8fb0}
QFrame#panel QPushButton#info{background:transparent}
QLabel#navgroup{color:#6b6b6b;font-size:11px;font-weight:600;padding:7px 10px 1px}
QLabel#number{font-size:30px;font-weight:700}
QFrame#banner{border:1px solid #e3c58a;border-radius:14px}
QFrame#setnav,QFrame#setnav QWidget{background:#212121}
QFrame#setnav{border-radius:16px}
QListWidget#setlist::item{padding:6px 8px}
QListWidget#setlist::item:selected{background:#2f3a46}
QListWidget#setlist::item:disabled{color:#8a8a8a}
QWidget#setrow{border-bottom:1px solid #2b2b2b}
QLabel#rowtitle{font-weight:600}
QPushButton#info{border:0;background:transparent;color:#8a8a8a;padding:0 4px;border-radius:9px}
QPushButton#info:hover{color:#9db6d0;background:#2d2d2d}
QSlider::groove:horizontal{height:3px;background:#333333;border-radius:1px}
QSlider::sub-page:horizontal{background:#6f8fb0;border-radius:1px}
QSlider::handle:horizontal{width:14px;height:14px;margin:-6px 0;border-radius:7px;background:#e4e4e4}
QListView#cards{border:0;background:#1a1a1a;outline:0}
QToolTip{background:#0e0e0e;color:#eeeeee;border:1px solid #454545;padding:8px 10px}
QLabel#title{font-size:16px;font-weight:600}
QLabel#heading{font-size:22px;font-weight:600}
QLabel#hint{color:#8f8f8f;font-size:13px}
QLabel#group{color:#8a8a8a;font-size:11px;padding:14px 8px 4px 8px}
QLabel#details{background:#232323;border:1px solid #2b2b2b;border-radius:16px;padding:18px}
QPushButton:hover,QFrame#panel QPushButton:hover,QFrame#card QPushButton:hover,QGroupBox QPushButton:hover,QFrame#ask QPushButton:hover{background:#383838;border-color:#6b6b6b}
QPushButton:pressed,QFrame#panel QPushButton:pressed,QFrame#card QPushButton:pressed,QGroupBox QPushButton:pressed,QFrame#ask QPushButton:pressed{background:#3a4654;border-color:#6f8fb0;padding:9px 15px 5px 17px}
QPushButton#primary:hover,QFrame#panel QPushButton#primary:hover,QFrame#card QPushButton#primary:hover,QGroupBox QPushButton#primary:hover,QFrame#ask QPushButton#primary:hover{background:#84a2c0;border-color:#84a2c0}
QPushButton#primary:pressed,QFrame#panel QPushButton#primary:pressed,QFrame#card QPushButton#primary:pressed,QGroupBox QPushButton#primary:pressed,QFrame#ask QPushButton#primary:pressed{background:#5a7796;border-color:#5a7796}
QPushButton:disabled,QFrame#panel QPushButton:disabled,QFrame#card QPushButton:disabled{background:transparent;color:#666666;border-color:#2c2c2c}
QPushButton#primary:disabled,QFrame#panel QPushButton#primary:disabled,QFrame#card QPushButton#primary:disabled,QGroupBox QPushButton#primary:disabled,QFrame#ask QPushButton#primary:disabled{background:#3a4654;border-color:#3a4654;color:#8b95a1}
QPushButton#nav:hover{background:#2d2d2d;border:0}
QPushButton#nav:pressed{background:#3a4654;border:0;padding:8px 9px 4px 11px}
QPushButton#chip:checked{background:#2f3a46;border-color:#6f8fb0}
QPushButton#info,QFrame#panel QPushButton#info{border:0;background:transparent;padding:0 4px}
QPushButton#info:hover,QFrame#panel QPushButton#info:hover{background:#2d2d2d}
QPushButton#info:pressed,QFrame#panel QPushButton#info:pressed{background:#3a4654;padding:1px 3px 0 5px}
QLabel#toast{background:#2f3a46;color:#e4e4e4;border:1px solid #6f8fb0;border-radius:14px;padding:9px 18px}
"""

def style():
    use()
    css = STYLE.replace("font-size:14px}", "font-size:%dpx}" % max(12, min(19, _current["font"])), 1)
    return re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: c(m.group(0)), css)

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
        color = QColor(c(QColor(brush).name() if brush is not None else "#b4b4b4"))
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

def setup_table(table):
    """The same look and smooth scrolling for every table."""
    table.verticalHeader().hide()
    table.verticalHeader().setDefaultSectionSize(42)
    table.setShowGrid(False)
    table.setEditTriggers(table.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(table.SelectionBehavior.SelectRows)
    table.setVerticalScrollMode(table.ScrollMode.ScrollPerPixel)
