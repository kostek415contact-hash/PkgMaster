import tempfile, unittest
from pathlib import Path
from pkgmaster import icons, profiles

class IconTest(unittest.TestCase):
    def test_index(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "org.kde.dolphin.desktop").write_text("[Desktop Entry]\nIcon=system-file-manager\n")
            self.assertEqual(icons.index((d,))["dolphin"], "system-file-manager")

    def test_own_profiles(self):
        with tempfile.TemporaryDirectory() as d:
            profiles.store("../x", {"rpms": ["git"]}, d)
            self.assertEqual(list(profiles.own(d).values())[0]["rpms"], ["git"])
            self.assertEqual(len(list(Path(d).iterdir())), 1)
