import runpy, tempfile, unittest
from pathlib import Path
from pkgmaster.core import devices, tools
from pkgmaster.core.commands import HELPER, describe
from pkgmaster.i18n import EN
from pkgmaster.ui.icons import catalogue

HELP = runpy.run_path("data/pkgmaster-helper", run_name="x")
build = HELP["build"]

class HelperSafetyTest(unittest.TestCase):
    def test_new_requests_accept_only_plain_values(self):
        self.assertIsNotNone(build(["hostname", "my-pc"]))
        for bad in (["hostname", "My PC"], ["hostname", "-x"], ["hostname", "a;b"], ["timezone", "../../etc/passwd"],
                    ["timezone", "--help"], ["snap-delete", "0"], ["snap-delete", "1-9"], ["run", "rollback", "last"],
                    ["smart", "/etc/shadow"], ["smart", "/dev/sda1"], ["firewall", "stop"]):
            self.assertIsNone(build(bad), bad)

    def test_running_and_newest_kernel_always_stay(self):
        old = HELP["old_kernels"]
        self.assertEqual(old(["3", "2", "1"], "3"), ["2", "1"])
        self.assertEqual(old(["3", "2", "1"], "2"), ["1"])
        self.assertEqual(old(["3"], "3"), [])

    def test_boot_menu_time_replaces_one_line(self):
        self.assertEqual(HELP["grub_text"]('A=1\nGRUB_TIMEOUT=5\nB=2\n', "3"), 'A=1\nGRUB_TIMEOUT=3\nB=2\n')
        self.assertEqual(HELP["grub_text"]('A=1\n', "3"), 'A=1\nGRUB_TIMEOUT=3\n')

    def test_operations_have_names(self):
        for command in ([*HELPER, "run", "kernels"], [*HELPER, "run", "rollback", "4"], [*HELPER, "run", "snap-install"],
                        [*HELPER, "run", "snap-setup"], *tools.FIRMWARE_UPDATE):
            self.assertIn(describe(command)[0], EN, command)

class ReadingTest(unittest.TestCase):
    def test_monitors_and_sound(self):
        screen = ('{"outputs":[{"name":"DP-1","enabled":true,"connected":true,"currentModeId":"2","modes":'
                  '[{"id":"2","size":{"width":1920,"height":1080},"refreshRate":143.98}]}]}')
        self.assertEqual(devices.monitors(lambda _: screen)[0]["modes"], [("2", "1920×1080  144 Hz")])
        self.assertEqual(devices.monitors(lambda _: ""), [])
        sinks = '[{"name":"a","description":"Speakers"},{"name":"a.monitor","description":"x"}]'
        self.assertEqual(devices.sound("sinks", lambda c: sinks if "-f" in c else "a\n"), ("a", [("a", "Speakers")]))

    def test_dns(self):
        self.assertEqual(devices.valid_dns("1.1.1.1, 9.9.9.9"), "1.1.1.1 9.9.9.9")
        self.assertEqual(devices.valid_dns("1.1.1.999"), "")
        self.assertIn("no", devices.dns_commands("x", "")[0])

    def test_shortcuts_skip_unassigned(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "s")
            path.write_text("[kwin]\n_k_friendly_name=KWin\nClose=Alt+F4,Alt+F4,Close Window\nNone=none,none,Nothing\n")
            self.assertEqual(devices.shortcuts(path), [("KWin", "Close Window", "Alt+F4")])

    def test_report_hides_names(self):
        text = tools.report([("System", "Fedora")], [], [("cannot open /home/janek/x on mypc for janek", 2)],
                            home="/home/janek", host="mypc")
        self.assertNotIn("janek", text)
        self.assertNotIn("mypc", text)
        self.assertIn("~/x", text)

    def test_snapshots_history_and_permissions(self):
        self.assertEqual(tools.parse_snapshots('number,date,description\n0,,current\n1,2026-12-25,"first"\n'),
                         [("1", "2026-12-25", "first")])
        listing = "ID Command line   Date\n 2 install vlc  2026\n 1 upgrade  2026\n"
        self.assertEqual([n for n, _ in tools.transactions(lambda _: listing)], ["2", "1"])
        allowed = tools.permissions("a.b.C", lambda _: "[Context]\nshared=network;ipc;\nfilesystems=home:ro;\n")
        self.assertEqual(allowed, {"fp_files": True, "fp_network": True, "fp_devices": False, "fp_sound": False})

    def test_icons_come_from_the_catalogues(self):
        with tempfile.TemporaryDirectory() as root:
            for folder, name in (("flatpak", "org.a.B.png"), ("swcatalog", "gimp_org.gimp.png")):
                Path(root, folder).mkdir()
                Path(root, folder, name).write_bytes(b"")
            found = catalogue((f"{root}/flatpak", f"{root}/swcatalog"))
            self.assertEqual(sorted(found), ["gimp", "org.a.B"])
