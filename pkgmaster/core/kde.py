"""A few KDE settings (read/write) and a backup of KDE config files."""
import shutil, tarfile
from pathlib import Path
from .scanner import run

# key, file, group, entry, default, value when ticked, value when not
SETTINGS = (("k_single", "kdeglobals", "KDE", "SingleClick", "false", "true", "false"),
            ("k_anim", "kdeglobals", "KDE", "AnimationDurationFactor", "1", "1", "0"),
            ("k_index", "baloofilerc", "Basic Settings", "Indexing-Enabled", "true", "true", "false"),
            ("k_night", "kwinrc", "NightColor", "Active", "false", "true", "false"),
            ("k_logout", "ksmserverrc", "General", "confirmLogout", "true", "true", "false"),
            ("k_session", "ksmserverrc", "General", "loginMode", "restorePreviousLogout", "restorePreviousLogout", "emptySession"))
FILES = ("kdeglobals", "kwinrc", "kglobalshortcutsrc", "plasma-org.kde.plasma.desktop-appletsrc",
         "plasmashellrc", "dolphinrc", "konsolerc", "baloofilerc", "kxkbrc",
         "kscreenlockerrc", "kcminputrc", "klipperrc", "kiorc", "klaunchrc", "ksplashrc", "mimeapps.list")

def available():
    return bool(shutil.which("kreadconfig6") and shutil.which("kwriteconfig6"))

def read(file, group, entry, default):
    return run(["kreadconfig6", "--file", file, "--group", group, "--key", entry, "--default", default]).strip()

def write(file, group, entry, value):
    run(["kwriteconfig6", "--notify", "--file", file, "--group", group, "--key", entry, value])

def backup(target, config=None):
    config = Path(config or Path.home() / ".config")
    with tarfile.open(target, "w:gz") as tar:
        for name in FILES:
            if (config / name).is_file():
                tar.add(config / name, arcname=name)

def restore(source, config=None):
    """Only the known file names are written, never other paths from the archive."""
    config = Path(config or Path.home() / ".config")
    with tarfile.open(source, "r:gz") as tar:
        members = [m for m in tar.getmembers() if m.isfile() and m.name in FILES]
        for member in members:
            (config / member.name).write_bytes(tar.extractfile(member).read())
    return len(members)
