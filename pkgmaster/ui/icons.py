"""Program icons, taken from installed .desktop files and the icon theme."""
from functools import lru_cache
from pathlib import Path
from PyQt6.QtGui import QIcon

FOLDERS = ("/usr/share/applications", "/var/lib/flatpak/exports/share/applications",
           str(Path.home() / ".local/share/flatpak/exports/share/applications"),
           str(Path.home() / ".local/share/applications"))
FALLBACK = {"app": "application-x-executable", "driver": "preferences-devices-tree",
            "codec": "applications-multimedia", "library": "package-x-generic"}

@lru_cache(maxsize=None)
def index(folders=FOLDERS):
    """{package-like name: icon name}"""
    result = {}
    for folder in folders:
        for path in Path(folder).glob("*.desktop"):
            try:
                lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            icon = next((l[5:] for l in lines if l.startswith("Icon=")), None)
            if icon:
                stem = path.stem.lower()
                result.setdefault(stem, icon)
                result.setdefault(stem.rsplit(".", 1)[-1], icon)
    return result

@lru_cache(maxsize=None)
def generic(category):
    return QIcon.fromTheme(FALLBACK.get(category, "package-x-generic"))

@lru_cache(maxsize=None)
def icon(name, category="app"):
    if category != "app":
        return generic(category)    # thousands of libraries: no theme lookup for each
    found = index().get(name.lower(), name)
    if found.startswith("/"):
        return QIcon(found)
    fallback = QIcon.fromTheme(FALLBACK.get(category, "package-x-generic"))
    return QIcon.fromTheme(found, fallback)

def own(name):
    """The program's real icon, or a null icon (the theme's blank page tells the user nothing)."""
    found = index().get(name.lower(), name)
    if found.startswith("/"):
        return QIcon(found) if Path(found).exists() else QIcon()
    return QIcon.fromTheme(found) if QIcon.hasThemeIcon(found) else QIcon()
