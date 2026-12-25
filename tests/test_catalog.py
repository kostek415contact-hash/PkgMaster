import unittest
from pkgmaster.core import catalog
from pkgmaster.core.scanner import Package

class CatalogTest(unittest.TestCase):
    def test_search_reports_failures(self):
        rows, failed = catalog.search("vlc", lambda c: "vlc\t42\tfedora\tPlayer\n" if c[0] == "dnf" else None)
        self.assertEqual((rows[0][0], failed), ("vlc", ["flatpak"]))

    def test_short_or_option_like_query(self):
        self.assertEqual(catalog.search("-x", lambda c: self.fail("must not run")), ([], []))

    def test_export_quotes_names(self):
        script = catalog.export_script([Package("a;b", "rpm", mine=True)])
        self.assertIn("sudo dnf install 'a;b'", script)
