import runpy, unittest
from pkgmaster.core import machine, services, updater
from pkgmaster.core.commands import HELPER, describe, package_done, transaction, nvidia_queue, codec_queue

PREVIEW = """Updating and loading repositories:
Package                  Arch   Version        Repository     Size
Upgrading:
 vlc                     x86_64 1:3.0.22-1.fc45 updates    10.0 MiB
   replacing vlc         x86_64 1:3.0.21-1.fc45 updates     9.9 MiB
Installing dependencies:
 vlc-libs                noarch 3.0.22-1.fc45   updates     2.0 MiB

Transaction Summary:
 Installing:        1 package
"""

class StartTest(unittest.TestCase):
    def test_preview_rows_keep_old_and_new_version(self):
        rows = transaction(PREVIEW)
        self.assertEqual([(r["kind"], r["name"]) for r in rows], [("upgrade", "vlc"), ("install", "vlc-libs")])
        self.assertEqual((rows[0]["old"], rows[0]["version"], rows[0]["size"]),
                         ("1:3.0.21-1.fc45", "1:3.0.22-1.fc45", "10.0 MiB"))

    def test_progress_of_one_package(self):
        row = transaction(PREVIEW)[0]
        fetched = "[1/2] vlc-1:3.0.22-1.fc45.x86_64 100% | 2 MiB/s\n"
        self.assertEqual(package_done(row, "[1/2] vlc-libs-3.0.22-1.fc45.noarch 100%\n"), "")
        self.assertEqual(package_done(row, fetched), "fetched")
        self.assertEqual(package_done(row, fetched + "[2/3] Upgrading vlc-1:3.0.22-1.fc45.x86_64 100%\n"), "done")

    def test_every_command_of_the_drivers_page_has_a_name(self):
        from pkgmaster.i18n import EN
        for command in nvidia_queue(True, False) + codec_queue(True, True, True) + [[*HELPER, "snapshot"], ["flatpak", "update", "-y"]]:
            self.assertIn(describe(command)[0], EN, command)

    def test_reboot_needed_only_for_a_newer_kernel(self):
        listing = lambda _: "kernel-core-6.20.1-1.fc45.x86_64   date\nkernel-core-6.19.0-1.fc45.x86_64   date\n"
        self.assertTrue(machine.reboot_needed(listing, "6.19.0-1.fc45.x86_64"))
        self.assertFalse(machine.reboot_needed(listing, "6.20.1-1.fc45.x86_64"))
        self.assertFalse(machine.reboot_needed(lambda _: "", "x"))

    def test_counts_waiting_updates(self):
        out = {"dnf": "a.x86_64 1 updates\nb.noarch 2 updates\n", "flatpak": "org.a.B\n"}
        self.assertEqual(services.waiting(lambda c: out[c[0]]), (2, 1))

    def test_update_without_a_checksum_is_refused(self):
        import io, tempfile, urllib.request
        from unittest import mock
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"x")):
            with self.assertRaises(ValueError):
                updater.download("https://example.invalid/a.rpm", "", folder)

    def test_name_check_fails_only_on_certain_absence(self):
        check = runpy.run_path("tools/check_names.py", run_name="x")
        rpms, apps = check["names"]()
        self.assertIn("steam", rpms)
        self.assertIn("com.discordapp.Discord", apps)
        self.assertFalse(check["report"]([], {"a.b.C": 0, "d.e.F": 200})[1])
        self.assertTrue(check["report"]([], {"a.b.C": 404})[1])
