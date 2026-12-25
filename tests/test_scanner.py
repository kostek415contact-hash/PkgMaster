import unittest
from pkgmaster.core import scanner
from pkgmaster import i18n

class ScannerTest(unittest.TestCase):
    def test_rpm(self):
        out = "akmod-nvidia\t1-1\t100\tDriver\nkpat\t1-1\t200\tGame\ngpg-pubkey\t1-1\t0\tKey\n"
        got = scanner.scan_rpm(lambda cmd: out if "-qa" in cmd else "")
        self.assertEqual([(p.name, p.category, p.rating) for p in got],
                         [("akmod-nvidia", "driver", "system"), ("kpat", "other", "unneeded")])

    def test_size(self):
        self.assertEqual(scanner.parse_size("1.5\xa0GB"), 1_500_000_000)
        self.assertEqual(scanner.parse_size("12 kB"), 12_000)
        self.assertEqual(scanner.parse_size("?"), 0)

    def test_snap_header_skipped(self):
        self.assertEqual(scanner.scan_snap(lambda c: "Name Version\nspotify 1.2\n")[0].name, "spotify")

    def test_catalogs_match(self):
        self.assertEqual(set(i18n.EN), set(i18n.PL))

if __name__ == "__main__":
    unittest.main()

class HardwareTest(unittest.TestCase):
    def test_states(self):
        found = {("10de", True), ("8086", False)}
        self.assertEqual(scanner.hardware_state("akmod-nvidia", found), "used")
        self.assertEqual(scanner.hardware_state("xorg-x11-drv-intel", found), "unused")
        self.assertEqual(scanner.hardware_state("foo-firmware", found), "unknown")
        self.assertEqual(scanner.hardware_state("akmod-nvidia", set()), "unknown")
