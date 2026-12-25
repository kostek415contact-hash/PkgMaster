"""Read-only package detection. Nothing here changes the system."""
import glob, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

@dataclass
class Package:
    name: str
    source: str            # rpm | flatpak | snap | appimage
    version: str = ""
    size: int = 0          # bytes, 0 = unknown
    summary: str = ""
    category: str = "other"
    rating: str = "unrated"
    hardware: str = ""      # drivers only: used | unused | unknown
    mine: bool = False
    origin: str = ""        # flatpak remote

PROTECTED = re.compile(r"^(kernel($|-)|systemd|dnf|libdnf|rpm($|-libs)|glibc|NetworkManager|grub2|shim|dracut|"
    r"sudo$|polkit|bash$|selinux-policy|plasma-(desktop|workspace|login)|sddm|akmod-nvidia|kmod-nvidia|xorg-x11-drv-nvidia|flatpak($|-libs)|python3($|-libs|-pyqt6)|pkgmaster)")
DRIVER = re.compile(r"^(akmod-|kmod-|xorg-x11-drv-|broadcom-wl|mesa-(dri|vulkan)-drivers)|-firmware$")
CODEC = re.compile(r"^(gstreamer1-plugin|ffmpeg|libavcodec|x26[45]|lame|libheif|libva-.*driver)")
LIBRARY = re.compile(r"^lib|-libs$")
UNNEEDED = {"kmahjongg", "kmines", "kpat"}          # deliberately short: cautious
OPTIONAL = {"kmail", "kontact", "korganizer", "konqueror", "elisa-player", "dragon", "kdeconnectd"}

def run(cmd):
    """stdout of cmd; '' when the tool is missing or hangs."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120,
                              env={**os.environ, "LC_ALL": "C.UTF-8"}).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""

def parse_size(text):
    m = re.match(r"([\d.,]+)\s*([kKMGT]?)B", text.replace("\xa0", " ").strip())
    if not m:
        return 0
    return int(float(m[1].replace(",", ".")) * 1000 ** ("KMGT".find(m[2].upper()) + 1 if m[2] else 0))

def classify(p, apps=frozenset()):
    if p.source != "rpm":
        p.category = "app"
        return p
    for cat, hit in (("driver", DRIVER.search(p.name)), ("codec", CODEC.search(p.name)),
                     ("app", p.name in apps), ("library", LIBRARY.search(p.name))):
        if hit:
            p.category = cat
            break
    if PROTECTED.search(p.name):
        p.rating = "system"
    elif p.name in UNNEEDED:
        p.rating = "unneeded"
    elif p.name in OPTIONAL:
        p.rating = "optional"
    return p

def scan_rpm(run=run):
    files = glob.glob("/usr/share/applications/*.desktop")
    apps = frozenset(run(["rpm", "-qf", "--qf", "%{NAME}\n", *files]).split("\n")) if files else frozenset()
    out = run(["rpm", "-qa", "--qf", "%{NAME}\t%{VERSION}-%{RELEASE}\t%{SIZE}\t%{SUMMARY}\n"])
    result = []
    for line in out.splitlines():
        f = line.split("\t", 3)
        if len(f) == 4 and f[0] != "gpg-pubkey":
            result.append(classify(Package(f[0], "rpm", f[1], int(f[2] or 0), f[3]), apps))
    return result

# (package pattern, vendor ids, graphics card only)
HARDWARE = ((r"nvidia", {"10de"}, True), (r"^xorg-x11-drv-intel|^intel-gpu-firmware", {"8086"}, True),
            (r"^xorg-x11-drv-(amdgpu|ati)|^amd-gpu-firmware", {"1002"}, True),
            (r"^(akmod-wl|kmod-wl|broadcom-wl)", {"14e4", "0a5c"}, False),
            (r"^xorg-x11-drv-vmware", {"15ad"}, True), (r"^xorg-x11-drv-qxl", {"1b36"}, True))

def devices(sys="/sys/bus"):
    """set of (vendor id, is graphics card) for PCI and USB devices."""
    found = set()
    for pattern, gpu_file in (("pci/devices/*/vendor", "class"), ("usb/devices/*/idVendor", None)):
        for f in glob.glob(f"{sys}/{pattern}"):
            try:
                vendor = Path(f).read_text().strip().lower().removeprefix("0x")
                gpu = bool(gpu_file) and (Path(f).parent / gpu_file).read_text().startswith("0x03")
            except OSError:
                continue
            found.add((vendor, gpu))
    return found

def hardware_state(name, found):
    for pattern, vendors, gpu_only in HARDWARE:
        if re.search(pattern, name):
            if not found:
                break
            return "used" if any(v in vendors and (g or not gpu_only) for v, g in found) else "unused"
    return "unknown"

def dependents(name):
    """Installed packages that need `name`; None when the query fails."""
    try:
        r = subprocess.run(["dnf", "-C", "repoquery", "--installed", "--recursive", "--whatrequires", name,
                            "--qf", "%{name}\n"], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return sorted(set(r.stdout.split()) - {name}) if r.returncode == 0 else None

def scan_flatpak(run=run):
    result = []
    for kind, category in (("--app", "app"), ("--runtime", "library")):
        for line in run(["flatpak", "list", kind, "--columns=application,version,size,name,origin"]).splitlines():
            f = line.split("\t")
            if len(f) >= 4:
                result.append(Package(f[0], "flatpak", f[1], parse_size(f[2]), f[3], category,
                                      origin=f[4] if len(f) > 4 else ""))
    return result

def scan_snap(run=run):
    rows = [l.split() for l in run(["snap", "list"]).splitlines()[1:]]
    return [classify(Package(r[0], "snap", r[1])) for r in rows if len(r) > 1]

def scan_appimage(home=None):
    home = Path(home or Path.home())
    result = []
    for folder in ("Applications", "AppImages", ".local/bin", "Downloads"):
        d = home / folder
        if d.is_dir():
            result += [classify(Package(f.stem, "appimage", size=f.stat().st_size, summary=str(f)))
                       for f in d.iterdir() if f.suffix.lower() == ".appimage" and f.is_file()]
    return result

def scan_all(progress=lambda source: None):
    """The slow tools run side by side; the whole scan takes about as long as the slowest one."""
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = {source: pool.submit(fn) for source, fn in
                (("rpm", scan_rpm), ("flatpak", scan_flatpak), ("snap", scan_snap), ("appimage", scan_appimage))}
        wanted = pool.submit(run, ["dnf", "-C", "repoquery", "--userinstalled", "--qf", "%{name}\n"])
        result = []
        for source, job in jobs.items():
            progress(source)
            result += job.result()
        mine = set(wanted.result().split())
    found = devices()
    for p in result:
        if p.category == "driver":
            p.hardware = hardware_state(p.name, found)
            if p.hardware == "used":
                p.rating = "system"
        p.mine = p.category == "app" and (p.source != "rpm" or p.name in mine)
    return sorted(result, key=lambda p: p.name.lower())
