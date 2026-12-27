"""Operations panel: preview with dnf, confirm, then run through pkexec."""
import os, shlex, shutil, time
from PyQt6.QtCore import QProcess, QTimer, pyqtSignal
from PyQt6.QtWidgets import (QCheckBox, QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QProgressBar, QPushButton,
    QVBoxLayout, QWidget)
from ...core import history, machine, net
from ...core.scanner import PROTECTED
from ...core.scanner import run
from ...core.commands import (FLATPAK_UPDATE, HELPER, blocked, commands, describe, package_done, problem, steps,
    summary, transaction)
from ...i18n import tr
from .. import root, tasks, theme
from ..banner import RebootBanner
from ..chart import Chart
from ..lineicons import pixmap
from ..steps import StepList
from ..store import jobs

class OperationsPage(QWidget):
    changed = pyqtSignal()
    updated = pyqtSignal()      # this program was updated

    def __init__(self):
        super().__init__()
        self.process, self.queue, self.action, self.output, self.entry = None, [], "", "", None
        self.mark, self.title = QLabel(), QLabel(tr("idle"), objectName="huge", wordWrap=True)
        self.info = QLabel(tr("idle_hint"), objectName="hint", wordWrap=True)
        self.percent = QLabel(objectName="huge")
        self.summary = QLabel(objectName="hint", wordWrap=True)
        self.stats = QHBoxLayout()
        self.list = StepList()
        self.banner = RebootBanner()
        self.bar = QProgressBar(objectName="big")
        self.log = QPlainTextEdit(readOnly=True, objectName="term")
        self.log.setMaximumBlockCount(1500)     # an unbounded log makes the window stutter
        self.log.hide()
        self.details = QPushButton(tr("log"), checkable=True)
        self.details.toggled.connect(self.show_log)
        self.pending, self.heard = "", 0.0
        self.meter = None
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
        box.setContentsMargins(0, 0, 0, 0)
        head = QFrame(objectName="card")
        top = QVBoxLayout(head)
        line, words = QHBoxLayout(), QVBoxLayout()
        words.addWidget(self.title)
        words.addWidget(self.info)
        line.addWidget(self.mark)
        line.addLayout(words, 1)
        line.addWidget(self.percent)
        top.addLayout(line)
        top.addWidget(self.bar)
        self.chart = Chart()
        self.chart.setMaximumHeight(90)
        self.chart.hide()
        for w in (self.banner, head):
            box.addWidget(w)
        box.addLayout(self.stats)
        for w in (self.summary, self.chart):
            box.addWidget(w)
        box.addWidget(self.list, 3)
        box.addWidget(self.log, 2)
        box.addStretch()
        foot.addWidget(self.details)
        foot.addWidget(self.dry)
        foot.addWidget(self.snapshot)
        foot.addStretch()
        foot.addWidget(self.cancel)
        foot.addWidget(self.skip)
        foot.addWidget(self.confirm)
        box.addLayout(foot)
        self.state("play")
        self.confirm.clicked.connect(self.execute)
        self.cancel.clicked.connect(self.reset)

    def busy(self):
        return self.process is not None

    def state(self, name):
        """The big mark next to the title: play, check or warn."""
        color = {"check": "#8fb89a", "warn": "#e3c58a"}.get(name, "#6f8fb0")
        self.mark.setPixmap(pixmap(name, theme.c(color), 34))
        self.bar.setVisible(self.busy() or name != "play")

    def show_log(self, on):
        self.log.setVisible(on)
        self.details.setChecked(on)

    def chips(self, texts):
        while self.stats.count():
            widget = self.stats.takeAt(0).widget()
            if widget:
                widget.hide()
                widget.deleteLater()
        for text in texts:
            self.stats.addWidget(QLabel(text, objectName="stat"))
        self.stats.addStretch()

    def add_steps(self, run_commands):
        """A row for every command that the package rows do not already describe."""
        for command in run_commands:
            key, what = describe(command)
            self.list.add(tr(key), what, command=tuple(command))

    def mark_step(self, command, state):
        for number, row in enumerate(self.list.rows()):
            if row.get("command") == tuple(command):
                self.list.change(number, state=state)

    def plan(self, action, rpms, flatpaks):
        if self.busy():
            return
        self.reset()
        self.action = action
        self.entry = {"action": "install" if action == "setup" else action, "rpms": list(rpms), "affected": [],
                      "flatpaks": [list(f) for f in flatpaks]}
        preview, self.queue = commands(action, rpms, flatpaks)
        if not preview:
            self.add_steps(self.queue)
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
        if not preview:
            self.add_steps(run)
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
        self.list.clear()
        self.chips([])
        self.percent.clear()
        self.chart.hide()
        self.show_log(False)
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.title.setText(tr("idle"))
        self.info.setText(tr("idle_hint"))
        self.state("play")
        self.confirm.setText(tr("confirm"))
        self.confirm.setEnabled(False)
        self.cancel.setEnabled(False)

    def start(self, command, then):
        self.output, self.began, self.pending = "", time.monotonic(), ""
        self.heard = self.began
        self.meter = net.Meter(net.received(), self.began)
        self.timer.start()
        self.skip.hide()
        self.confirm.setEnabled(False)
        self.cancel.setEnabled(False)
        self.bar.setRange(0, 0)
        self.bar.setVisible(True)
        self.percent.clear()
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
            self.percent.setText(f"{100 * done // total if total else 0}%")
        for number, row in enumerate(self.list.rows()):
            if "package" in row and row["state"] != "done":
                state = package_done(row["package"], self.output)
                if state and state != row["state"]:
                    self.list.change(number, state=state)
        now = time.monotonic()
        if now >= self.meter.due:
            self.meter.add(net.received(), now)
            if self.meter.rate >= net.ACTIVE or self.chart.values:
                self.chart.show()
                self.chart.add(self.meter.rate)
        self.describe_progress(counted, int(now - self.began), int(now - self.heard))

    def describe_progress(self, counted, passed, quiet):
        """The line under the title. The network counter moves even while dnf says nothing."""
        parts = [tr("elapsed", passed // 60, passed % 60)]
        rate, got, need = self.meter.rate, self.meter.got, net.to_download(self.output)
        loading = rate >= net.ACTIVE
        left = None
        if loading:
            parts.append(net.size(rate) + "/s")
            if need and got < need and "Running transaction" not in self.output:
                parts.append(tr("net_of", net.size(got), net.size(need)))
                left = int((need - got) / rate)
                self.bar.setRange(0, 1000)
                self.bar.setValue(got * 1000 // need)
                self.percent.setText(f"{got * 100 // need}%")
            else:
                parts.append(tr("net_now", net.size(got)))
        elif counted and 0 < counted[0] < counted[1]:
            left = int(passed * (counted[1] - counted[0]) / counted[0])
        if left is not None:
            parts.append(tr("left", left // 60, left % 60))
        if quiet > 30:
            parts.append(tr("net_wait") if loading else tr("quiet", quiet))
        self.info.setText(" · ".join(parts))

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
        if self.action == "rollback":       # going back must not take the desktop or the kernel away
            bad = sorted(r["name"] for r in transaction(self.output) if r["kind"] == "remove" and PROTECTED.search(r["name"]))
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
        self.info.setText("")
        if "Nothing to do" in self.output:
            self.state("check")
        elif not self.confirm.isEnabled() and not self.dry.isChecked():
            self.state("warn")
            self.show_log(True)
        else:
            self.state("play")
        self.bar.setVisible(False)
        if FLATPAK_UPDATE in self.queue:
            tasks.run(lambda: run(["flatpak", "remote-ls", "--updates", "--columns=application"]),
                      lambda names: self.log.appendPlainText("\nFlatpak: " + (", ".join(names.split()) or "-")))
        if "Nothing to do" in self.output and self.entry and (self.entry.get("flatpaks") or FLATPAK_UPDATE in self.queue):
            self.queue = [c for c in self.queue if c[0] != HELPER[0]]      # only the Flatpak part is left
            self.title.setText(tr("check"))
            self.confirm.setEnabled(bool(self.queue) and not self.dry.isChecked())

    def summarise(self):
        download, change, skipped = summary(self.output)
        rows = transaction(self.output)
        for row in rows:
            was = f"{row['old']}  →  " if row["old"] else ""
            self.list.add(row["name"], f"{tr('k_' + row['kind'])} · {was}{row['version']}", row["size"], package=row)
        self.add_steps([c for c in self.queue if c[:2] != HELPER])
        chips = [tr("sum_packages", len(rows))] if rows else []
        if download:
            chips.append(tr("sum_download", download))
        if change:
            chips.append(tr("sum_disk", change))
        chips.append(tr("sum_free", f"{machine.free_space() / 1e9:.0f} GB"))
        self.chips(chips)
        self.summary.setText(tr("sum_skipped", ", ".join(skipped)) if skipped else "")
        if any(row["kind"] == "upgrade" for row in rows):
            tasks.run(machine.security_updates, self.mark_security)

    def mark_security(self, names):
        for number, row in enumerate(self.list.rows()):
            if row.get("package", {}).get("name") in names:
                self.list.change(number, badge=tr("security"))

    def execute(self):
        if self.queue and not self.busy() and not self.dry.isChecked():
            if self.snapshot.isChecked() and self.entry:
                if self.queue[0] != [*HELPER, "snapshot"] and not self.entry.get("snap"):
                    self.queue.insert(0, [*HELPER, "snapshot"])
                    self.entry["snap"] = True
            self.title.setText(tr("running"))
            self.current = self.queue.pop(0)
            if self.current == [*HELPER, "snapshot"] and not any(r.get("command") == tuple(self.current) for r in self.list.rows()):
                self.add_steps([self.current])
            self.mark_step(self.current, "working")
            self.info.setText(tr(describe(self.current)[0]))
            self.confirm.setText(tr("confirm"))
            self.start(self.current, self.executed)

    def executed(self, code):
        self.mark_step(self.current, "failed" if code else "done")
        if code:
            self.state("warn")
            self.show_log(True)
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
            passed = int(time.monotonic() - self.began)
            self.info.setText(tr("elapsed", passed // 60, passed % 60))
            self.state("check")
            self.percent.setText("100%")
            for number, row in enumerate(self.list.rows()):
                if "package" in row:
                    self.list.change(number, state="done")
            tasks.run(machine.reboot_needed, self.banner.setVisible)
            if self.current[2:] == ["run", "nvidia-build"]:
                self.banner.show()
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
