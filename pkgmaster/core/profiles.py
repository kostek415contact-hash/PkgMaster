"""Sets of programs and KDE settings that can be applied again."""
import json, re
from pathlib import Path
from . import kde

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+~-]*")
BUILTIN = {
    "p_games": {"rpms": 'steam gamemode mangohud gamescope steam-devices goverlay wine winetricks'.split(), "flatpaks": 'com.heroicgameslauncher.hgl com.discordapp.Discord net.davidotek.pupgui2 org.prismlauncher.PrismLauncher com.usebottles.bottles'.split()},
    "p_office": {"rpms": 'libreoffice thunderbird okular kcalc kate skanpage kolourpaint korganizer'.split(), "flatpaks": 'md.obsidian.Obsidian org.onlyoffice.desktopeditors'.split()},
    "p_media": {"rpms": 'vlc mpv kdenlive obs-studio audacity handbrake-gui haruna elisa-player k3b'.split(), "flatpaks": 'com.spotify.Client'.split()},
    "p_graphics": {"rpms": 'gimp inkscape krita blender darktable digikam scribus rawtherapee'.split(), "flatpaks": ''.split()},
    "p_dev": {"rpms": 'git gcc gcc-c++ make cmake podman python3-pip nodejs kdevelop'.split(), "flatpaks": 'com.visualstudio.code com.getpostman.Postman'.split()},
    "p_cad": {"rpms": 'kicad freecad openscad arduino-builder esptool minicom'.split(), "flatpaks": 'cc.arduino.IDE2 com.ultimaker.cura com.prusa3d.PrusaSlicer'.split()},
    "p_net": {"rpms": 'firefox chromium qbittorrent filezilla remmina krdc kdeconnectd'.split(), "flatpaks": 'com.google.Chrome org.telegram.desktop com.slack.Slack us.zoom.Zoom'.split()},
    "p_tools": {"rpms": 'htop btop fastfetch gparted filelight ark p7zip timeshift kde-partitionmanager'.split(), "flatpaks": 'com.github.tchx84.Flatseal it.mijorus.gearlever io.github.flattool.Warehouse'.split()},
}
# ticked by default: the profile above; offered but not ticked: these add-ons
EXTRAS = {
    "p_games": ('retroarch dosbox-staging scummvm supertuxkart'.split(), 'com.vysp3r.ProtonPlus com.moonlight_stream.Moonlight org.DolphinEmu.dolphin-emu net.pcsx2.PCSX2'.split()),
    "p_office": ('keepassxc pdfarranger xournalpp calibre simple-scan kmail'.split(), 'com.jgraph.drawio.desktop org.zotero.Zotero net.cozic.joplin_desktop'.split()),
    "p_media": ('yt-dlp easytag soundconverter lmms kamoso'.split(), 'tv.kodi.Kodi org.shotcut.Shotcut'.split()),
    "p_graphics": ('gwenview kcolorchooser pencil2d synfigstudio fontforge hugin'.split(), 'org.upscayl.Upscayl com.boxy_svg.BoxySVG'.split()),
    "p_dev": ('clang gdb meson ninja-build golang rust cargo distrobox neovim'.split(), 'com.vscodium.codium io.dbeaver.DBeaverCommunity com.usebruno.Bruno io.podman_desktop.PodmanDesktop'.split()),
    "p_cad": ('qelectrotech librecad fritzing pulseview ngspice avrdude avr-gcc picocom'.split(), 'com.bambulab.BambuStudio com.orcaslicer.OrcaSlicer'.split()),
    "p_net": ('ktorrent nextcloud-client syncthing wireshark nmap tigervnc'.split(), 'com.brave.Browser com.vivaldi.Vivaldi org.signal.Signal com.rustdesk.RustDesk'.split()),
    "p_tools": ('mc tmux inxi smartmontools lm_sensors testdisk bleachbit kdiskmark yakuake krusader'.split(), 'org.localsend.localsend_app io.missioncenter.MissionCenter'.split()),
}
for _key, (_rpms, _flatpaks) in EXTRAS.items():
    BUILTIN[_key].update(extra_rpms=_rpms, extra_flatpaks=_flatpaks)
KINDS = ("rpms", "flatpaks", "extra_rpms", "extra_flatpaks")
FOLDER = Path.home() / ".config/pkgmaster/profiles"

def own(folder=FOLDER):
    """{name: profile} saved by the user."""
    result = {}
    for path in sorted(Path(folder).glob("*.json")):
        try:
            result[path.stem] = load(path)
        except (OSError, ValueError):
            continue
    return result

def safe_name(name):
    return re.sub(r"[^\w +-]", "_", name).strip()[:60]

def store(name, profile, folder=FOLDER):
    Path(folder).mkdir(parents=True, exist_ok=True)
    save(Path(folder) / f"{safe_name(name)}.json", clean(profile))

def clean(data):
    """Drop anything in a (possibly foreign) profile file that is not a plain name."""
    data = data if isinstance(data, dict) else {}
    keys = {s[0] for s in kde.SETTINGS}
    pick = lambda k: [n for n in data.get(k) or [] if isinstance(n, str) and NAME.fullmatch(n) and not n.endswith(".rpm")]
    settings = data.get("settings") if isinstance(data.get("settings"), dict) else {}
    result = {kind: pick(kind) for kind in KINDS}
    for kind in ("rpms", "flatpaks"):
        result["extra_" + kind] = [n for n in result["extra_" + kind] if n not in result[kind]]
    return {**result, "settings": {k: bool(v) for k, v in settings.items() if k in keys}}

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
