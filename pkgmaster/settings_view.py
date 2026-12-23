import tarfile
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (QCheckBox, QFileDialog, QHBoxLayout, QLabel, QPushButton, QSpinBox,
    QVBoxLayout, QWidget)
from . import kde
from .i18n import tr

def jobs():
    return max(1, min(20, QSettings("pkgmaster", "pkgmaster").value("jobs", 5, type=int)))

class Settings(QWidget):
    def __init__(self):
        super().__init__()
        box = QVBoxLayout(self)
        spin = QSpinBox(minimum=1, maximum=20, value=jobs())
        spin.valueChanged.connect(lambda v: QSettings("pkgmaster", "pkgmaster").setValue("jobs", v))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("jobs")))
        row.addWidget(spin)
        row.addStretch()
        box.addLayout(row)
        tray = QCheckBox(tr("t_keep"), checked=QSettings("pkgmaster", "pkgmaster").value("tray", False, type=bool))
        tray.toggled.connect(lambda on: QSettings("pkgmaster", "pkgmaster").setValue("tray", on))
        box.addWidget(tray)
        box.addWidget(QLabel(tr("t_keys"), wordWrap=True))
        box.addWidget(QLabel(tr("kde")))
        self.status = QLabel()
        for key, file, group, entry, default, on, off in kde.SETTINGS:
            check = QCheckBox(tr(key))
            if kde.available():
                value = kde.read(file, group, entry, default)
                check.setChecked(value != off)
                check.toggled.connect(lambda state, a=(file, group, entry), v=(on, off): self.change(a, v[0] if state else v[1]))
            else:
                check.setEnabled(False)
            box.addWidget(check)
        for key, action in (("k_backup", self.save), ("k_restore", self.load)):
            button = QPushButton(tr(key))
            button.clicked.connect(action)
            box.addWidget(button)
        box.addWidget(self.status)
        from . import extras_view as e
        self.update_box = e.SelfUpdate()
        for group in (e.appearance(), e.kde_themes(), e.auto_update(), self.update_box):
            box.addWidget(group)
        box.addStretch()

    def change(self, where, value):
        kde.write(*where, value)
        self.status.setText(tr("relogin"))

    def save(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("k_backup"), "kde-backup.tar.gz", "*.tar.gz")
        if path:
            try:
                kde.backup(path)
                self.status.setText(tr("saved", path))
            except OSError as error:
                self.status.setText(str(error))

    def load(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("k_restore"), "", "*.tar.gz")
        if path:
            try:
                kde.restore(path)
                self.status.setText(tr("relogin"))
            except (OSError, tarfile.TarError) as error:
                self.status.setText(str(error))
