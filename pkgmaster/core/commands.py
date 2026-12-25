"""What gets executed, and how its output is read."""
import re
from .profiles import BUILTIN, clean, missing
from .scanner import PROTECTED

HELPER = ["pkexec", "/usr/libexec/pkgmaster-helper"]
FLATHUB = [*HELPER, "run", "flathub"]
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
        if action in ("install", "setup"):
            run.append(["flatpak", "install", "-y", "--noninteractive", remote, app])
        else:
            run.append(["flatpak", "uninstall", "-y", "--noninteractive", app])
    return preview, run

def wizard_queue(add_fusion, add_flathub, chosen, packages):
    """chosen: keys of built-in profiles, or profile dicts."""
    """Queue of commands for the chosen built-in profiles."""
    queue = [[*HELPER, "run", "rpmfusion"]] if add_fusion else []
    if add_flathub:
        queue.append(FLATHUB)
    rpms, flatpaks = [], []
    for key in chosen:
        r, f = missing(clean(BUILTIN[key] if isinstance(key, str) else key), packages)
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

def summary(output):
    """(download, disk change, unavailable names) from a dnf preview."""
    download = re.search(r"Total size of inbound packages is ([\d.]+ ?[KMGT]?i?B)", output)
    disk = re.search(r"After this operation,? ([\d.]+ ?[KMGT]?i?B) (?:extra )?will be (used|freed)", output)
    skipped = re.findall(r"No match for argument:? ['\"]?([A-Za-z0-9][\w.+-]*)", output)
    change = ("-" if disk[2] == "freed" else "+") + disk[1] if disk else ""
    return (download[1] if download else "", change, sorted(set(skipped)))

def nvidia_queue(fusion_missing, has_key):
    queue = [[*HELPER, "run", "rpmfusion"]] if fusion_missing else []
    queue.append([*HELPER, "run", "setup", "kmodtool", "akmods", "mokutil", "openssl"])
    if not has_key:
        queue.append([*HELPER, "run", "nvidia-key"])
    queue.append([*HELPER, "run", "setup", "akmod-nvidia", "xorg-x11-drv-nvidia-cuda", "libva-nvidia-driver"])
    queue.append([*HELPER, "run", "nvidia-build"])
    return queue

def codec_queue(fusion_missing, free_ffmpeg, amd):
    queue = [[*HELPER, "run", "rpmfusion"]] if fusion_missing else []
    if free_ffmpeg:
        queue.append([*HELPER, "run", "ffmpeg"])
    queue.append([*HELPER, "run", "multimedia"])
    if amd:
        queue.append([*HELPER, "run", "setup", "mesa-va-drivers-freeworld"])
    return queue

UPDATE_ALL = ("m_all", [*HELPER, "preview", "upgrade"], [[*HELPER, "run", "upgrade"], FLATPAK_UPDATE])

_SECTIONS = (("Installing", "install"), ("Upgrading", "upgrade"), ("Removing", "remove"),
             ("Downgrading", "downgrade"), ("Reinstalling", "reinstall"))

def transaction(preview):
    """Rows of the dnf preview table: dicts with kind, name, version, old, size."""
    rows, kind = [], None
    for line in preview.splitlines():
        if line.startswith("Transaction Summary"):
            break
        if line and not line.startswith(" "):
            kind = next((k for start, k in _SECTIONS if line.startswith(start) and line.endswith(":")), None)
            continue
        words = line.split()
        if not kind or not words:
            continue
        if words[0] == "replacing":
            if rows and len(words) > 3:
                rows[-1]["old"] = words[3]
        elif len(words) >= 5 and words[1] in ("x86_64", "noarch", "i686"):
            rows.append({"kind": kind, "name": words[0], "version": words[2], "old": "", "size": " ".join(words[4:6])})
    return rows

def describe(command):
    """(translation key, argument) for a command, in place of the command line."""
    if command[:2] == HELPER:
        args = [a for a in command[2:] if not a.startswith("jobs=")]
        if args[1:2] == ["rollback"]:
            return "st_rollback", args[2]
        if args[:1] == ["snapshot"]:
            return "st_snapshot", ""
        verb = args[1] if len(args) > 1 else ""
        if verb in ("setup", "install"):
            return "st_install", ", ".join(args[2:])
        if verb == "remove":
            return "st_remove", ", ".join(args[2:])
        return "st_" + verb.replace("-", "_"), ""
    if command[0] == "flatpak":
        if command[1] in ("install", "uninstall") and "--unused" not in command:
            return "st_install" if command[1] == "install" else "st_remove", command[-1]
        return "st_flatpak_update" if command[1] == "update" else "st_unused", ""
    if command[0] == "fwupdmgr":
        return "st_fw_" + command[1], ""
    return "st_self", ""

def package_done(row, output):
    """"done" (installed or removed), "fetched" (downloaded) or "" for a preview row, from dnf's output."""
    version = row["version"].split(":")[-1]
    seen = re.compile(rf"(?<![\w+-]){re.escape(row['name'])}-(?:\d+:)?{re.escape(version)}")
    state = ""
    for line in output.splitlines():
        if "100%" in line and seen.search(line):
            if re.search(r"(Installing|Upgrading|Removing|Erasing|Reinstalling|Downgrading) ", line):
                return "done"
            state = "fetched"
    return state
