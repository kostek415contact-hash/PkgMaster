import tempfile, unittest
from pathlib import Path
from pkgmaster.core import cache, external
from pkgmaster.core.scanner import Package

class CacheTest(unittest.TestCase):
    def test_round_trip_and_readme(self):
        with tempfile.TemporaryDirectory() as d:
            cache.save([Package("a", "rpm")], Path(d) / "s")
            self.assertEqual(cache.load(Path(d) / "s"), [Package("a", "rpm")])
            (Path(d) / "README.md").write_text("# X\nintro\n## Installation\nrun it\n## Other\nno\n")
            self.assertEqual(external.instructions(d), "## Installation\nrun it\n")
