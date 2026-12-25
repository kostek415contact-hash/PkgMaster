"""Settings that reach outside: KDE themes, automatic updates, the program's own update."""
import re
from PyQt6.QtCore import QProcess, pyqtSignal
from PyQt6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
from ... import __version__
from ...core import updater
from ...core.scanner import run
from ...i18n import tr
from .. import tasks
from ..rows import Combo, SettingRow

def kde_themes(column):
    for label, tool, pattern in (("colors", "plasma-apply-colorscheme", r"^\s*\*\s+(\S+)"),
                                 ("global_theme", "plasma-apply-lookandfeel", r"^\s*(\S+)\s*$")):
        box = Combo()
        box.addItem(tr("choose"))
        box.setEnabled(False)
        def load(t=tool, p=pattern):
            text = run([t, "-l" if "color" in t else "--list"])
            if "color" in t:
                current = re.search(r"\*\s+(\S+) \(", text)
                current = current[1] if current else ""
            else:
                current = run(["kreadconfig6", "--file", "kdeglobals", "--group", "KDE", "--key", "LookAndFeelPackage"]).strip()
            return re.findall(p, text, re.M), current
        def fill(result, b=box):
            if result[0]:
                b.addItems(result[0])
                b.setCurrentIndex(max(0, b.findText(result[1])))
                b.setEnabled(True)
        tasks.run(load, fill)
        def apply(index, b=box, t=tool):
            if index > 0:
                QProcess.startDetached(t, [b.currentText()] if "color" in t else ["-a", b.currentText()])
        box.activated.connect(apply)
        column.addWidget(SettingRow(tr(label), box))
    wall = QPushButton(tr("choose"))
    def pick():
        path, _ = QFileDialog.getOpenFileName(wall, tr("wallpaper"), "", "Images (*.png *.jpg *.jpeg *.webp)")
        if path:
            QProcess.startDetached("plasma-apply-wallpaperimage", [path])
    wall.clicked.connect(lambda _: pick())
    column.addWidget(SettingRow(tr("wallpaper"), wall))

def auto_update(column):
    box = Combo()
    for value in ("off", "daily", "weekly"):
        box.addItem(tr("weekly_up" if value == "weekly" else value), value)
    status = QLabel(objectName="hint", wordWrap=True)
    def read():
        state = run(["systemctl", "show", "-p", "Description", "--value", "pkgmaster-autoupdate.timer"])
        enabled = run(["systemctl", "is-enabled", "pkgmaster-autoupdate.timer"]).strip() == "enabled"
        return ("daily" if "daily" in state else "weekly") if enabled else "off"
    box.setEnabled(False)
    def show(value):
        box.setCurrentIndex(max(0, box.findData(value)))
        box.setEnabled(True)
    tasks.run(read, show)
    process = QProcess(box)
    def apply(_):
        status.clear()
        process.start("pkexec", ["/usr/libexec/pkgmaster-helper", "autoupdate", box.currentData()])
    box.activated.connect(apply)
    process.finished.connect(lambda code, _: code and status.setText(tr("failed_op", code)))
    column.addWidget(SettingRow(tr("auto_when"), box, tr("d_auto")))
    column.addWidget(QLabel(tr("auto_warn"), objectName="hint", wordWrap=True))
    column.addWidget(status)

class SelfUpdate(QWidget):
    found = pyqtSignal()
    install = pyqtSignal(str, object, list)

    def __init__(self):
        super().__init__()
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel(f"PkgMaster {__version__}", wordWrap=True)
        self.check = QPushButton(tr("self_check"))
        self.apply = QPushButton(tr("self_install"), enabled=False, objectName="primary")
        column.addWidget(self.label)
        row = QHBoxLayout()
        row.addWidget(self.check)
        row.addWidget(self.apply)
        row.addStretch()
        column.addLayout(row)
        self.release, self.job = None, None
        self.check.clicked.connect(self.look)
        self.apply.clicked.connect(self.fetch)
        self.look()

    def busy(self):
        return bool(self.job and self.job.busy())

    def start(self, work, then):
        if not self.busy():
            self.job = tasks.run(work, then, self.label.setText)

    def look(self):
        self.start(updater.latest, self.show_release)

    def show_release(self, release):
        self.release = release
        self.apply.setEnabled(bool(release))
        self.label.setText(tr("self_new", release[0]) if release else f"PkgMaster {__version__} · {tr('self_none')}")
        if release:
            self.found.emit()

    def fetch(self):
        _, url, digest = self.release
        self.start(lambda: updater.download(url, digest),
                   lambda path: self.install.emit("self", None, [["pkexec", "/usr/bin/dnf", "install", "-y", path]]))
