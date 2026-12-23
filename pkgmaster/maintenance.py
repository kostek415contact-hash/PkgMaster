"""Repositories, autostart entries and disk usage."""
import subprocess
from pathlib import Path
from .scanner import run

CORE_REPOS = {"fedora", "updates"}

def repos(run=run):
    """[(id, name, enabled)]"""
    result = []
    for line in run(["dnf", "repo", "list", "--all"]).splitlines():
        f = line.split()
        if len(f) > 2 and f[-1] in ("enabled", "disabled"):
            result.append((f[0], " ".join(f[1:-1]), f[-1] == "enabled"))
    return result

def autostart(folder=None):
    """[(path, name, enabled)] for the user's own autostart entries."""
    folder = Path(folder or Path.home() / ".config/autostart")
    result = []
    for path in sorted(folder.glob("*.desktop")):
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        name = next((l[5:] for l in lines if l.startswith("Name=")), path.stem)
        result.append((path, name, "Hidden=true" not in lines))
    return result

def set_autostart(path, on):
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if not l.startswith("Hidden=")]
    if not on:
        lines.insert(lines.index("[Desktop Entry]") + 1, "Hidden=true")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def disk_usage(home=None, limit=30):
    """[(bytes, folder)] largest application data folders."""
    home = Path(home or Path.home())
    folders = [str(p) for base in (".var/app", ".local/share", ".cache", ".config")
               for p in (home / base).glob("*") if p.is_dir() and not p.is_symlink()]
    if not folders:
        return []
    out = subprocess.run(["du", "-sk", "--", *folders], capture_output=True, text=True).stdout
    rows = (l.split("\t", 1) for l in out.splitlines())
    return sorted(((int(r[0]) * 1024, r[1]) for r in rows if len(r) == 2), reverse=True)[:limit]

def applications(folders=None):
    """{name: desktop file} of programs that can be added to autostart."""
    home = Path.home()
    folders = folders or ("/usr/share/applications", "/var/lib/flatpak/exports/share/applications",
                          home / ".local/share/flatpak/exports/share/applications", home / ".local/share/applications")
    result = {}
    for folder in folders:
        for path in Path(folder).glob("*.desktop"):
            try:
                lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            name = next((l[5:] for l in lines if l.startswith("Name=")), None)
            if name and "NoDisplay=true" not in lines:
                result[name] = path
    return result

def background(on, folder=None):
    """Start PkgMaster hidden in the tray at login."""
    folder = Path(folder or Path.home() / ".config/autostart")
    target = folder / "pkgmaster-background.desktop"
    if not on:
        target.unlink(missing_ok=True)
        return
    folder.mkdir(parents=True, exist_ok=True)
    target.write_text("[Desktop Entry]\nType=Application\nName=PkgMaster\nIcon=pkgmaster\nExec=pkgmaster --background\n")

def add_autostart(source, folder=None):
    folder = Path(folder or Path.home() / ".config/autostart")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / Path(source).name
    target.write_bytes(Path(source).read_bytes())
    set_autostart(target, True)
