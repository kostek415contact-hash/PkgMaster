"""The first page: what waits, how much room is left, and what was done last."""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
from ...core import history, machine, services
from ...core.commands import UPDATE_ALL
from ...i18n import tr
from .. import tasks
from ..banner import RebootBanner
from ..widgets import card

def look():
    return (*services.waiting(), machine.reboot_needed(), machine.free_space())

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
        grid = QGridLayout()
        for number, (target, picture, title) in enumerate((("profiles", "profile", "profiles"),
                                                           ("drivers", "tool", "m_drivers"),
                                                           ("cleanup", "broom", "cleanup"))):
            grid.addWidget(card(picture, tr(title), tr("d_go_" + target), tr("open"),
                                lambda t=target: self.open.emit(t)), 0, number)
        box.addLayout(grid)
        line = QHBoxLayout()
        self.disk = QLabel(objectName="stat")
        again = QPushButton(tr("check_now"))
        again.clicked.connect(lambda _: self.refresh())
        line.addWidget(self.disk)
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
        self.disk.setText(tr("sum_free", f"{free / 1e9:.0f} GB"))
