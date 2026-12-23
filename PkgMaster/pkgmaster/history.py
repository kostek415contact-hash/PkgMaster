"""Operation log and duplicate detection."""
import json, os, re, time
from pathlib import Path

PATH = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "pkgmaster/history.jsonl"

def affected(preview):
    """RPM names from a dnf transaction table."""
    rows = (l.split() for l in preview.splitlines() if l.startswith(" "))
    return sorted({r[0] for r in rows if len(r) > 2 and r[1] in ("x86_64", "noarch", "i686")})

def add(entry, path=PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M"), **entry}) + "\n")

def load(path=PATH):
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    result = []
    for line in lines:
        try:
            result.append(json.loads(line))
        except ValueError:
            continue
    return result[::-1]

def inverse(entry):
    """(action, rpms, flatpaks) that undoes an entry."""
    flatpaks = [tuple(f) for f in entry["flatpaks"]]
    if entry["action"] == "install":
        return "remove", entry["rpms"], flatpaks
    return "install", entry["affected"] or entry["rpms"], flatpaks

def duplicates(packages):
    """(source, name) of apps installed both as RPM and Flatpak."""
    rpm = {p.name.lower(): p for p in packages if p.source == "rpm" and p.category == "app"}
    result = set()
    for p in packages:
        if p.source == "flatpak" and p.category == "app":
            for key in (p.name.rsplit(".", 1)[-1].lower(), p.summary.lower().replace(" ", "-")):
                if key in rpm:
                    result |= {("flatpak", p.name), ("rpm", rpm[key].name)}
    return result
