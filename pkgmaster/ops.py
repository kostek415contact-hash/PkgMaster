"""Operations panel: preview with dnf, confirm, then run through pkexec."""
import os, re, shlex, subprocess, time
from PyQt6.QtCore import QProcess, QTimer, pyqtSignal
from PyQt6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QPlainTextEdit, QProgressBar, QPushButton, QVBoxLayout, QWidget
from . import history
from .i18n import tr
from .settings_view import jobs
from .scanner import PROTECTED

HELPER = ["pkexec", "/usr/libexec/pkgmaster-helper"]

def problem(output, code):
    """Translation key that explains a failure, or None."""
    if code in (126, 127):
        return "err_auth"
    for key, pattern in (("err_net", r"Curl error|Failed to download|Could not resolve"),
                         ("err_space", r"No space left|more space"), ("err_lock", r"(?i)obtain.*lock")):
        if re.search(pattern, output):
            return key
    return None

def blocked(preview):
    """Protected package names listed in a removal preview."""
    words = (line.split()[0] for line in preview.splitlines() if line.startswith(" ") and line.split())
    return sorted({w for w in words if PROTECTED.search(w)})

def commands(action, rpms, flatpaks):
    """flatpaks: [(app id, remote)]. Returns (dnf preview or None, commands to run)."""
    preview, run = None, []
    if rpms:
        preview = [*HELPER, "preview", action, *rpms]
        run.append([*HELPER, "run", action, *rpms])
    for app, remote in flatpaks:
        if action == "install":
            run.append(["flatpak", "install", "-y", "--noninteractive", remote, app])
        else:
            run.append(["flatpak", "uninstall", "-y", "--noninteractive", app])
    return preview, run

class Operations(QWidget):
    changed = pyqtSignal()
    updated = pyqtSignal()      # this program was updated

    def __init__(self):
        super().__init__()
        self.process, self.queue, self.action, self.output, self.entry = None, [], "", "", None
        self.title = QLabel(tr("idle"))
        self.info = QLabel()
        self.bar = QProgressBar()
        self.log = QPlainTextEdit(readOnly=True, objectName="term")
        self.log.setMaximumBlockCount(1500)     # an unbounded log makes the window stutter
        self.pending, self.heard = "", 0.0
        self.timer = QTimer(self, interval=300)
        self.timer.timeout.connect(self.tick)
        self.confirm = QPushButton(tr("confirm"), enabled=False)
        self.cancel = QPushButton(tr("cancel"), enabled=False)
        self.dry = QCheckBox(tr("dry"))
        self.snapshot = QCheckBox(tr("snapshot"))
        can = os.path.exists("/usr/bin/snapper") and os.path.exists("/etc/snapper/configs/root")
        self.snapshot.setEnabled(can)
        self.snapshot.setToolTip("" if can else tr("nosnapper"))
        self.dry.toggled.connect(lambda on: self.confirm.setEnabled(not on and bool(self.queue) and not self.busy()))
        foot, box = QHBoxLayout(), QVBoxLayout(self)
        foot.addWidget(self.dry)
        foot.addWidget(self.snapshot)
        foot.addWidget(self.info, 1)
        foot.addWidget(self.cancel)
        foot.addWidget(self.confirm)
        from .extras_view import Chart
        self.chart = Chart()
        for w in (self.title, self.bar, self.chart, self.log):
            box.addWidget(w)
        box.addLayout(foot)
        self.confirm.clicked.connect(self.execute)
        self.cancel.clicked.connect(self.reset)

    def busy(self):
        return self.process is not None

    def plan(self, action, rpms, flatpaks):
        if self.busy():
            return
        self.reset()
        self.action = action
        if action == "remove":
            flatpaks = [(app, self.origin(app)) for app, _ in flatpaks]
        self.entry = {"action": action, "rpms": list(rpms), "affected": [], "flatpaks": [list(f) for f in flatpaks]}
        preview, self.queue = commands(action, rpms, flatpaks)
        self.title.setText(tr("plan_" + action))
        self.log.setPlainText("\n".join(shlex.join(c) for c in self.queue) + "\n\n")
        self.cancel.setEnabled(True)
        if preview:
            self.start(preview, self.previewed)
        else:
            self.confirm.setEnabled(not self.dry.isChecked())

    @staticmethod
    def origin(app):
        try:
            r = subprocess.run(["flatpak", "info", "--show-origin", app], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return "flathub"
        return r.stdout.strip() or "flathub"

    def task(self, key, preview, run):
        if self.busy():
            return
        self.reset()
        self.action = "remove" if key == "m_orphans" else key
        self.entry, self.queue = {"task": key}, run
        self.title.setText(tr(key))
        self.log.setPlainText("\n".join(shlex.join(c) for c in run) + "\n\n")
        self.cancel.setEnabled(True)
        if preview:
            self.start(preview, self.previewed)
        else:
            self.confirm.setEnabled(not self.dry.isChecked())

    def reset(self):
        if self.busy():
            return
        self.queue = []
        self.log.clear()
        self.chart.clear()
        self.info.clear()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.title.setText(tr("idle"))
        self.confirm.setText(tr("confirm"))
        self.confirm.setEnabled(False)
        self.cancel.setEnabled(False)

    def start(self, command, then):
        self.output, self.began, self.pending = "", time.monotonic(), ""
        self.heard = self.began
        if command[:2] == HELPER:
            command = [*HELPER, f"jobs={jobs()}", *command[2:]]
        self.timer.start()
        self.confirm.setEnabled(False)
        self.cancel.setEnabled(False)
        self.bar.setRange(0, 0)
        p = self.process = QProcess(self)
        p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        p.readyReadStandardOutput.connect(self.read)
        p.finished.connect(lambda code, status: self.end(then, code))
        p.errorOccurred.connect(lambda e: e == QProcess.ProcessError.FailedToStart and self.end(then, 127))
        p.start(command[0], command[1:])

    def read(self):
        text = bytes(self.process.readAllStandardOutput()).decode(errors="replace").replace("\r", "\n")
        self.pending += text
        self.heard = time.monotonic()

    def tick(self):
        """Redraw at most a few times a second, however fast dnf prints."""
        text, self.pending = self.pending, ""
        self.output = (self.output + text)[-400_000:]
        if text.strip():
            self.log.appendPlainText(text.rstrip())
        steps = re.findall(r"\[\s*(\d+)/(\d+)\]", self.output[-2000:])
        if steps:
            done, total = map(int, steps[-1])
            self.bar.setRange(0, total)
            self.bar.setValue(done)
        speed = re.findall(r"[\d.]+ [KMG]i?B/s", self.output[-2000:])
        passed = int(time.monotonic() - self.began)
        if speed and text.strip():
            from .extras_view import speed_bytes
            self.chart.add(speed_bytes(speed[-1]))
        quiet = int(time.monotonic() - self.heard)
        self.info.setText(tr("elapsed", passed // 60, passed % 60) + (f" · {speed[-1]}" if speed else ""))
        if steps and 0 < done < total:
            left = int(passed * (total - done) / done)
            self.info.setText(self.info.text() + " · " + tr("left", left // 60, left % 60))
        if quiet > 30:
            self.info.setText(self.info.text() + " · " + tr("quiet", quiet))

    def end(self, then, code):
        self.timer.stop()
        if self.process:
            self.read()
            self.tick()
        self.process = None
        self.bar.setRange(0, 100)
        then(code)

    def previewed(self, code):
        self.cancel.setEnabled(True)
        bad = blocked(self.output) if self.action == "remove" else []
        self.entry["affected"] = history.affected(self.output)
        if "Nothing to do" in self.output:
            self.title.setText(tr("nothing"))
        elif "Transaction Summary" not in self.output:
            reason = problem(self.output, code)
            self.title.setText(tr(reason or "noplan"))
        elif bad:
            self.title.setText(tr("blocked", ", ".join(bad[:6])))
        else:
            self.title.setText(tr("check"))
            self.confirm.setEnabled(not self.dry.isChecked())

    def execute(self):
        if self.queue and not self.busy() and not self.dry.isChecked():
            if self.snapshot.isChecked() and self.entry:
                if self.queue[0] != [*HELPER, "snapshot"] and not self.entry.get("snap"):
                    self.queue.insert(0, [*HELPER, "snapshot"])
                    self.entry["snap"] = True
            self.title.setText(tr("running"))
            self.current = self.queue.pop(0)
            self.confirm.setText(tr("confirm"))
            self.start(self.current, self.executed)

    def executed(self, code):
        if code:
            self.queue.insert(0, self.current)
            reason = problem(self.output, code)
            self.title.setText(tr(reason) if reason else tr("failed_op", code))
            self.confirm.setText(tr("retry"))
            self.confirm.setEnabled(True)
        elif self.queue:
            return self.execute()
        else:
            self.title.setText(tr("finished"))
            try:
                if "action" in self.entry:
                    history.add(self.entry)
            except OSError as error:
                self.log.appendPlainText(str(error))
            self.bar.setValue(100)
        self.cancel.setEnabled(True)
        self.changed.emit()
        if not code and self.action == "self":
            self.updated.emit()
