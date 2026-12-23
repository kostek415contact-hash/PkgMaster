"""Sets of programs and KDE settings that can be applied again."""
import json, re
from . import kde

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+~-]*")
BUILTIN = {
    "p_games": {"rpms": ["steam", "gamemode", "mangohud"]},
    "p_office": {"rpms": ["libreoffice", "thunderbird"]},
    "p_media": {"rpms": ["vlc", "kdenlive", "obs-studio"]},
    "p_dev": {"rpms": ["git", "gcc", "podman"]},
}

def clean(data):
    """Drop anything in a (possibly foreign) profile file that is not a plain name."""
    data = data if isinstance(data, dict) else {}
    keys = {s[0] for s in kde.SETTINGS}
    pick = lambda k: [n for n in data.get(k) or [] if isinstance(n, str) and NAME.fullmatch(n) and not n.endswith(".rpm")]
    settings = data.get("settings") if isinstance(data.get("settings"), dict) else {}
    return {"rpms": pick("rpms"), "flatpaks": pick("flatpaks"),
            "settings": {k: bool(v) for k, v in settings.items() if k in keys}}

def current(packages):
    mine = [p for p in packages if p.mine and p.category == "app"]
    settings = {}
    if kde.available():
        for key, file, group, entry, default, on, off in kde.SETTINGS:
            settings[key] = kde.read(file, group, entry, default) != off
    return clean({"rpms": [p.name for p in mine if p.source == "rpm"],
                  "flatpaks": [p.name for p in mine if p.source == "flatpak"], "settings": settings})

def missing(profile, packages):
    have = {(p.source, p.name) for p in packages}
    return ([n for n in profile["rpms"] if ("rpm", n) not in have],
            [n for n in profile["flatpaks"] if ("flatpak", n) not in have])

def apply_settings(profile):
    if kde.available():
        for key, file, group, entry, default, on, off in kde.SETTINGS:
            if key in profile["settings"]:
                kde.write(file, group, entry, on if profile["settings"][key] else off)

def save(path, profile):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

def load(path):
    with open(path, encoding="utf-8") as f:
        return clean(json.load(f))
