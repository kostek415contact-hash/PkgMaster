import tarfile
from PyQt6.QtCore import QSettings, pyqtSignal
from PyQt6.QtWidgets import (QCheckBox, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLabel,
    QPushButton, QSpinBox, QTabWidget, QVBoxLayout, QWidget)
from . import kde, maintenance
from .i18n import tr

def jobs():
    return max(1, min(20, QSettings("pkgmaster", "pkgmaster").value("jobs", 5, type=int)))

class Settings(QWidget):
    wizard = pyqtSignal()

    def __init__(self):
        super().__init__()
        from . import extras_view as e
        program, desktop = QGroupBox(tr("g_program")), QGroupBox(tr("kde"))
        form, box = QFormLayout(program), QVBoxLayout(desktop)
        spin = QSpinBox(minimum=1, maximum=20, value=jobs())
        store = QSettings("pkgmaster", "pkgmaster")
        spin.valueChanged.connect(lambda v: store.setValue("jobs", v))
        form.addRow(tr("jobs"), spin)
        tray = QCheckBox(tr("t_keep"), checked=store.value("tray", False, type=bool))
        def background(on):
            QSettings("pkgmaster", "pkgmaster").setValue("tray", on)
            maintenance.background(on)
        tray.toggled.connect(background)
        form.addRow(tray)
        form.addRow(QLabel(tr("t_keys").replace(" · ", "\n"), objectName="hint"))
        self.status = QLabel(objectName="hint", wordWrap=True)
        for key, file, group, entry, default, on, off in kde.SETTINGS:
            check = QCheckBox(tr(key))
            if kde.available():
                check.setChecked(kde.read(file, group, entry, default) != off)
                check.toggled.connect(lambda state, a=(file, group, entry), v=(on, off): self.change(a, v[0] if state else v[1]))
            else:
                check.setEnabled(False)
            box.addWidget(check)
        row = QHBoxLayout()
        for key, action in (("k_backup", self.save), ("k_restore", self.load)):
            button = QPushButton(tr(key))
            button.clicked.connect(action)
            row.addWidget(button)
        box.addLayout(row)
        box.addWidget(self.status)
        self.update_box = e.SelfUpdate()
        again = QPushButton(tr("w_again"))
        again.clicked.connect(lambda _: self.wizard.emit())
        form.addRow(again)
        pages = QTabWidget()
        for title, hint, groups in (("g_program", "h_program", (program, e.appearance(), self.update_box)),
                                    ("g_system", "h_system", (desktop, e.kde_themes(), e.auto_update()))):
            page = QWidget()
            column = QVBoxLayout(page)
            column.addWidget(QLabel(tr(hint), objectName="hint", wordWrap=True))
            for group in groups:
                group.setMaximumWidth(900)
                column.addWidget(group)
            column.addStretch()
            pages.addTab(page, tr(title))
        QVBoxLayout(self).addWidget(pages)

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
