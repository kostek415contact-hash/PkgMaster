"""Installed programs: category list, search, table and details."""
from html import escape
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMenu, QMessageBox, QPushButton, QTableView, QVBoxLayout, QWidget)
from ...core import cache, scanner
from ...core.catalog import export_script
from ...core.history import duplicates
from ...i18n import tr
from .. import icons, tasks, theme
from ..model import PackageModel

GROUPS = (("sec_apps", ("app", "mine", "flatpak", "duplicates")),
          ("sec_system", ("driver", "codec", "library", "other", "all")))

def describe(p):
    rows = (("source", p.source), ("version", p.version or "—"), ("size", f"{p.size / 1e6:.1f} MB" if p.size else "—"),
            ("category", tr(p.category)), ("rating", tr(p.rating)))
    return (f"<h3>{escape(p.name)}</h3><p>{escape(p.summary)}</p>"
            + "".join(f"<p><b>{escape(tr(k))}:</b> {escape(str(v))}</p>" for k, v in rows))

def counts(packages, doubles):
    """{category key: number of packages}, in one pass."""
    result = dict.fromkeys((key for _, keys in GROUPS for key in keys), 0)
    for p in packages:
        result["all"] += 1
        result[p.category] += 1
        result["mine"] += p.mine
        result["flatpak"] += p.source != "rpm" and p.category == "app"
        result["duplicates"] += (p.source, p.name) in doubles
    return result

class InstalledPage(QWidget):
    remove = pyqtSignal(str, list, list)
    loaded = pyqtSignal()               # the list of packages really changed
    find_online = pyqtSignal(str)

    def __init__(self, autoscan=True):
        super().__init__()
        self.packages, self.doubles = [], set()
        self.search = QLineEdit(placeholderText=tr("search"), objectName="pill", clearButtonEnabled=True)
        self.side = QListWidget()               # categories, shown in the main sidebar
        self.side.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.build_table()
        self.details = QLabel(objectName="details", wordWrap=True)
        self.details.setFixedWidth(280)
        self.details.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.details.setTextFormat(Qt.TextFormat.RichText)
        self.status = QLabel(objectName="hint")
        self.button = QPushButton(tr("delete"), enabled=False, objectName="primary")
        self.export_button = QPushButton(tr("export"), enabled=False)

        middle, foot, box = QHBoxLayout(), QHBoxLayout(), QVBoxLayout(self)
        middle.addWidget(self.table, 1)
        middle.addWidget(self.details)
        foot.addWidget(self.status, 1)
        foot.addWidget(self.export_button)
        foot.addWidget(self.button)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(10)
        box.addWidget(self.search)
        box.addLayout(middle)
        box.addLayout(foot)

        self.search.textChanged.connect(self.filter)
        self.side.currentRowChanged.connect(self.filter)
        self.model.dataChanged.connect(lambda *_: self.selection())
        self.model.modelReset.connect(self.clear_details)
        self.table.selectionModel().currentRowChanged.connect(self.show_details)
        self.button.clicked.connect(self.ask_remove)
        self.export_button.clicked.connect(self.export)
        self.clear_details()

        self.scan = tasks.Task(self.read_system, self.fill)
        if autoscan:
            saved = cache.load()
            if saved:
                self.fill(saved)
            self.rescan()

    def build_table(self):
        self.model = PackageModel()
        self.table = QTableView()
        self.table.setModel(self.model)
        theme.setup_table(self.table)
        head = self.table.horizontalHeader()
        for column, width in ((1, 90), (2, 100), (3, 120), (4, 130), (5, 110)):
            self.table.setColumnWidth(column, width)
        head.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        head.setSortIndicator(0, Qt.SortOrder.AscendingOrder)
        self.table.setSortingEnabled(True)
        pill = theme.Pill(self.table)
        for column in (4, 5):
            self.table.setItemDelegateForColumn(column, pill)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.menu)

    # ---- data ----
    def rescan(self):
        if not self.scan.busy():
            self.button.setEnabled(False)
        self.scan.start()           # a request during a scan repeats it afterwards

    def read_system(self):
        """Runs in the background, including everything slow that follows a scan."""
        step = lambda source: tasks.post(lambda: self.status.setText(tr("scanning", source)))
        packages = scanner.scan_all(step)
        cache.save(packages)
        icons.index()               # reading the .desktop files here keeps the first drawing quick
        return packages

    def fill(self, packages):
        if packages == self.packages and packages:
            self.filter()
            self.button.setEnabled(bool(self.model.picked))
            return
        self.packages = packages
        self.doubles = duplicates(packages)
        self.export_button.setEnabled(bool(packages))
        self.fill_categories()
        self.model.load(packages)
        self.filter()
        self.button.setEnabled(bool(self.model.picked))
        self.loaded.emit()

    def fill_categories(self):
        previous = self.side.currentItem()
        previous = previous.data(Qt.ItemDataRole.UserRole) if previous else "app"
        number = counts(self.packages, self.doubles)
        self.side.blockSignals(True)
        self.side.clear()
        select = 1
        for head, keys in GROUPS:
            title = QListWidgetItem(tr(head).upper(), self.side)
            title.setFlags(Qt.ItemFlag.NoItemFlags)
            for key in keys:
                item = QListWidgetItem(f"{tr(key)}  ({number[key]})", self.side)
                item.setData(Qt.ItemDataRole.UserRole, key)
                if key == previous:
                    select = self.side.count() - 1
        self.side.setCurrentRow(select)
        self.side.blockSignals(False)

    def matches(self, p, key):
        if key == "flatpak":
            return p.source != "rpm" and p.category == "app"
        if key == "duplicates":
            return (p.source, p.name) in self.doubles
        return key == "all" or (p.mine if key == "mine" else p.category == key)

    def filter(self, *_):
        item, text = self.side.currentItem(), self.search.text().lower()
        key = item.data(Qt.ItemDataRole.UserRole) if item else "all"
        self.model.filter(lambda p: text in p.name.lower() and self.matches(p, key))
        self.status.setText(tr("count", self.model.rowCount(), len(self.packages)))

    # ---- view ----
    def clear_details(self):
        self.details.setText(f"<p>{escape(tr('pick_one'))}</p>")

    def show_details(self, index, *_):
        package = index.data(Qt.ItemDataRole.UserRole)
        self.details.setText(describe(package)) if package else self.clear_details()

    def menu(self, position):
        index = self.table.indexAt(position)
        if not index.isValid():
            return
        name = index.data(Qt.ItemDataRole.UserRole).name
        popup = QMenu(self)
        popup.addAction(QIcon.fromTheme("edit-copy"), tr("copy_name"), lambda: QApplication.clipboard().setText(name))
        popup.addAction(QIcon.fromTheme("search"), tr("find_online"), lambda: self.find_online.emit(name))
        popup.exec(self.table.viewport().mapToGlobal(position))

    # ---- actions ----
    def checked(self):
        return self.model.checked()

    def selection(self):
        picked = self.checked()
        self.button.setEnabled(bool(picked))
        self.status.setText(tr("selected", len(picked), sum(p.size for p in picked) / 1e6))

    def ask_remove(self):
        picked = self.checked()
        self.remove.emit("remove", [p.name for p in picked if p.source == "rpm"],
                         [(p.name, p.origin or "flathub") for p in picked if p.source == "flatpak"])

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("export"), "programs.sh", "Shell (*.sh)")
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(export_script(self.packages))
            except OSError as error:
                QMessageBox.warning(self, tr("export"), str(error))
            else:
                self.status.setText(tr("saved", path))
