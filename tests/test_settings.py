import runpy, tempfile, unittest
from pathlib import Path
from pkgmaster.core import kde, maintenance as m

class SettingsTest(unittest.TestCase):
    def test_jobs(self):
        build = runpy.run_path("data/pkgmaster-helper", run_name="x")["build"]
        self.assertIn("--setopt=max_parallel_downloads=3", build(["jobs=3", "run", "install", "vlc"]))
        self.assertIsNone(build(["jobs=99", "run", "install", "vlc"]))

    def test_add_autostart(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "a.desktop"
            src.write_text("[Desktop Entry]\nName=A\n")
            m.add_autostart(src, Path(d) / "auto")
            self.assertEqual(m.autostart(Path(d) / "auto")[0][1:], ("A", True))

    def test_backup_restore(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "kwinrc").write_text("old")
            kde.backup(Path(d) / "b.tar.gz", d)
            (Path(d) / "kwinrc").write_text("new")
            self.assertEqual(kde.restore(Path(d) / "b.tar.gz", d), 1)
            self.assertEqual((Path(d) / "kwinrc").read_text(), "old")
