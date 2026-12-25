"""Software from outside the repositories: GitHub projects and AppImages."""
import json, re, shutil, subprocess, urllib.request
from pathlib import Path

REPO = re.compile(r"(?:https://)?github\.com/([A-Za-z0-9][\w.-]*)/([A-Za-z0-9][\w.-]*?)(?:\.git)?(?:[/#?].*)?")
SCRIPTS = ("install.sh", "setup.sh", "scripts/install.sh", "scripts/setup.sh")
FINDINGS = (("f_sudo", r"\bsudo\b|\bpkexec\b"), ("f_pacman", r"\bpacman\b"), ("f_apt", r"\bapt(-get)?\s+(install|update)"),
            ("f_dnf", r"\bdnf\b"), ("f_pipe", r"(curl|wget)[^\n|]*\|\s*(sudo\s+)?(ba)?sh\b"), ("f_delete", r"\brm\s+-\w*r"))

def parse_repo(url):
    m = REPO.fullmatch(url.strip())
    return (m[1], m[2]) if m else None

def analyze(script):
    """(finding keys, blocked). Blocked: made for another distribution."""
    found = [key for key, pattern in FINDINGS if re.search(pattern, script)]
    return found, bool({"f_pacman", "f_apt"} & set(found)) and "f_dnf" not in found

def releases(owner, repo):
    """[(file name, url)] AppImages of the latest release."""
    try:
        with urllib.request.urlopen(f"https://api.github.com/repos/{owner}/{repo}/releases/latest", timeout=30) as r:
            assets = json.load(r).get("assets", [])
    except (OSError, ValueError):
        return []
    return [(a["name"], a["browser_download_url"]) for a in assets
            if a["name"].lower().endswith(".appimage") and "aarch64" not in a["name"] and "arm64" not in a["name"]]

def clone(owner, repo, base=None):
    """Download the project (runs nothing). Returns (folder, script path or None)."""
    base = Path(base or Path.home() / ".local/share/pkgmaster/sources")
    folder = base / f"{owner}__{repo}"
    shutil.rmtree(folder, ignore_errors=True)
    base.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "--depth", "1", "--", f"https://github.com/{owner}/{repo}.git", str(folder)],
                   check=True, capture_output=True, timeout=600)
    script = next((folder / s for s in SCRIPTS if (folder / s).is_file() and not (folder / s).is_symlink()), None)
    return folder, script

def install_appimage(source, name=None, home=None):
    """Copy (or download an https URL) into ~/Applications and add a menu entry."""
    home = Path(home or Path.home())
    name = re.sub(r"[^\w.+-]", "_", name or Path(source).name).lstrip(".")
    target = home / "Applications" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(name + ".part")
    if str(source).startswith("https://"):
        with urllib.request.urlopen(source, timeout=60) as response, part.open("wb") as out:
            shutil.copyfileobj(response, out)
    else:
        shutil.copyfile(source, part)
    part.chmod(0o755)
    part.replace(target)
    title = re.sub(r"(?i)\.appimage$", "", name)
    menu = home / ".local/share/applications"
    menu.mkdir(parents=True, exist_ok=True)
    (menu / f"appimage-{title}.desktop").write_text(
        f'[Desktop Entry]\nType=Application\nName={title}\nExec="{target}"\nCategories=Utility;\n', encoding="utf-8")
    return target

def instructions(folder):
    """Installation-related sections of the README, or all of it when there are none."""
    path = next((p for p in sorted(Path(folder).glob("*")) if p.name.lower() == "readme.md" and not p.is_symlink()), None)
    if not path:
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")[:200_000]
    parts = re.split(r"(?m)^(?=#{1,3} )", text)
    wanted = [p for p in parts if re.match(r"#+ .*(instal|usage|require|getting started|quick start|wymag|uruch)", p, re.I)]
    return "".join(wanted) or text
