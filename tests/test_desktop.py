import tempfile, unittest
from pathlib import Path
from pkgmaster.core import desktop_settings as d
from pkgmaster.i18n import EN, PL

class DesktopSettingsTest(unittest.TestCase):
    def test_every_setting_has_texts_and_a_valid_default(self):
        for key, section, kind, *_, default, choices in d.ITEMS:
            self.assertIn(key, EN)
            self.assertIn(key, PL)
            values = choices if kind == d.SWITCH else [v for v, _ in choices]
            self.assertIn(default, values, key)

    def test_write_goes_to_the_listed_entry(self):
        written = []
        d.write("x_lamp", "true", lambda *a: written.append(a), lambda _: "")
        self.assertEqual(written, [("kwinrc", "Plugins", "magiclampEnabled", "true"),
                                   ("kwinrc", "Plugins", "squashEnabled", "false")])

    def test_default_programs_come_from_desktop_files(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "a.desktop").write_text("[Desktop Entry]\nName=Viewer\nName[pl]=Przegladarka\nMimeType=application/pdf;\n"
                                                 "[Desktop Action x]\nName=Other\n")
            Path(folder, "b.desktop").write_text("[Desktop Entry]\nName=Hidden\nNoDisplay=true\nMimeType=application/pdf;\n")
            self.assertEqual(d.handlers((folder,), "pl")["x_pdf"], [("Przegladarka", "a.desktop")])
        calls = []
        d.set_handler("x_pdf", "a.desktop", calls.append)
        self.assertEqual(calls, [["xdg-mime", "default", "a.desktop", "application/pdf"]])

    def test_power_profile_only_when_the_service_answers(self):
        answers = {"get": "balanced\n", "list": "  performance:\n* balanced:\n  power-saver:\n"}
        self.assertEqual(d.power(lambda c: answers[c[1]]), ("balanced", d.PROFILES))
        self.assertEqual(d.power(lambda c: ""), ("", ()))

    def test_themes_are_read_from_folders(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "Papirus").mkdir()
            Path(root, "Papirus", "index.theme").write_text("[Icon Theme]\nDirectories=16x16\n")
            Path(root, "Snow", "cursors").mkdir(parents=True)
            self.assertEqual(d.themes((root,)), (["Papirus"], ["Snow"]))
