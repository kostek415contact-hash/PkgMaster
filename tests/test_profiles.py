import runpy, unittest
from pkgmaster.core import profiles, services
from pkgmaster.core.scanner import Package as P

class ProfileTest(unittest.TestCase):
    def test_foreign_file_is_filtered(self):
        got = profiles.clean({"rpms": ["vlc", "--x", "/tmp/a", "a.rpm", 5], "settings": {"evil": 1}})
        self.assertEqual((got["rpms"], got["settings"]), (["vlc"], {}))

    def test_missing(self):
        self.assertEqual(profiles.missing(profiles.clean({"rpms": ["vlc", "git"]}), [P("git", "rpm")]), (["vlc"], []))

    def test_services_allow_list(self):
        self.assertEqual(services.services(lambda c: "cups.service enabled enabled\ndbus.service enabled x\n"),
                         [("cups.service", True)])
        build = runpy.run_path("data/pkgmaster-helper", run_name="x")["build"]
        self.assertIsNone(build(["service", "disable", "NetworkManager.service"]))
