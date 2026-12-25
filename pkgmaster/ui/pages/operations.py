"""Operations panel: preview with dnf, confirm, then run through pkexec."""
import os, shlex, shutil, time
from PyQt6.QtCore import QProcess, QTimer, pyqtSignal
from PyQt6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QPlainTextEdit, QProgressBar, QPushButton, QVBoxLayout, QWidget
from ...core import history
from ...core.scanner import run
from ...core.commands import FLATPAK_UPDATE, HELPER, blocked, commands, problem, speed, speed_bytes, steps, summary
from ...i18n import tr
from .. import root, tasks
from ..chart import Chart
from ..store import jobs

class OperationsPage(QWidget):
    changed = pyqtSignal()
    updated = pyqtSignal()      # this program was updated

    def __init__(self):
        super().__init__()
        self.process, self.queue, self.action, self.output, self.entry = None, [], "", "", None
        self.title = QLabel(tr("idle"))
        self.info = QLabel()
        self.summary = QLabel(objectName="hint", wordWrap=True)
        self.bar = QProgressBar()
        self.log = QPlainTextEdit(readOnly=True, objectName="term")
        self.log.setMaximumBlockCount(1500)     # an unbounded log makes the window stutter
        self.pending, self.heard = "", 0.0
        self.timer = QTimer(self, interval=300)
        self.timer.timeout.connect(self.tick)
        self.confirm = QPushButton(tr("confirm"), enabled=False, objectName="primary")
        self.cancel = QPushButton(tr("cancel"), enabled=False)
        self.skip = QPushButton(tr("skip_step"))
        self.skip.hide()
        self.skip.clicked.connect(self.skip_step)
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
        foot.addWidget(self.skip)
        foot.addWidget(self.confirm)
        self.chart = Chart()
        for w in (self.title, self.summary, self.bar, self.chart, self.log):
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
        self.entry = {"action": "install" if action == "setup" else action, "rpms": list(rpms), "affected": [],
                      "flatpaks": [list(f) for f in flatpaks]}
        preview, self.queue = commands(action, rpms, flatpaks)
        self.title.setText(tr("plan_" + action))
        if action != "remove":
            self.summary.setText(tr("sum_count", len(rpms) + len(flatpaks), ", ".join([*rpms, *(a for a, _ in flatpaks)])))
        self.log.setPlainText("\n".join(shlex.join(c) for c in self.queue) + "\n\n")
        self.cancel.setEnabled(True)
        if preview:
            self.start(preview, self.previewed)
        else:
            self.confirm.setEnabled(not self.dry.isChecked())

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
        self.summary.clear()
        self.skip.hide()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.title.setText(tr("idle"))
        self.confirm.setText(tr("confirm"))
        self.confirm.setEnabled(False)
        self.cancel.setEnabled(False)

    def start(self, command, then):
        self.output, self.began, self.pending = "", time.monotonic(), ""
        self.heard = self.began
        self.timer.start()
        self.skip.hide()
        self.confirm.setEnabled(False)
        self.cancel.setEnabled(False)
        self.bar.setRange(0, 0)
        if command[:2] == HELPER:
            job = self.process = root.submit([f"jobs={jobs()}", *command[2:]])
            job.output.connect(self.feed)
            job.done.connect(lambda code: self.end(then, code))
            return
        p = self.process = QProcess(self)
        p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        p.readyReadStandardOutput.connect(self.read)
        p.finished.connect(lambda code, status: self.end(then, code))
        p.errorOccurred.connect(lambda e: e == QProcess.ProcessError.FailedToStart and self.end(then, 127))
        p.start(command[0], command[1:])

    def read(self):
        if isinstance(self.process, QProcess):
            self.feed(bytes(self.process.readAllStandardOutput()).decode(errors="replace"))

    def feed(self, text):
        self.pending += text.replace("\r", "\n")
        self.heard = time.monotonic()

    def tick(self):
        """Redraw at most a few times a second, however fast dnf prints."""
        text, self.pending = self.pending, ""
        self.output = (self.output + text)[-400_000:]
        if text.strip():
            self.log.appendPlainText(text.rstrip())
        counted = steps(self.output)
        if counted:
            done, total = counted
            self.bar.setRange(0, total)
            self.bar.setValue(done)
        rate = speed(self.output)
        passed = int(time.monotonic() - self.began)
        if rate and text.strip():
            self.chart.add(speed_bytes(rate))
        quiet = int(time.monotonic() - self.heard)
        self.info.setText(tr("elapsed", passed // 60, passed % 60) + (f" · {rate}" if rate else ""))
        if counted and 0 < done < total:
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
        self.summarise()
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
        if FLATPAK_UPDATE in self.queue:
            tasks.run(lambda: run(["flatpak", "remote-ls", "--updates", "--columns=application"]),
                      lambda names: self.log.appendPlainText("\nFlatpak: " + (", ".join(names.split()) or "-")))
        if "Nothing to do" in self.output and self.entry and (self.entry.get("flatpaks") or FLATPAK_UPDATE in self.queue):
            self.queue = [c for c in self.queue if c[0] != HELPER[0]]      # only the Flatpak part is left
            self.title.setText(tr("check"))
            self.confirm.setEnabled(bool(self.queue) and not self.dry.isChecked())

    def summarise(self):
        download, change, skipped = summary(self.output)
        parts = [self.summary.text()] if self.summary.text() else []
        if download:
            parts.append(tr("sum_download", download))
        if change:
            parts.append(tr("sum_disk", change))
        parts.append(tr("sum_free", f"{shutil.disk_usage('/').free / 1e9:.0f} GB"))
        if skipped:
            parts.append(tr("sum_skipped", ", ".join(skipped)))
        self.summary.setText("\n".join(parts))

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
            self.skip.setVisible(len(self.queue) > 1)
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
        self.notify()
        self.changed.emit()
        if not code and self.action == "self":
            self.updated.emit()

    def skip_step(self):
        """Leave out the step that failed (for example one missing program) and go on."""
        if self.queue and not self.busy():
            self.queue.pop(0)
            self.skip.hide()
            self.execute()

    def notify(self):
        """A desktop notification when the user is looking elsewhere."""
        if not self.window().isActiveWindow() and shutil.which("notify-send"):
            QProcess.startDetached("notify-send", ["-a", "pkgmaster", "-i", "pkgmaster", "PkgMaster", self.title.text()])
