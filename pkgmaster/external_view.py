import shlex, shutil, subprocess
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (QCheckBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget)
from . import external as x
from .i18n import tr

class Job(QThread):
    done = pyqtSignal(object, str)
    def __init__(self, work):
        super().__init__()
        self.work = work
    def run(self):
        try:
            self.done.emit(self.work(), "")
        except Exception as error:      # network, git or disk: show it, do not crash
            self.done.emit(None, str(error))

class External(QWidget):
    changed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.job, self.folder, self.script, self.blocked = None, None, None, True
        self.url = QLineEdit(placeholderText="github.com/owner/project")
        self.analyze = QPushButton(tr("x_analyze"))
        self.file = QPushButton(tr("x_file"))
        self.verdict = QLabel(tr("x_hint"), wordWrap=True)
        self.images = QListWidget()
        self.images.setMaximumHeight(110)
        self.get = QPushButton(tr("x_get"))
        self.text = QPlainTextEdit(readOnly=True)
        self.read = QCheckBox(tr("x_read"))
        self.go = QPushButton(tr("x_run"), enabled=False)
        self.args = QLineEdit(placeholderText=tr("x_args"))
        pick = QPushButton(tr("x_pick"))
        pick.clicked.connect(self.pick_files)
        box, top, foot = QVBoxLayout(self), QHBoxLayout(), QHBoxLayout()
        top.addWidget(self.url, 1)
        top.addWidget(self.analyze)
        top.addWidget(self.file)
        box.addLayout(top)
        for w in (self.verdict, self.images, self.get, self.text):
            box.addWidget(w)
        extra = QHBoxLayout()
        extra.addWidget(self.args, 1)
        extra.addWidget(pick)
        box.addLayout(extra)
        foot.addWidget(self.read, 1)
        foot.addWidget(self.go)
        box.addLayout(foot)
        self.analyze.clicked.connect(self.start_analysis)
        self.url.returnPressed.connect(self.start_analysis)
        self.url.textChanged.connect(self.clear)
        self.file.clicked.connect(self.add_file)
        self.get.clicked.connect(self.download)
        self.read.toggled.connect(lambda on: self.go.setEnabled(on and not self.blocked))
        self.go.clicked.connect(self.execute)
        self.images.hide()
        self.get.hide()

    def busy(self):
        return bool(self.job and self.job.isRunning())

    def run(self, work, then):
        if self.busy():
            return
        self.verdict.setText(tr("x_working"))
        self.job = Job(work)
        self.job.done.connect(lambda result, error: self.verdict.setText(error) if error else then(result))
        self.job.start()

    def clear(self):
        self.blocked, self.script = True, None
        self.read.setChecked(False)
        self.go.setEnabled(False)
        self.images.clear()
        self.images.hide()
        self.get.hide()
        self.args.clear()
        self.text.clear()

    def start_analysis(self):
        repo = x.parse_repo(self.url.text())
        if not repo:
            self.verdict.setText(tr("x_hint"))
            return
        self.clear()
        def work():
            images = x.releases(*repo)
            return (images, *x.clone(*repo))
        self.run(work, self.show_result)

    def show_result(self, result):
        images, self.folder, self.script = result
        for name, url in images:
            QListWidgetItem(name, self.images).setData(256, url)
        self.images.setVisible(bool(images))
        self.get.setVisible(bool(images))
        if not self.script:
            self.verdict.setText(tr("x_noscript", len(images)))
            return
        content = self.script.read_text(encoding="utf-8", errors="replace")
        self.text.setPlainText(content)
        found, self.blocked = x.analyze(content)
        lines = [tr("x_other") if self.blocked else tr("x_check")] + [tr(k) for k in found]
        self.verdict.setText("\n• ".join(lines))

    def download(self):
        item = self.images.currentItem()
        if item:
            name, url = item.text(), item.data(256)
            self.run(lambda: x.install_appimage(url, name), self.installed)

    def add_file(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("x_file"), "", "AppImage (*.AppImage *.appimage)")
        if path:
            self.run(lambda: x.install_appimage(path), self.installed)

    def installed(self, target):
        self.verdict.setText(tr("saved", str(target)))
        self.changed.emit()

    def pick_files(self):
        paths, _ = QFileDialog.getOpenFileNames(self, tr("x_pick"))
        if paths:
            self.args.setText((self.args.text() + " " + shlex.join(paths)).strip())

    def execute(self):
        """Run in a terminal, so every question and password prompt stays visible."""
        if self.blocked or not self.read.isChecked() or not self.script:
            return
        try:
            args = shlex.split(self.args.text())
        except ValueError as error:
            self.verdict.setText(str(error))
            return
        if not shutil.which("konsole"):
            self.verdict.setText(shlex.join(["bash", str(self.script), *args]))
            return
        subprocess.Popen(["konsole", "--hold", "--workdir", str(self.folder), "-e", "bash", str(self.script), *args])
        self.read.setChecked(False)
