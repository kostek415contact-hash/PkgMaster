import runpy, unittest
from pkgmaster.core import commands as ops

class OpsTest(unittest.TestCase):
    def test_helper_refuses_unsafe_requests(self):
        build = runpy.run_path("data/pkgmaster-helper", run_name="x")["build"]
        self.assertIn("--assumeno", build(["preview", "remove", "kpat"]))
        for bad in (["run", "upgrade", "x"], ["run", "install", "--nogpgcheck"],
                    ["run", "install", "/tmp/a"], ["run", "install", "a.rpm"]):
            self.assertIsNone(build(bad), bad)

    def test_problem(self):
        self.assertEqual(ops.problem("Curl error (6)", 1), "err_net")

    def test_blocks_system_packages(self):
        out = "Removing:\n kpat x86_64 1\nRemoving dependent packages:\n plasma-desktop x86_64 6\nTransaction Summary:\n"
        self.assertEqual(ops.blocked(out), ["plasma-desktop"])

    def test_preview_never_confirms(self):
        preview, run = ops.commands("remove", ["kpat"], [("org.x.App", "")])
        self.assertIn("preview", preview)
        self.assertNotIn("run", preview)
        self.assertEqual(run[1][:2], ["flatpak", "uninstall"])
