import unittest
from pkgmaster.core import about, profiles
from pkgmaster.core import commands
from pkgmaster.core.scanner import Package as P

class WizardTest(unittest.TestCase):
    def test_every_profile_program_is_described(self):
        for data in profiles.BUILTIN.values():
            for name in sum((data[k] for k in ("rpms", "flatpaks", "extra_rpms", "extra_flatpaks")), []):
                self.assertIn(name, about.PROGRAMS)

    def test_queue_skips_installed(self):
        queue = commands.wizard_queue(False, False, ["p_cad"], [P("kicad", "rpm")])
        self.assertNotIn("kicad", queue[0])
        self.assertTrue(any("org.freecad.FreeCAD" in command for command in queue))
