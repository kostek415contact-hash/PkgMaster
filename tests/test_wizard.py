import unittest
from pkgmaster import about, profiles, wizard
from pkgmaster.scanner import Package as P

class WizardTest(unittest.TestCase):
    def test_every_profile_program_is_described(self):
        for data in profiles.BUILTIN.values():
            for name in data["rpms"] + data["flatpaks"]:
                self.assertIn(name, about.PROGRAMS)

    def test_queue_skips_installed(self):
        queue = wizard.commands(False, False, ["p_cad"], [P("kicad", "rpm")])
        self.assertNotIn("kicad", queue[0])
        self.assertIn("freecad", queue[0])
