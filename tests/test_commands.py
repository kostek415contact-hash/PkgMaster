import unittest
from pkgmaster.core import commands, scanner

class CommandsTest(unittest.TestCase):
    def test_output_reading(self):
        out = "[ 1/10] a 1.0 MiB/s\n[ 3/10] b 2.5 MiB/s\n"
        self.assertEqual(commands.steps(out), (3, 10))
        self.assertEqual(commands.speed_bytes(commands.speed(out)), 2.5 * 1024 ** 2)

    def test_flatpak_origin(self):
        got = scanner.scan_flatpak(lambda c: "org.x.App\t1\t1 MB\tX\tfedora\n" if "--app" in c else "")
        self.assertEqual(got[0].origin, "fedora")
