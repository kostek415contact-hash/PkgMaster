import tempfile, unittest
from pathlib import Path
from pkgmaster.core import net

class NetTest(unittest.TestCase):
    def test_only_real_cards_count(self):
        with tempfile.TemporaryDirectory() as base:
            for name, real, value in (("wlan0", True, 1000), ("enp1s0", True, 5), ("lo", False, 999), ("tun0", False, 7)):
                card = Path(base, name)
                (card / "statistics").mkdir(parents=True)
                (card / "statistics" / "rx_bytes").write_text(f"{value}\n")
                if real:
                    (card / "device").mkdir()
            self.assertEqual(net.received(base), 1005)

    def test_meter(self):
        meter = net.Meter(500, 10.0)
        self.assertEqual((meter.got, meter.rate), (0, 0))
        for second in range(1, 6):
            meter.add(500 + 1000 * second, 10.0 + second)
        self.assertEqual((meter.got, meter.rate), (5000, 1000))

    def test_dnf_total(self):
        line = "Total size of inbound packages is 1 GiB. Need to download 480.5 MiB."
        self.assertEqual(net.to_download(line), int(480.5 * 1024 ** 2))
        self.assertEqual(net.to_download("nothing here"), 0)
        self.assertEqual(net.size(480.5 * 1024 ** 2), "480.5 MiB")
