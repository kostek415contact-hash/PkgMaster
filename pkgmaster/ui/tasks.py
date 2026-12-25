"""Background work. Daemon threads: quitting never waits for dnf, git or the network."""
import threading, traceback
from PyQt6.QtCore import QObject, pyqtSignal

class _Bridge(QObject):
    call = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self.call.connect(self.deliver)

    def deliver(self, function):
        try:
            function()
        except Exception:       # a closed window must not take the program down
            traceback.print_exc()

_bridge = None

def post(function):
    """Run `function` on the UI thread; safe to call from a worker."""
    try:
        _bridge.call.emit(function)
    except RuntimeError:        # the program is closing
        pass

class Task:
    """One kind of work. Asking again while it runs repeats it once, so the result is never stale."""
    def __init__(self, work, then=None, failed=None):
        global _bridge
        _bridge = _bridge or _Bridge()          # created on the UI thread
        self.work, self.then, self.failed = work, then, failed
        self.running = self.again = False

    def busy(self):
        return self.running

    def start(self):
        if self.running:
            self.again = True
            return self
        self.running = True
        threading.Thread(target=self._work, daemon=True).start()
        return self

    def _work(self):
        try:
            result, error = self.work(), None
        except Exception as problem:            # network, git or disk: show it, do not crash
            result, error = None, str(problem) or type(problem).__name__
        post(lambda: self._finish(result, error))

    def _finish(self, result, error):
        self.running = False
        if self.again:
            self.again = False
            self.start()
        elif error is not None:
            if self.failed:
                self.failed(error)
        elif self.then:
            self.then(result)

def run(work, then=None, failed=None):
    return Task(work, then, failed).start()
