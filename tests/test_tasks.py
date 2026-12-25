import threading, time, unittest
from PyQt6.QtCore import QCoreApplication
from pkgmaster.ui import tasks

def wait(condition):
    end = time.time() + 5
    while not condition() and time.time() < end:
        QCoreApplication.processEvents()
        time.sleep(0.01)

class TaskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def test_request_during_work_runs_again(self):
        gate, runs, results = threading.Event(), [], []
        def work():
            gate.wait(5)
            runs.append(1)
            return len(runs)
        task = tasks.Task(work, results.append).start()
        task.start()
        task.start()
        gate.set()
        wait(lambda: results)
        self.assertEqual((len(runs), results), (2, [2]))    # the stale first result is dropped

    def test_failure_is_reported(self):
        errors = []
        tasks.run(lambda: 1 / 0, failed=errors.append)
        wait(lambda: errors)
        self.assertEqual(errors, ["division by zero"])
