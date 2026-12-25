"""The first page: what waits, how much room is left, and what was done last."""
import os, shutil
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout, QWidget
from ...core import history, machine, services
from ...core.commands import UPDATE_ALL
from ...i18n import tr
from .. import tasks, toast
from ..banner import RebootBanner
from ..widgets import card

def look():
    return (*services.waiting(), machine.reboot_needed(), machine.free_space())

def tile(caption):
    """(frame, big number, line under it, its layout)."""
    frame = QFrame(objectName="tile")
    box = QVBoxLayout(frame)
    box.setContentsMargins(18, 14, 18, 14)
    number, note = QLabel("…", objectName="number"), QLabel(objectName="hint", wordWrap=True)
    box.addWidget(QLabel(caption, objectName="hint"))
    box.addWidget(number)
    box.addWidget(note)
    return frame, number, note, box

class HomePage(QWidget):
    request = pyqtSignal(str, object, list)
    open = pyqtSignal(str)          # "drivers", "profiles" or "cleanup"

    def __init__(self):
        super().__init__()
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        self.banner = RebootBanner()
        box.addWidget(self.banner)
        key, preview, run = UPDATE_ALL
        self.updates = card("update", tr("searching"), tr("d_updates"), tr("m_all"),
                            lambda: self.request.emit(key, preview, list(run)))
        self.headline = self.updates.findChild(QLabel, "title")
        box.addWidget(self.updates)
        tiles = QHBoxLayout()
        frame, self.count, self.split, _ = tile(tr("tile_updates"))
        tiles.addWidget(frame, 1)
        frame, self.free, self.of, column = tile(tr("tile_free"))
        self.used = QProgressBar(maximum=1000, textVisible=False)
        column.addWidget(self.used)
        tiles.addWidget(frame, 1)
        frame, kernel, note, _ = tile(tr("i_kernel"))
        kernel.setText(os.uname().release.split("-")[0])
        note.setText(os.uname().release)
        tiles.addWidget(frame, 1)
        box.addLayout(tiles)
        grid = QGridLayout()
        for number, (target, picture, title) in enumerate((("profiles", "profile", "profiles"),
                                                           ("drivers", "tool", "m_drivers"),
                                                           ("cleanup", "broom", "cleanup"))):
            grid.addWidget(card(picture, tr(title), tr("d_go_" + target), tr("open"),
                                lambda t=target: self.open.emit(t)), 0, number)
        box.addLayout(grid)
        line = QHBoxLayout()
        again = QPushButton(tr("check_now"))
        again.clicked.connect(lambda _: (self.refresh(), toast.show(tr("refreshed"))))
        line.addStretch()
        line.addWidget(again)
        box.addLayout(line)
        box.addWidget(QLabel(tr("recent"), objectName="title"))
        self.recent = QLabel(objectName="hint", wordWrap=True)
        box.addWidget(self.recent)
        box.addStretch()
        self.look = tasks.Task(look, self.show_state, lambda error: self.headline.setText(error))
        self.refresh()

    def refresh(self):
        lines = []
        for entry in history.load()[:5]:
            names = entry["rpms"] + [f[0] for f in entry["flatpaks"]]
            lines.append(f"{entry['time']}  ·  {tr('did_' + entry['action'])}: {', '.join(names)[:90]}")
        self.recent.setText("\n".join(lines) or tr("nothing_yet"))
        self.headline.setText(tr("searching"))
        self.look.start()

    def show_state(self, state):
        packages, flatpaks, reboot, free = state
        total = packages + flatpaks
        self.headline.setText(tr("waiting", total, packages, flatpaks) if total else tr("up_to_date"))
        self.updates.findChild(QPushButton).setEnabled(bool(total))
        self.banner.setVisible(reboot)
        self.count.setText(str(total))
        self.split.setText(tr("tile_split", packages, flatpaks))
        size = shutil.disk_usage("/").total
        self.free.setText(f"{free / 1e9:.0f} GB")
        self.of.setText(tr("tile_of", f"{size / 1e9:.0f} GB"))
        self.used.setValue(int(1000 * (1 - free / size)) if size else 0)
