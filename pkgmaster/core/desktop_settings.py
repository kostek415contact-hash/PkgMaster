"""Settings of KDE and of the session that need no password. Read and written with KDE's own tools."""
import os, shutil
from pathlib import Path
from . import kde
from .scanner import run

# key, section, file, group, entry, default, choices. A switch has two choices: (on, off).
# The default is what KDE does when the entry is missing from the file.
SWITCH = "switch"
CHOICE = "choice"
ITEMS = (
    ("x_nighttemp", "screen", CHOICE, "kwinrc", "NightColor", "NightTemperature", "4500",
     (("5500", "5500 K"), ("4500", "4500 K"), ("3500", "3500 K"), ("2700", "2700 K"))),
    ("x_autolock", "screen", SWITCH, "kscreenlockerrc", "Daemon", "Autolock", "true", ("true", "false")),
    ("x_locktime", "screen", CHOICE, "kscreenlockerrc", "Daemon", "Timeout", "5",
     (("1", "1 min"), ("5", "5 min"), ("10", "10 min"), ("15", "15 min"), ("30", "30 min"), ("60", "60 min"))),
    ("x_focus", "windows", CHOICE, "kwinrc", "Windows", "FocusPolicy", "ClickToFocus",
     (("ClickToFocus", "x_click"), ("FocusFollowsMouse", "x_follow"))),
    ("x_place", "windows", CHOICE, "kwinrc", "Windows", "Placement", "Centered",
     (("Centered", "x_center"), ("Smart", "x_smart"), ("UnderMouse", "x_mouse"))),
    ("x_borderless", "windows", SWITCH, "kwinrc", "Windows", "BorderlessMaximizedWindows", "false", ("true", "false")),
    ("x_blur", "windows", SWITCH, "kwinrc", "Plugins", "blurEnabled", "true", ("true", "false")),
    ("x_wobbly", "windows", SWITCH, "kwinrc", "Plugins", "wobblywindowsEnabled", "false", ("true", "false")),
    ("x_lamp", "windows", SWITCH, "kwinrc", "Plugins", "magiclampEnabled", "false", ("true", "false")),
    ("x_shake", "windows", SWITCH, "kwinrc", "Plugins", "shakecursorEnabled", "true", ("true", "false")),
    ("x_numlock", "input", CHOICE, "kcminputrc", "Keyboard", "NumLock", "2",
     (("0", "x_on"), ("1", "x_off"), ("2", "x_keep"))),
    ("x_busy", "input", SWITCH, "klaunchrc", "FeedbackStyle", "BusyCursor", "true", ("true", "false")),
    ("x_clip", "input", CHOICE, "klipperrc", "General", "MaxClipItems", "20",
     (("5", "5"), ("20", "20"), ("50", "50"), ("200", "200"))),
    ("x_del_confirm", "files", SWITCH, "kiorc", "Confirmations", "ConfirmDelete", "true", ("true", "false")),
    ("x_trash_confirm", "files", SWITCH, "kiorc", "Confirmations", "ConfirmEmptyTrash", "true", ("true", "false")),
    ("x_delete_entry", "files", SWITCH, "kdeglobals", "KDE", "ShowDeleteCommand", "false", ("true", "false")),
    ("x_fullpath", "files", SWITCH, "dolphinrc", "General", "ShowFullPath", "false", ("true", "false")),
    ("x_tabs", "files", SWITCH, "dolphinrc", "General", "RememberOpenedTabs", "true", ("true", "false")),
    ("x_splash", "files_start", SWITCH, "ksplashrc", "KSplash", "Engine", "KSplashQML", ("KSplashQML", "none")),
)

def read_all(read=kde.read):
    """{key: current value}."""
    return {key: read(file, group, entry, default) or default for key, _, _, file, group, entry, default, _ in ITEMS}

def write(key, value, write=kde.write, run=run):
    _, _, _, file, group, entry, _, _ = next(i for i in ITEMS if i[0] == key)
    write(file, group, entry, value)
    if key == "x_lamp":                 # the two minimise effects exclude each other
        write("kwinrc", "Plugins", "squashEnabled", "false" if value == "true" else "true")
    if file == "kwinrc" and shutil.which("qdbus-qt6"):
        run(["qdbus-qt6", "org.kde.KWin", "/KWin", "reconfigure"])

# ---- default programs ----
ROLES = (("x_browser", ("x-scheme-handler/http", "x-scheme-handler/https", "text/html")),
         ("x_mail", ("x-scheme-handler/mailto",)),
         ("x_video", ("video/mp4", "video/x-matroska", "video/webm", "video/x-msvideo")),
         ("x_music", ("audio/mpeg", "audio/flac", "audio/ogg", "audio/x-wav")),
         ("x_image", ("image/jpeg", "image/png", "image/webp", "image/gif")),
         ("x_pdf", ("application/pdf",)),
         ("x_text", ("text/plain",)),
         ("x_folder", ("inode/directory",)))
APP_FOLDERS = ("/usr/share/applications", "/var/lib/flatpak/exports/share/applications",
               str(Path.home() / ".local/share/flatpak/exports/share/applications"),
               str(Path.home() / ".local/share/applications"))

def handlers(folders=APP_FOLDERS, lang="en"):
    """{role key: [(name, desktop file name)]} of programs able to open the role's main type."""
    result = {role: {} for role, _ in ROLES}
    for folder in folders:
        for path in Path(folder).glob("*.desktop"):
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            entry = {}
            for line in text.split("[Desktop Entry]", 1)[-1].split("\n["):
                for part in line.splitlines():
                    key, _, value = part.partition("=")
                    entry.setdefault(key, value)
                break
            if entry.get("NoDisplay") == "true" or "MimeType" not in entry:
                continue
            name = entry.get(f"Name[{lang}]") or entry.get("Name") or path.stem
            types = set(entry["MimeType"].split(";"))
            for role, mimes in ROLES:
                if mimes[0] in types:
                    result[role][path.name] = name
    return {role: sorted(((n, f) for f, n in found.items()), key=lambda p: p[0].lower()) for role, found in result.items()}

def current_handlers(run=run):
    return {role: run(["xdg-mime", "query", "default", mimes[0]]).strip() for role, mimes in ROLES}

def set_handler(role, desktop, run=run):
    run(["xdg-mime", "default", desktop, *dict(ROLES)[role]])

# ---- power profile ----
PROFILES = ("power-saver", "balanced", "performance")

def power(run=run):
    """(current, available), or ("", ()) without a power profile service."""
    current = run(["powerprofilesctl", "get"]).strip()
    listing = run(["powerprofilesctl", "list"])
    return (current, tuple(p for p in PROFILES if f"{p}:" in listing)) if current in PROFILES else ("", ())

def set_power(name, run=run):
    if name in PROFILES:
        run(["powerprofilesctl", "set", name])

# ---- icon and cursor themes: the folders that exist ----
ICON_ROOTS = ("/usr/share/icons", str(Path.home() / ".local/share/icons"), str(Path.home() / ".icons"))

def themes(roots=ICON_ROOTS):
    """(icon themes, cursor themes) as folder names."""
    icons, cursors = set(), set()
    for root in roots:
        for folder in Path(root).glob("*"):
            if (folder / "cursors").is_dir():
                cursors.add(folder.name)
            try:
                if folder.name not in ("hicolor", "default", "locolor") and "Directories=" in (folder / "index.theme").read_text(errors="replace"):
                    icons.add(folder.name)
            except OSError:
                continue
    return sorted(icons), sorted(cursors)

# ---- facts about the computer ----
def about(run=run, proc="/proc", release="/etc/os-release"):
    def text(path):
        try:
            return Path(path).read_text(errors="replace")
        except OSError:
            return ""
    def first(source, start, separator):
        line = next((l for l in source.splitlines() if l.startswith(start)), "")
        return line.partition(separator)[2].strip().strip('"')
    memory = first(text(f"{proc}/meminfo"), "MemTotal", ":").split()
    disk = shutil.disk_usage("/")
    cards = [l.split(": ", 1)[-1] for l in run(["lspci"]).splitlines() if "VGA" in l or "3D controller" in l]
    plasma = run(["plasmashell", "--version"]).split()
    return (("i_system", first(text(release), "PRETTY_NAME", "=")),
            ("i_plasma", plasma[-1] if plasma else ""),
            ("i_kernel", os.uname().release),
            ("i_cpu", first(text(f"{proc}/cpuinfo"), "model name", ":")),
            ("i_ram", f"{int(memory[0]) / 1024 ** 2:.1f} GiB" if memory else ""),
            ("i_gpu", ", ".join(cards)),
            ("i_disk", f"{disk.free / 1e9:.0f} GB / {disk.total / 1e9:.0f} GB"))
