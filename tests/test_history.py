import tempfile, unittest
from pathlib import Path
from pkgmaster.core import history
from pkgmaster.core.scanner import Package as P

class HistoryTest(unittest.TestCase):
    def test_undo_restores_everything_removed(self):
        table = "Removing:\n kpat x86_64 0:1\nRemoving dependent packages:\n kdegames noarch 0:1\nTransaction Summary:\n"
        entry = {"action": "remove", "rpms": ["kpat"], "affected": history.affected(table), "flatpaks": []}
        with tempfile.TemporaryDirectory() as d:
            history.add(entry, Path(d) / "h")
            self.assertEqual(history.inverse(history.load(Path(d) / "h")[0]), ("install", ["kdegames", "kpat"], []))

    def test_duplicates(self):
        got = history.duplicates([P("vlc", "rpm", category="app"), P("org.videolan.VLC", "flatpak", category="app")])
        self.assertEqual(len(got), 2)
