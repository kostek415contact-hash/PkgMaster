"""Shown when the computer has to be restarted to finish."""
from PyQt6.QtCore import QProcess
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
from ..core import machine
from ..i18n import tr
from .inline import InlineBar

class RebootBanner(QFrame):
    def __init__(self):
        super().__init__(objectName="banner")
        box, row = QVBoxLayout(self), QHBoxLayout()
        row.addWidget(QLabel(tr("reboot_needed"), wordWrap=True), 1)
        button = QPushButton(tr("reboot"), objectName="primary")
        row.addWidget(button)
        box.addLayout(row)
        self.ask = InlineBar()
        box.addWidget(self.ask)
        def restart():
            command = machine.restart_command()
            QProcess.startDetached(command[0], command[1:])
        button.clicked.connect(lambda _: self.ask.confirm(tr("reboot_confirm"), restart))
        self.hide()
