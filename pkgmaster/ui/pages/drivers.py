"""Graphics driver and media codecs for this computer, one button each."""
import os
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget
from ...core.commands import codec_queue, nvidia_queue
from ...core.scanner import run
from ...i18n import tr
from .. import tasks
from ..widgets import card

def look():
    """What the two buttons need to know."""
    cards = [l for l in run(["lspci", "-nn"]).splitlines() if "VGA" in l or "3D controller" in l or "Display controller" in l]
    installed = set(run(["rpm", "-qa", "--qf", "%{NAME}\n"]).split())
    return {"cards": [l.split(": ", 1)[-1] for l in cards],
            "nvidia": any("[10de:" in l for l in cards), "amd": any("[1002:" in l for l in cards),
            "driver": "akmod-nvidia" in installed, "ffmpeg": "ffmpeg" in installed, "free": "ffmpeg-free" in installed,
            "fusion": os.path.exists("/etc/yum.repos.d/rpmfusion-free.repo")
                      and os.path.exists("/etc/yum.repos.d/rpmfusion-nonfree.repo"),
            "key": os.path.exists("/etc/pki/akmods/certs/public_key.der"),
            "secure": "enabled" in run(["mokutil", "--sb-state"]).lower()}

class DriversPage(QWidget):
    request = pyqtSignal(str, object, list)

    def __init__(self):
        super().__init__()
        self.box = QVBoxLayout(self)
        self.found = QLabel(tr("searching"), wordWrap=True)
        self.box.addWidget(self.found)
        self.cards = []
        self.warning = QLabel(objectName="hint", wordWrap=True)
        self.box.addWidget(self.warning)
        self.box.addStretch()
        self.look = tasks.Task(look, self.show_state)

    def refresh(self):
        self.look.start()

    def add(self, picture, key, button, queue):
        widget = card(picture, tr(key), tr("d_" + key), button or tr("have"),
                      lambda: self.request.emit(key, None, list(queue)))
        if not button:
            widget.setEnabled(False)
        self.box.insertWidget(1 + len(self.cards), widget)
        self.cards.append(widget)

    def show_state(self, state):
        for widget in self.cards:
            widget.hide()
            widget.deleteLater()
        self.cards = []
        self.found.setText(tr("gpu", ", ".join(state["cards"]) or "?"))
        self.warning.clear()
        if state["nvidia"]:
            self.add("tool", "drv_nvidia", "" if state["driver"] else tr("install_one"),
                     nvidia_queue(not state["fusion"], state["key"]))
            if state["secure"]:
                self.warning.setText(tr("secure_boot"))
        done = state["ffmpeg"] and not state["free"]
        self.add("box", "drv_codecs", "" if done else tr("install_one"),
                 codec_queue(not state["fusion"], state["free"], state["amd"]))
