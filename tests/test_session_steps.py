"""The window and the root helper over a real pipe, with the root part replaced."""
import os, sys, tempfile, unittest
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtCore import QEventLoop, QTimer
from PyQt6.QtWidgets import QApplication
from pkgmaster.ui.root import Session

FAKE = """
import runpy, subprocess, sys
helper = runpy.run_path("data/pkgmaster-helper", run_name="x")
def execute(argv):
    with open(sys.argv[1], "a") as log:
        log.write(argv[0] + "\\n")
    print("output of " + argv[0], flush=True)
    return 0
helper["session"](execute=execute)
"""

class SessionTest(unittest.TestCase):
    def setUp(self):
        self.app = QApplication.instance() or QApplication([])

    def test_steps_started_from_a_finished_step_run_once(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder, "log")
            session = Session([sys.executable, "-c", FAKE, str(log)])
            loop, seen = QEventLoop(), {}
            def step(names):
                job = session.submit([names[0]])
                seen[names[0]] = ""
                job.output.connect(lambda text: seen.__setitem__(names[0], seen[names[0]] + text))
                # the operations page starts its next step from here
                job.done.connect(lambda _: step(names[1:]) if names[1:] else QTimer.singleShot(300, loop.quit))
            step(["first", "second", "third"])
            QTimer.singleShot(8000, loop.quit)
            loop.exec()
            session.shutdown()
            self.assertEqual(log.read_text().split(), ["first", "second", "third"])
            self.assertEqual({k: v.strip() for k, v in seen.items()},
                             {k: "output of " + k for k in ("first", "second", "third")})

    def test_a_foreign_end_mark_does_not_hold_the_output_back(self):
        session, got = Session(["true"]), []
        session.send = lambda: None
        job = session.submit(["x"])
        job.output.connect(got.append)
        class Pipe:
            def readAllStandardOutput(self):
                return b"\n\x1ePKGM " + b"0" * 32 + b" 0\nInstalling vlc\n"
        session.process = Pipe()
        session.read()
        self.assertIn("Installing vlc", "".join(got))
