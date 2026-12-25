"""The program's own settings."""
from PyQt6.QtCore import QSettings

def settings():
    return QSettings("pkgmaster", "pkgmaster")

def jobs():
    """How many downloads dnf runs at once."""
    return max(1, min(20, settings().value("jobs", 5, type=int)))
