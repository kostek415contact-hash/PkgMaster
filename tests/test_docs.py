import re, unittest
from pathlib import Path
from pkgmaster import __version__
from pkgmaster.core.news import NEWS

class DocsTest(unittest.TestCase):
    def test_links_between_documents_lead_somewhere(self):
        for path in [Path("README.md"), Path("README.pl.md"), *Path("docs").rglob("*.md")]:
            for target in re.findall(r"\]\(([^)#:]+)(?:#[^)]*)?\)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / target).is_file(), f"{path} -> {target}")

    def test_version_is_the_same_everywhere(self):
        self.assertEqual(NEWS[0][0], __version__)
        self.assertIn(f"Version:        {__version__}\n", Path("pkgmaster.spec").read_text())
