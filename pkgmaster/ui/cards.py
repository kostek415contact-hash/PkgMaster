"""A grid of program cards. Painted, not built from widgets, so thousands stay quick."""
from dataclasses import dataclass, field
from PyQt6.QtCore import QAbstractListModel, QModelIndex, QRect, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PyQt6.QtWidgets import QListView, QStyle, QStyledItemDelegate
from . import theme
from .icons import own

HEIGHT, WIDTH = 132, 300

@dataclass
class Card:
    name: str                       # package name, used for the icon
    title: str
    text: str = ""
    chips: list = field(default_factory=list)       # (text, graphite colour)
    checked: object = None          # None: no check box
    button: str = ""
    live: bool = True               # the button can be pressed
    data: object = None

class CardModel(QAbstractListModel):
    def __init__(self):
        super().__init__()
        self.cards = []

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.cards)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        card = self.cards[index.row()]
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.AccessibleTextRole):
            return card.title
        if role == Qt.ItemDataRole.ToolTipRole:
            return f"{card.name}\n{card.text}"
        if role == Qt.ItemDataRole.UserRole:
            return card
        return None

def button_box(box, metrics, text):
    width = metrics.horizontalAdvance(text) + 30
    return QRect(box.right() - width - 12, box.bottom() - 40, width, 30)

class CardDelegate(QStyledItemDelegate):
    def sizeHint(self, option, index):
        return self.parent().gridSize()

    def picture(self, p, card, place, font):
        """The program's icon; a letter when the icon theme has none (not installed yet)."""
        image = own(card.name)
        if not image.isNull():
            image.paint(p, place)
            return
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(theme.c("#2f3a46")))
        p.drawRoundedRect(place, 10, 10)
        letter = QFont(font)
        letter.setPointSizeF(font.pointSizeF() * 1.3 if font.pointSizeF() > 0 else 14)
        letter.setWeight(QFont.Weight.Bold)
        p.setFont(letter)
        p.setPen(QColor(theme.c("#e4e4e4")))
        p.drawText(place, Qt.AlignmentFlag.AlignCenter, card.title[:1].upper())

    def paint(self, p, option, index):
        card = index.data(Qt.ItemDataRole.UserRole)
        box = option.rect.adjusted(5, 5, -5, -5)
        hot = option.state & (QStyle.StateFlag.State_MouseOver | QStyle.StateFlag.State_HasFocus)
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(theme.c("#6f8fb0" if card.checked else "#4a4a4a" if hot else "#2b2b2b")), 1))
        p.setBrush(QColor(theme.c("#232323")))
        p.drawRoundedRect(box, 16, 16)
        self.picture(p, card, QRect(box.left() + 14, box.top() + 14, 36, 36), option.font)
        text_left = box.left() + 62
        right = box.right() - (40 if card.checked is not None else 12)
        bold = QFont(option.font)
        bold.setWeight(QFont.Weight.DemiBold)
        p.setFont(bold)
        p.setPen(QColor(theme.c("#e4e4e4")))
        title = QFontMetrics(bold).elidedText(card.title, Qt.TextElideMode.ElideRight, right - text_left)
        p.drawText(QRect(text_left, box.top() + 12, right - text_left, 22), Qt.AlignmentFlag.AlignVCenter, title)
        p.setFont(option.font)
        p.setPen(QColor(theme.c("#8f8f8f")))
        line = option.fontMetrics.height()
        p.setClipRect(QRect(text_left, box.top() + 36, box.right() - 12 - text_left, 2 * line))
        p.drawText(QRect(text_left, box.top() + 36, box.right() - 12 - text_left, 3 * line),
                   Qt.TextFlag.TextWordWrap, card.text)
        p.setClipping(False)
        if card.checked is not None:
            mark = QRect(box.right() - 32, box.top() + 14, 18, 18)
            p.setPen(QPen(QColor(theme.c("#6f8fb0" if card.checked else "#6b6b6b")), 1.2))
            p.setBrush(QColor(theme.c("#6f8fb0")) if card.checked else Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(mark, 5, 5)
            if card.checked:
                p.setPen(QPen(QColor(theme.c("#111418")), 2))
                p.drawLine(mark.left() + 4, mark.top() + 9, mark.left() + 8, mark.top() + 13)
                p.drawLine(mark.left() + 8, mark.top() + 13, mark.left() + 14, mark.top() + 5)
        x = box.left() + 14
        limit = button_box(box, option.fontMetrics, card.button).left() - 8 if card.button else box.right() - 12
        for text, color in card.chips:
            width = option.fontMetrics.horizontalAdvance(text) + 18
            if x + width > limit:
                text = option.fontMetrics.elidedText(text, Qt.TextElideMode.ElideRight, max(20, limit - x - 18))
                width = limit - x
            chip = QRect(x, box.bottom() - 36, width, 22)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(theme.c("#2f2f2f")))
            p.drawRoundedRect(chip, 11, 11)
            p.setPen(QColor(theme.c(color)))
            p.drawText(chip, Qt.AlignmentFlag.AlignCenter, text)
            x += width + 6
            if x >= limit:
                break
        if card.button:
            push = button_box(box, option.fontMetrics, card.button)
            p.setPen(Qt.PenStyle.NoPen)
            view = self.parent()
            over = card.live and view.pointer is not None and push.contains(view.pointer)
            down = over and view.down == index.row()
            fill = "#3a4654" if not card.live else "#5a7796" if down else "#84a2c0" if over else "#6f8fb0"
            p.setBrush(QColor(theme.c(fill)))
            if down:
                push = push.translated(0, 1)
            p.drawRoundedRect(push, 14, 14)
            p.setPen(QColor(theme.c("#111418" if card.live else "#8b95a1")))
            p.drawText(push, Qt.AlignmentFlag.AlignCenter, card.button)
        p.restore()

class CardList(QListView):
    pressed_button = pyqtSignal(object)     # Card
    ticked = pyqtSignal()
    opened = pyqtSignal(object)             # Card: a click outside the box and the button

    def __init__(self):
        super().__init__(objectName="cards")
        self.cards = CardModel()
        self.pointer, self.down = None, -1          # for drawing the button under the mouse
        self.setModel(self.cards)
        self.setViewMode(QListView.ViewMode.IconMode)
        self.setMovement(QListView.Movement.Static)
        self.setResizeMode(QListView.ResizeMode.Adjust)
        self.setUniformItemSizes(True)
        self.setMouseTracking(True)
        self.setVerticalScrollMode(QListView.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # a bar that comes and goes changes the width and leaves one column
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setGridSize(QSize(WIDTH, HEIGHT))
        self.setItemDelegate(CardDelegate(self))

    def show_cards(self, cards):
        self.cards.beginResetModel()
        self.cards.cards = list(cards)
        self.cards.endResetModel()

    def all(self):
        return self.cards.cards

    def current(self):
        index = self.currentIndex()
        return index.data(Qt.ItemDataRole.UserRole) if index.isValid() else None

    def repaint_cards(self):
        self.viewport().update()
        self.ticked.emit()

    def resizeEvent(self, event):
        width = self.viewport().width() - 2
        columns = max(1, width // WIDTH)
        self.setGridSize(QSize(max(1, width // columns), HEIGHT))
        super().resizeEvent(event)

    def toggle(self, card):
        if card.checked is not None:
            card.checked = not card.checked
            self.repaint_cards()

    def button_at(self, position):
        """The card whose button is under the position, or None."""
        index = self.indexAt(position)
        if index.isValid():
            card = index.data(Qt.ItemDataRole.UserRole)
            box = self.visualRect(index).adjusted(5, 5, -5, -5)
            if card.button and card.live and button_box(box, self.fontMetrics(), card.button).contains(position):
                return index
        return None

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        self.pointer = event.position().toPoint()
        over = self.button_at(self.pointer) is not None
        self.viewport().setCursor(Qt.CursorShape.PointingHandCursor if over else Qt.CursorShape.ArrowCursor)
        self.viewport().update()

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.pointer, self.down = None, -1
        self.viewport().update()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self.press(event)

    def mouseDoubleClickEvent(self, event):
        super().mouseDoubleClickEvent(event)
        self.press(event)

    def press(self, event):
        self.pointer = event.position().toPoint()
        index = self.button_at(self.pointer)
        self.down = index.row() if index is not None and event.button() == Qt.MouseButton.LeftButton else -1
        self.viewport().update()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        self.down = -1
        self.viewport().update()
        index = self.indexAt(event.position().toPoint())
        if not index.isValid() or event.button() != Qt.MouseButton.LeftButton:
            return
        card = index.data(Qt.ItemDataRole.UserRole)
        box = self.visualRect(index).adjusted(5, 5, -5, -5)
        if card.button and button_box(box, self.fontMetrics(), card.button).contains(event.position().toPoint()):
            if card.live:
                self.pressed_button.emit(card)
        elif card.checked is not None and QRect(box.right() - 44, box.top(), 45, 46).contains(event.position().toPoint()):
            self.toggle(card)
        elif box.contains(event.position().toPoint()):
            self.opened.emit(card)

    def keyPressEvent(self, event):
        card = self.current()
        if card and event.key() == Qt.Key.Key_Space:
            self.toggle(card)
        elif card and card.button and card.live and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.pressed_button.emit(card)
        else:
            super().keyPressEvent(event)
