"""Facts about the running system."""
import os, shutil
from .scanner import run

def reboot_needed(run=run, running=None):
    """True when the most recently installed kernel is not the one that is running."""
    lines = run(["rpm", "-q", "kernel-core", "--last"]).split("\n")
    newest = lines[0].split()[0].removeprefix("kernel-core-") if lines[0].startswith("kernel-core-") else ""
    return bool(newest) and newest != (running or os.uname().release)

def restart_command():
    """KDE's own restart lets programs ask to save; systemd is the fallback."""
    if shutil.which("qdbus-qt6"):
        return ["qdbus-qt6", "org.kde.Shutdown", "/Shutdown", "org.kde.Shutdown.logoutAndReboot"]
    return ["systemctl", "reboot"]

def free_space(path="/"):
    return shutil.disk_usage(path).free

def security_updates(run=run):
    """Names of packages that have a security update waiting."""
    out = run(["dnf", "check-upgrade", "--security", "-q"]).split("\nObsoleting")[0]
    return {l.split()[0].rsplit(".", 1)[0] for l in out.splitlines() if len(l.split()) == 3}
