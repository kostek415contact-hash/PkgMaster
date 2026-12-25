"""Program icons, taken from installed .desktop files and the icon theme."""
import glob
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
    if QIcon.hasThemeIcon(found):
        return QIcon.fromTheme(found)
    path = catalogue().get(name)
    return QIcon(path) if path else QIcon()

CATALOGUES = ("/var/lib/flatpak/appstream/*/*/active/icons/64x64", str(Path.home() / ".local/share/flatpak/appstream/*/*/active/icons/64x64"),
              "/usr/share/swcatalog/icons/*/64x64", "/usr/share/swcatalog/icons/*/128x128")

@lru_cache(maxsize=None)
def catalogue(patterns=CATALOGUES):
    """{package or Flatpak id: icon file}. Files are "<id>.png" (Flatpak) or "<package>_<component>.png" (Fedora)."""
    result = {}
    for pattern in patterns:
        for folder in glob.glob(pattern):
            for path in Path(folder).glob("*.png"):
                result.setdefault(path.stem if "flatpak" in folder else path.stem.split("_", 1)[0], str(path))
    return result
