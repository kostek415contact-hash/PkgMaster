"""Table model of installed packages: only the rows on screen are ever drawn."""
from PyQt6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PyQt6.QtGui import QColor
from . import icons, theme
from .i18n import tr

COLUMNS = ("name", "source", "size", "category", "rating", "hardware")
COLORS = {"system": "#9a9a9a", "unneeded": "#e3c58a", "optional": "#9db6d0", "mine": "#8fb89a",
          "used": "#8fb89a", "unused": "#e3c58a"}

def rating(p):
    return "mine" if p.mine and p.rating == "unrated" else p.rating

def pickable(p):
    """Only RPMs that are not protected, and Flatpak apps, can be picked for removal."""
    return p.rating != "system" and (p.source == "rpm" or (p.source == "flatpak" and p.category == "app"))

def key(p):
    return (p.source, p.name)

SORT = (lambda p: p.name.lower(), lambda p: p.source, lambda p: p.size, lambda p: tr(p.category).lower(),
        lambda p: tr(rating(p)).lower(), lambda p: tr(p.hardware).lower() if p.hardware else "")

class PackageModel(QAbstractTableModel):
    def __init__(self):
        super().__init__()
        self.all, self.rows, self.picked = [], [], set()
        self.accept = lambda p: True
        self.order = (0, Qt.SortOrder.AscendingOrder)

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(COLUMNS)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return tr(COLUMNS[section])
        return None

    def flags(self, index):
        flags = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
        if index.column() == 0 and pickable(self.rows[index.row()]):
            flags |= Qt.ItemFlag.ItemIsUserCheckable
        return flags

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        p, column = self.rows[index.row()], index.column()
        if role == Qt.ItemDataRole.DisplayRole:
            if column == 0:
                return p.name
            if column == 1:
                return p.source
            if column == 2:
                return f"{p.size / 1e6:.1f} MB" if p.size else "—"
            if column == 3:
                return tr(p.category)
            if column == 4:
                return tr(rating(p))
            return tr(p.hardware) if p.hardware else ""
        if role == Qt.ItemDataRole.UserRole:
            return p
        if role == Qt.ItemDataRole.ForegroundRole and column in (4, 5):
            color = COLORS.get(rating(p) if column == 4 else p.hardware)
            return QColor(color) if color else None
        if column == 0:
            if role == Qt.ItemDataRole.DecorationRole:
                return icons.icon(p.name, p.category)
            if role == Qt.ItemDataRole.ToolTipRole:
                return p.summary
            if role == Qt.ItemDataRole.CheckStateRole and pickable(p):
                return Qt.CheckState.Checked if key(p) in self.picked else Qt.CheckState.Unchecked
        return None

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        if role != Qt.ItemDataRole.CheckStateRole or index.column() != 0 or not pickable(self.rows[index.row()]):
            return False
        p = self.rows[index.row()]
        if Qt.CheckState(value) == Qt.CheckState.Checked:
            self.picked.add(key(p))
        else:
            self.picked.discard(key(p))
        self.dataChanged.emit(index, index, [role])
        return True

    def load(self, packages):
        self.all = list(packages)
        self.picked &= {key(p) for p in self.all if pickable(p)}
        self.refresh()

    def filter(self, accept):
        self.accept = accept
        self.refresh()

    def sort(self, column, order=Qt.SortOrder.AscendingOrder):
        self.order = (column, order)
        self.refresh()

    def refresh(self):
        column, order = self.order
        self.beginResetModel()
        self.rows = sorted(filter(self.accept, self.all), key=SORT[column],
                           reverse=order == Qt.SortOrder.DescendingOrder)
        self.endResetModel()

    def checked(self):
        return [p for p in self.all if key(p) in self.picked]
