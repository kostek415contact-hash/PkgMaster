"""What gets executed, and how its output is read."""
import re
from .profiles import BUILTIN, clean, missing
from .scanner import PROTECTED

HELPER = ["pkexec", "/usr/libexec/pkgmaster-helper"]
FLATHUB = ["flatpak", "remote-add", "--if-not-exists", "flathub", "https://dl.flathub.org/repo/flathub.flatpakrepo"]
FLATPAK_UPDATE = ["flatpak", "update", "-y", "--noninteractive"]
FLATPAK_UNUSED = ["flatpak", "uninstall", "--unused", "-y", "--noninteractive"]

def problem(output, code):
    """Translation key that explains a failure, or None."""
    if code in (126, 127):
        return "err_auth"
    for key, pattern in (("err_net", r"Curl error|Failed to download|Could not resolve"),
                         ("err_space", r"No space left|more space"), ("err_lock", r"(?i)obtain.*lock")):
        if re.search(pattern, output):
            return key
    return None

def blocked(preview):
    """Protected package names listed in a removal preview."""
    words = (line.split()[0] for line in preview.splitlines() if line.startswith(" ") and line.split())
    return sorted({w for w in words if PROTECTED.search(w)})

def commands(action, rpms, flatpaks):
    """flatpaks: [(app id, remote)]. Returns (dnf preview or None, commands to run)."""
    preview, run = None, []
    if rpms:
        preview = [*HELPER, "preview", action, *rpms]
        run.append([*HELPER, "run", action, *rpms])
    for app, remote in flatpaks:
        if action == "install":
            run.append(["flatpak", "install", "-y", "--noninteractive", remote, app])
        else:
            run.append(["flatpak", "uninstall", "-y", "--noninteractive", app])
    return preview, run

def wizard_queue(add_fusion, add_flathub, chosen, packages):
    """Queue of commands for the chosen built-in profiles."""
    queue = [[*HELPER, "run", "rpmfusion"]] if add_fusion else []
    if add_flathub:
        queue.append(FLATHUB)
    rpms, flatpaks = [], []
    for key in chosen:
        r, f = missing(clean(BUILTIN[key]), packages)
        rpms += [n for n in r if n not in rpms]
        flatpaks += [n for n in f if n not in flatpaks]
    if rpms:
        queue.append([*HELPER, "run", "setup", *rpms])
    queue += [["flatpak", "install", "-y", "--noninteractive", "flathub", n] for n in flatpaks]
    return queue

def steps(output):
    """(done, total) of the last "[ 3/10]" in dnf output, or None."""
    found = re.findall(r"\[\s*(\d+)/(\d+)\]", output[-2000:])
    return tuple(map(int, found[-1])) if found else None

def speed(output):
    """The last download speed text such as "1.4 MiB/s", or ""."""
    found = re.findall(r"[\d.]+ [KMG]i?B/s", output[-2000:])
    return found[-1] if found else ""

def speed_bytes(text):
    """'1.4 MiB/s' -> bytes per second."""
    m = re.match(r"([\d.]+) ([KMG])i?B/s", text)
    return float(m[1]) * 1024 ** ("KMG".index(m[2]) + 1) if m else 0
