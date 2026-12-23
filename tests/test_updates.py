import runpy, tempfile, unittest
from pathlib import Path
from pkgmaster import updater

class UpdateTest(unittest.TestCase):
    def release(self, tag, url):
        return {"tag_name": tag, "assets": [{"name": "a.noarch.rpm", "browser_download_url": url}]}

    def test_only_newer_from_own_repo(self):
        url = updater.PREFIX + "v9/a.noarch.rpm"
        self.assertEqual(updater.pick(self.release("v0.14.0", url), "0.13.0")[1], url)
        self.assertIsNone(updater.pick(self.release("v0.13.0", url), "0.13.0"))
        self.assertIsNone(updater.pick(self.release("v9", "https://evil/a.noarch.rpm"), "0.13.0"))

    def test_timer(self):
        write = runpy.run_path("data/pkgmaster-helper", run_name="x")["autoupdate"]
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(write("daily", d)[0], "enable")
            self.assertIn("OnCalendar=daily", (Path(d) / "pkgmaster-autoupdate.timer").read_text())
