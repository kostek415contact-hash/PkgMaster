"""Diagnostics, boot time, Flatpak permissions, firmware, snapshots and the report for asking for help."""
import json, re
from pathlib import Path
from .scanner import run

# ---- health ----
def failed_units(run=run):
    out = run(["systemctl", "--failed", "--no-legend", "--plain", "--no-pager"])
    return [l.split()[0] for l in out.splitlines() if l.split()]

def errors(run=run, limit=40):
    """The last error messages of this boot, identical ones counted."""
    out = run(["journalctl", "-p", "3", "-b", "-n", "400", "--no-pager", "-o", "cat"])
    seen = {}
    for line in out.splitlines():
        if line.strip() and not line.startswith("-- "):
            seen[line] = seen.pop(line, 0) + 1
    return [(line, count) for line, count in list(seen.items())[-limit:]][::-1]

def temperatures(root="/sys/class/hwmon"):
    """[(sensor, degrees)] the hottest reading of every chip."""
    result = []
    for chip in sorted(Path(root).glob("hwmon*")):
        try:
            name = (chip / "name").read_text().strip()
            values = [int(f.read_text()) / 1000 for f in chip.glob("temp*_input")]
        except (OSError, ValueError):
            continue
        if values:
            result.append((name, max(values)))
    return result

def disks(run=run):
    """Device paths of whole disks."""
    out = run(["lsblk", "-dn", "-o", "NAME,TYPE"])
    return [f"/dev/{l.split()[0]}" for l in out.splitlines() if l.split()[1:] == ["disk"] and not l.startswith(("zram", "loop"))]

# ---- boot time ----
def boot_summary(run=run):
    lines = run(["systemd-analyze", "time"]).splitlines()
    return lines[0] if lines else ""

def boot_blame(run=run, limit=25):
    """[(time text, unit)] slowest first."""
    out = run(["systemd-analyze", "blame", "--no-pager"])
    rows = (l.strip().rsplit(" ", 1) for l in out.splitlines())
    return [(r[0], r[1]) for r in rows if len(r) == 2][:limit]

# ---- Flatpak permissions ----
PERMISSIONS = (("fp_files", "filesystem", ("host", "home"), "--nofilesystem={}"),
               ("fp_network", "shared", ("network",), "--unshare={}"),
               ("fp_devices", "devices", ("all",), "--nodevice={}"),
               ("fp_sound", "sockets", ("pulseaudio",), "--nosocket={}"))

def flatpaks(run=run):
    """[(id, name)]."""
    out = run(["flatpak", "list", "--app", "--columns=application,name"])
    return [tuple(l.split("\t", 1)) for l in out.splitlines() if "\t" in l]

def permissions(app, run=run):
    """{permission key: allowed}."""
    text = run(["flatpak", "info", "--show-permissions", app])
    found = {}
    for line in text.splitlines():
        key, _, value = line.partition("=")
        found[key.removesuffix("s") if key == "filesystems" else key] = {v.split(":")[0] for v in value.split(";") if v}
    return {name: bool(found.get(key, set()) & set(values)) for name, key, values, _ in PERMISSIONS}

def forbid(app, name, run=run):
    """Take a permission away for this user. `restore` gives the program's own defaults back."""
    _, _, values, option = next(p for p in PERMISSIONS if p[0] == name)
    run(["flatpak", "override", "--user", *(option.format(v) for v in values), app])

def restore(app, run=run):
    run(["flatpak", "override", "--user", "--reset", app])

# ---- firmware (fwupd) ----
def firmware(run=run):
    """[(device, current version, new version)] with an update waiting, None without fwupd."""
    out = run(["fwupdmgr", "get-updates", "--json"])
    if not out and not run(["fwupdmgr", "--version"]):
        return None
    try:
        devices = json.loads(out).get("Devices", [])
    except (ValueError, AttributeError):
        return []
    return [(d.get("Name", "?"), d.get("Version", ""), d["Releases"][0].get("Version", "")) for d in devices if d.get("Releases")]

FIRMWARE_UPDATE = [["fwupdmgr", "refresh", "--force"], ["fwupdmgr", "update", "-y", "--no-reboot-check"]]

# ---- dnf history: the safe way back ----
def transactions(run=run, limit=15):
    """[(id, description)] newest first."""
    rows = []
    for line in run(["dnf", "history", "list"]).splitlines():
        parts = line.split(None, 1)
        if parts and parts[0].isdigit():
            rows.append((parts[0], " ".join(parts[1].split()) if len(parts) > 1 else ""))
    return sorted(rows, key=lambda r: -int(r[0]))[:limit]

# ---- snapshots (snapper) ----
def parse_snapshots(text):
    """Output of `snapper --machine-readable csv list --columns number,date,description`."""
    rows = (l.split(",", 2) for l in text.splitlines()[1:])
    return [(r[0], r[1], r[2].strip('"')) for r in rows if len(r) == 3 and r[0].isdigit() and r[0] != "0"][::-1]

# ---- report ----
def report(facts, failed, problems, home=None, host=""):
    """Plain text for a forum. The user's name and the computer's name are removed."""
    home = str(home or Path.home())
    lines = [f"{k}: {v}" for k, v in facts] + ["", "Failed units: " + (", ".join(failed) or "none"), "", "Errors:"]
    lines += [f"{count}x {line}" for line, count in problems[:25]]
    text = "\n".join(lines).replace(home, "~")
    user = home.rstrip("/").rsplit("/", 1)[-1]
    for secret, stand_in in ((user, "<user>"), (host, "<computer>")):
        if len(secret) > 2:
            text = re.sub(rf"(?<![A-Za-z0-9]){re.escape(secret)}(?![A-Za-z0-9])", stand_in, text)
    return text
