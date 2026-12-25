"""Optional services (allow-list) and the weekly update check."""
import shutil, subprocess
from pathlib import Path
from ..i18n import tr
from .scanner import run

OPTIONAL = ("cups.service", "bluetooth.service", "ModemManager.service", "avahi-daemon.service",
            "abrtd.service", "sshd.service")
UNITS = Path.home() / ".config/systemd/user"

def services(run=run):
    """[(unit, enabled)] for the optional services present on this system."""
    out = run(["systemctl", "list-unit-files", "--type=service", "--no-legend", "--no-pager"])
    rows = (l.split() for l in out.splitlines())
    return [(r[0], r[1] == "enabled") for r in rows if len(r) > 1 and r[0] in OPTIONAL and r[1] in ("enabled", "disabled")]

def scheduled():
    return (UNITS / "timers.target.wants/pkgmaster-check.timer").exists()

def schedule(on):
    if on:
        UNITS.mkdir(parents=True, exist_ok=True)
        (UNITS / "pkgmaster-check.service").write_text("[Service]\nType=oneshot\nExecStart=/usr/bin/pkgmaster --check\n")
        (UNITS / "pkgmaster-check.timer").write_text(
            "[Timer]\nOnCalendar=weekly\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n")
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)
    subprocess.run(["systemctl", "--user", "enable" if on else "disable", "--now", "pkgmaster-check.timer"], check=False)

def waiting(run=run):
    """(system packages, Flatpak programs) with an update."""
    out = run(["dnf", "check-upgrade", "-q"])
    return (sum(1 for l in out.split("\nObsoleting")[0].splitlines() if len(l.split()) == 3),
            len(run(["flatpak", "remote-ls", "--updates", "--columns=application"]).split()))

def check(always=False):
    """Notify when updates wait. Installs nothing."""
    count = sum(waiting())
    if (count or always) and shutil.which("notify-send"):
        subprocess.run(["notify-send", "-a", "pkgmaster", "-i", "pkgmaster", tr("updates", count)], check=False)
