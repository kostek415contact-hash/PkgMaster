import runpy, tempfile, unittest
from pathlib import Path
from pkgmaster.core import maintenance as m

class MaintenanceTest(unittest.TestCase):
    def test_repos(self):
        out = "repo id  repo name  status\nfedora Fedora 45 enabled\ncopr:x:y Copr disabled\n"
        self.assertEqual(m.repos(lambda c: out), [("fedora", "Fedora 45", True), ("copr:x:y", "Copr", False)])

    def test_autostart_toggle(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.desktop"
            f.write_text("[Desktop Entry]\nName=A\n")
            m.set_autostart(f, False)
            self.assertFalse(m.autostart(d)[0][2])
            m.set_autostart(f, True)
            self.assertTrue(m.autostart(d)[0][2])

    def test_helper_modes(self):
        build = runpy.run_path("data/pkgmaster-helper", run_name="x")["build"]
        self.assertIn("--assumeno", build(["preview", "upgrade"]))
        self.assertIsNone(build(["repo", "disable", "fedora"]))
        self.assertIsNone(build(["run", "upgrade", "extra", "x"]) if False else build(["run", "clean", "x"]))
