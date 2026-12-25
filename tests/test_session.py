import io, json, os, runpy, unittest
from contextlib import redirect_stdout
from pkgmaster.core import transfer, profiles
from pkgmaster.core.commands import summary, nvidia_queue, codec_queue

HELPER = runpy.run_path("data/pkgmaster-helper", run_name="x")

class SessionTest(unittest.TestCase):
    def serve(self, *lines):
        read, write = os.pipe()
        os.write(write, "".join(l + "\n" for l in lines).encode())
        os.close(write)
        ran, out = [], io.StringIO()
        with redirect_stdout(out):
            HELPER["session"](read, 1, lambda argv: ran.append(argv) or 0)
        os.close(read)
        return ran, out.getvalue()

    def test_serves_requests_and_marks_each_end(self):
        token = "a" * 32
        ran, out = self.serve(json.dumps({"token": token, "argv": ["snapshot"]}))
        self.assertEqual(ran, [["snapshot"]])
        self.assertIn(f"\x1ePKGM {token} 0\n", out)

    def test_stops_on_malformed_input(self):
        for bad in ("nonsense", "[]", json.dumps({"token": "x", "argv": []}), json.dumps({"token": "a" * 32, "argv": [1]})):
            self.assertEqual(self.serve(bad, json.dumps({"token": "a" * 32, "argv": ["snapshot"]}))[0], [])

    def test_session_uses_the_same_allow_list(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(HELPER["execute"](["run", "install", "/tmp/evil.rpm"]), 1)
            self.assertEqual(HELPER["execute"](["sh", "-c", "id"]), 1)

class NewCommandsTest(unittest.TestCase):
    def test_helper_accepts_what_the_drivers_page_asks(self):
        build = HELPER["build"]
        for command in nvidia_queue(False, False) + codec_queue(False, True, True):
            self.assertIsNotNone(build(command[2:]), command)
        self.assertIn("--skip-unavailable", build(["preview", "setup", "vlc"]))

    def test_summary(self):
        text = ("Total size of inbound packages is 12 MiB. Need to download 12 MiB.\n"
                "After this operation, 40 MiB extra will be used (install 40 MiB).\nNo match for argument: nothing-here\n")
        self.assertEqual(summary(text), ("12 MiB", "+40 MiB", ["nothing-here"]))

    def test_transfer_round_trip(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "a.pkgmaster")
            transfer.export(path, profiles.clean({"rpms": ["vlc"]}), folder)
            self.assertEqual(transfer.read(path)["rpms"], ["vlc"])
            with open(path, "w") as f:
                f.write("junk")
            with self.assertRaises((ValueError, OSError)):
                transfer.read(path)

    def test_groups_name_programs_of_their_profile(self):
        for key, groups in profiles.GROUPS.items():
            have = {n for kind in profiles.KINDS for n in profiles.BUILTIN[key][kind]}
            for name, names in groups:
                self.assertLessEqual(set(names.split()), have, name)
