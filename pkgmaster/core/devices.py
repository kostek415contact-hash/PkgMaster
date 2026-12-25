"""Monitors, sound, Bluetooth, network, virtual desktops, shortcuts. All without root."""
import json, re
from pathlib import Path
from .scanner import run

def _json(text):
    try:
        return json.loads(text)
    except ValueError:
        return None

# ---- monitors (KDE's kscreen) ----
def monitors(run=run):
    """[{name, current: mode id, modes: [(id, label)]}] of the enabled screens."""
    data = _json(run(["kscreen-doctor", "-j"])) or {}
    result = []
    for out in data.get("outputs", []):
        if not out.get("enabled") or not out.get("connected", True):
            continue
        modes = []
        for mode in out.get("modes", []):
            size = mode.get("size", {})
            label = f"{size.get('width')}×{size.get('height')}  {mode.get('refreshRate', 0):.0f} Hz"
            modes.append((str(mode["id"]), label))
        result.append({"name": out["name"], "current": str(out.get("currentModeId", "")), "modes": modes})
    return result

def set_mode(output, mode, run=run):
    run(["kscreen-doctor", f"output.{output}.mode.{mode}"])

# ---- sound ----
def sound(kind, run=run):
    """kind: "sinks" (speakers) or "sources" (microphones). (current name, [(name, description)])."""
    items = _json(run(["pactl", "-f", "json", "list", kind])) or []
    found = [(i["name"], i.get("description") or i["name"]) for i in items if not i["name"].endswith(".monitor")]
    return run(["pactl", f"get-default-{kind[:-1]}"]).strip(), found

def set_sound(kind, name, run=run):
    run(["pactl", f"set-default-{kind[:-1]}", name])

# ---- Bluetooth ----
def bluetooth(run=run):
    """(powered or None when there is no adapter, [(address, name, connected)] of paired devices)."""
    show = run(["bluetoothctl", "show"])
    if "Powered:" not in show:
        return None, []
    connected = {l.split()[1] for l in run(["bluetoothctl", "devices", "Connected"]).splitlines() if l.startswith("Device ")}
    paired = [l.split(" ", 2) for l in run(["bluetoothctl", "devices", "Paired"]).splitlines() if l.startswith("Device ")]
    return "Powered: yes" in show, [(p[1], p[2] if len(p) > 2 else p[1], p[1] in connected) for p in paired]

def bluetooth_power(on, run=run):
    run(["bluetoothctl", "power", "on" if on else "off"])

def bluetooth_connect(address, on, run=run):
    run(["bluetoothctl", "connect" if on else "disconnect", address])

# ---- network ----
DNS = {"auto": ("", ""),
       "cloudflare": ("1.1.1.1 1.0.0.1", "2606:4700:4700::1111 2606:4700:4700::1001"),
       "google": ("8.8.8.8 8.8.4.4", "2001:4860:4860::8888 2001:4860:4860::8844"),
       "quad9": ("9.9.9.9 149.112.112.112", "2620:fe::fe 2620:fe::9")}

def connection(run=run):
    """(name, IPv4 DNS set by hand) of the first wired or Wi-Fi connection, or ("", "")."""
    for line in run(["nmcli", "-t", "-f", "NAME,TYPE", "connection", "show", "--active"]).splitlines():
        name, _, kind = line.rpartition(":")
        if kind.endswith(("ethernet", "wireless")):
            name = name.replace("\\:", ":")
            return name, run(["nmcli", "-g", "ipv4.dns", "connection", "show", name]).strip().replace(",", " ")
    return "", ""

def dns_commands(name, v4, v6=""):
    """nmcli commands; an empty v4 returns to the DNS given by the router."""
    ignore = "yes" if v4 else "no"
    return [["nmcli", "connection", "modify", name, "ipv4.dns", v4, "ipv4.ignore-auto-dns", ignore,
             "ipv6.dns", v6, "ipv6.ignore-auto-dns", ignore],
            ["nmcli", "connection", "up", name]]

def valid_dns(text):
    parts = text.replace(",", " ").split()
    ok = all(re.fullmatch(r"(\d{1,3}\.){3}\d{1,3}", p) and all(int(n) < 256 for n in p.split(".")) for p in parts)
    return " ".join(parts) if parts and ok else ""

def firewall(run=run):
    """True/False when firewalld is installed, else None."""
    state = run(["systemctl", "is-active", "firewalld"]).strip()
    enabled = run(["systemctl", "is-enabled", "firewalld"]).strip()
    return None if enabled in ("", "not-found") else state == "active"

# ---- virtual desktops ----
KWIN = ["qdbus-qt6", "org.kde.KWin", "/VirtualDesktopManager"]

def desktops(run=run):
    text = run([*KWIN, "org.kde.KWin.VirtualDesktopManager.count"]).strip()
    return int(text) if text.isdigit() else 0

def set_desktops(wanted, run=run, ids=None):
    have = desktops(run)
    if not have:
        return
    for number in range(have, wanted):
        run([*KWIN, "org.kde.KWin.VirtualDesktopManager.createDesktop", str(number), ""])
    if wanted < have:
        ids = ids or (lambda n: run(["kreadconfig6", "--file", "kwinrc", "--group", "Desktops", "--key", f"Id_{n}"]).strip())
        for identifier in [ids(n) for n in range(have, max(wanted, 1), -1)]:
            if identifier:
                run([*KWIN, "org.kde.KWin.VirtualDesktopManager.removeDesktop", identifier])

# ---- keyboard shortcuts (read only; KDE's own window edits them) ----
def shortcuts(path=None):
    """[(program, action, keys)] with a key assigned, from kglobalshortcutsrc."""
    path = Path(path or Path.home() / ".config/kglobalshortcutsrc")
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    rows, group, friendly, pending = [], "", {}, []
    for line in lines:
        if line.startswith("["):
            group = line.strip("[]").split("][")[-1]
            continue
        key, _, value = line.partition("=")
        if key == "_k_friendly_name":
            friendly[group] = value
            continue
        parts = value.split(",")
        if len(parts) >= 3:
            keys = parts[0].replace("\\t", " / ")
        else:
            keys = value if key == "_launch" else ""
        if keys and keys != "none":
            pending.append((group, parts[-1] if len(parts) >= 3 else key, keys))
    for group, action, keys in pending:
        rows.append((friendly.get(group, group), action, keys))
    return rows
