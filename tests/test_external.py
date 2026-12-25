import os, tempfile, unittest
from pathlib import Path
from pkgmaster.core import external as x

class ExternalTest(unittest.TestCase):
    def test_url(self):
        self.assertEqual(x.parse_repo("https://github.com/Harvi654/Autodesk-Inventor-for-Linux#installation"),
                         ("Harvi654", "Autodesk-Inventor-for-Linux"))
        for bad in ("https://evil.com/a/b", "github.com/../b", "github.com/a"):
            self.assertIsNone(x.parse_repo(bad), bad)

    def test_other_distribution_is_blocked(self):
        self.assertTrue(x.analyze("sudo pacman -Syu")[1])
        self.assertFalse(x.analyze("sudo dnf install a || sudo apt-get install a")[1])

    def test_appimage(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "A.AppImage"
            src.write_bytes(b"x")
            target = x.install_appimage(src, home=Path(d) / "home")
            self.assertTrue(os.access(target, os.X_OK))
            self.assertTrue((Path(d) / "home/.local/share/applications/appimage-A.desktop").is_file())
