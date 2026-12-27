"""Bytes received from the network, to show that a long download is alive.

dnf prints a line only when a file is complete, so a big package on a slow link looks like a hang.
The counters of the network cards need no rights and grow all the time."""
import re
from pathlib import Path

SYS = Path("/sys/class/net")
ACTIVE = 20 * 1024      # bytes per second; less is background noise
UNITS = {"": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3}

def received(base=SYS):
    """Total of the real cards; loopback, bridges and tunnels would count the same bytes twice."""
    total = 0
    for card in Path(base).glob("*"):
        try:
            if (card / "device").exists():
                total += int((card / "statistics" / "rx_bytes").read_text())
        except (OSError, ValueError):
            pass
    return total

def to_download(output):
    """Bytes dnf says it has to fetch, or 0."""
    found = re.findall(r"Need to download ([\d.]+) ?([KMG]?)i?B", output)
    return int(float(found[-1][0]) * UNITS[found[-1][1]]) if found else 0

def size(number):
    for unit, step in (("GiB", 1024 ** 3), ("MiB", 1024 ** 2)):
        if number >= step:
            return f"{number / step:.1f} {unit}"
    return f"{number / 1024:.0f} KiB"

class Meter:
    """Feed it the counter once in a while; it keeps the amount since the start and the current rate."""
    def __init__(self, count, now):
        self.first, self.samples = count, [(now, count)]

    def add(self, count, now):
        self.samples = (self.samples + [(now, count)])[-4:]     # smoothed over about three seconds

    @property
    def got(self):
        return max(0, self.samples[-1][1] - self.first)

    @property
    def rate(self):
        (t0, c0), (t1, c1) = self.samples[0], self.samples[-1]
        return max(0, c1 - c0) / (t1 - t0) if t1 > t0 else 0

    @property
    def due(self):
        return self.samples[-1][0] + 1
