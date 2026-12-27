"""Commands that need root. One helper process serves them all, so the password is typed once."""
import json, uuid
from PyQt6.QtCore import QCoreApplication, QObject, QProcess, pyqtSignal
from ..core.commands import HELPER
from ..i18n import tr
from . import toast
from .store import settings

MARK = "\n\x1ePKGM "

class Job(QObject):
    output = pyqtSignal(str)
    done = pyqtSignal(int)

    def __init__(self, argv):
        super().__init__()
        self.argv, self.token, self.resent = argv, uuid.uuid4().hex, False
        self.sent = False       # a request must reach the helper only once

def every_time():
    return settings().value("ask_every_time", False, type=bool)

class Session(QObject):
    def __init__(self, command=None):
        super().__init__()
        self.command = command or [*HELPER, "session"]
        self.process, self.jobs, self.buffer = None, [], ""

    def submit(self, argv):
        """argv: arguments for the helper. Jobs run one after another."""
        job = Job(list(argv))
        self.jobs.append(job)
        if len(self.jobs) == 1:
            self.send()
        else:
            toast.show(tr("queued"))
        return job

    def send(self):
        if self.process is None:
            self.open()
        if self.jobs and not self.jobs[0].sent:
            self.jobs[0].sent = True
            line = json.dumps({"token": self.jobs[0].token, "argv": self.jobs[0].argv}) + "\n"
            self.process.write(line.encode())

    def open(self):
        self.buffer = ""
        p = self.process = QProcess(self)
        p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        p.readyReadStandardOutput.connect(lambda: p is self.process and self.read())
        p.finished.connect(lambda code, _: self.ended(p, code))
        p.errorOccurred.connect(lambda e: e == QProcess.ProcessError.FailedToStart and self.ended(p, 127))
        p.start(self.command[0], self.command[1:])

    def close(self):
        """Forget the authorisation: the helper exits when its input closes."""
        if self.process is not None:
            self.process.closeWriteChannel()
            self.process = None

    def shutdown(self):
        """The program is quitting: end the helpers without leaving signals behind."""
        for p in self.findChildren(QProcess):
            p.blockSignals(True)
            p.closeWriteChannel()
            p.waitForFinished(1000)
        self.process, self.jobs = None, []

    def read(self):
        self.buffer += bytes(self.process.readAllStandardOutput()).decode(errors="replace")
        while self.jobs:
            job = self.jobs[0]
            end = f"{MARK}{job.token} "
            at = self.buffer.find(end)
            stop = self.buffer.find("\n", at + len(end)) if at >= 0 else -1
            if stop < 0:
                # pass on everything that cannot be the start of the end mark
                safe = at if at >= 0 else len(self.buffer) - next(
                    (n for n in range(len(end) - 1, 0, -1) if self.buffer.endswith(end[:n])), 0)
                if safe:
                    text, self.buffer = self.buffer[:safe], self.buffer[safe:]
                    job.output.emit(text)
                return
            text, code = self.buffer[:at], self.buffer[at + len(end):stop]
            self.buffer = self.buffer[stop + 1:]
            self.jobs.pop(0)
            if every_time():
                self.close()
            if text:
                job.output.emit(text)
            job.done.emit(int(code))
            if self.jobs:
                self.send()
            if self.process is None:
                return

    def ended(self, process, code):
        process.deleteLater()
        if process is not self.process:
            return
        self.process = None
        if not self.jobs:
            return
        job = self.jobs[0]
        if code == 0 and not job.resent:       # it had just timed out when we wrote: ask again
            job.resent, job.sent = True, False
            self.send()
            return
        failed, self.jobs = self.jobs, []      # no password given, or the helper could not start
        if self.buffer:
            job.output.emit(self.buffer)
        for job in failed:
            job.done.emit(code or 1)

_session = None

def session():
    global _session
    if _session is None:
        _session = Session()
        QCoreApplication.instance().aboutToQuit.connect(_session.shutdown)
    return _session

def submit(argv):
    return session().submit(argv)

def ask(argv, then):
    """Run one root request and call then(exit code, its output)."""
    job, text = submit(argv), []
    job.output.connect(text.append)
    job.done.connect(lambda code: then(code, "".join(text)))
    return job
