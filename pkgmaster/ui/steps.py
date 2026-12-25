"""The rows of the operation panel: a state mark, a name, a detail line and a size."""
from PyQt6.QtCore import QRect, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QStyledItemDelegate
from . import theme

ROW = Qt.ItemDataRole.UserRole

class Delegate(QStyledItemDelegate):
    def sizeHint(self, option, index):
        return QSize(100, 56)

    def paint(self, p, option, index):
        row = index.data(ROW)
        box = option.rect.adjusted(0, 3, -6, -3)
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(theme.c("#232323")))
        p.drawRoundedRect(box, 12, 12)
        state = row["state"]
        mark = QRectF(box.left() + 14, box.center().y() - 9, 18, 18)
        color = QColor(theme.c({"done": "#8fb89a", "failed": "#d99090", "working": "#6f8fb0",
                                "fetched": "#6f8fb0"}.get(state, "#6b6b6b")))
        p.setPen(QPen(color, 2))
        p.setBrush(color if state == "done" else Qt.BrushStyle.NoBrush)
        p.drawEllipse(mark)
        if state == "done":
            p.setPen(QPen(QColor(theme.c("#111418")), 2))
            x, y = int(mark.left()), int(mark.top())
            p.drawLine(x + 4, y + 9, x + 8, y + 13)
            p.drawLine(x + 8, y + 13, x + 14, y + 5)
        elif state in ("working", "fetched"):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawEllipse(mark.adjusted(5, 5, -5, -5))
        elif state == "failed":
            x, y = int(mark.left()), int(mark.top())
            p.drawLine(x + 5, y + 5, x + 13, y + 13)
            p.drawLine(x + 13, y + 5, x + 5, y + 13)
        right = box.right() - 14
        metrics = option.fontMetrics
        for text, tint in ((row["size"], "#8f8f8f"), (row["badge"], "#e3c58a")):
            if text:
                width = metrics.horizontalAdvance(text)
                p.setPen(QColor(theme.c(tint)))
                p.drawText(QRect(right - width, box.top(), width, box.height()), Qt.AlignmentFlag.AlignVCenter, text)
                right -= width + 16
        left = box.left() + 46
        bold = QFont(option.font)
        bold.setWeight(QFont.Weight.DemiBold)
        p.setFont(bold)
        p.setPen(QColor(theme.c("#e4e4e4")))
        top = box.top() + (5 if row["detail"] else 14)
        p.drawText(QRect(left, top, right - left, 22), Qt.AlignmentFlag.AlignVCenter,
                   p.fontMetrics().elidedText(row["title"], Qt.TextElideMode.ElideRight, right - left))
        if row["detail"]:
            p.setFont(option.font)
            p.setPen(QColor(theme.c("#8f8f8f")))
            p.drawText(QRect(left, box.top() + 26, right - left, 20), Qt.AlignmentFlag.AlignVCenter,
                       metrics.elidedText(row["detail"], Qt.TextElideMode.ElideRight, right - left))
        p.restore()

class StepList(QListWidget):
    def __init__(self):
        super().__init__(objectName="steps")
        self.setItemDelegate(Delegate(self))
        self.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        self.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        self.setUniformItemSizes(True)

    def add(self, title, detail="", size="", badge="", **extra):
        item = QListWidgetItem(self)
        item.setData(ROW, {"title": title, "detail": detail, "size": size, "badge": badge, "state": "", **extra})
        item.setData(Qt.ItemDataRole.AccessibleTextRole, f"{title} {detail}")

    def rows(self):
        return [self.item(i).data(ROW) for i in range(self.count())]

    def change(self, number, **values):
        item = self.item(number)
        item.setData(ROW, {**item.data(ROW), **values})
