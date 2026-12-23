"""Updates of this program from GitHub releases."""
import hashlib, json, urllib.request
from pathlib import Path
from . import __version__

REPO = "kostek415contact-hash/PkgMaster"
PREFIX = f"https://github.com/{REPO}/releases/download/"

def number(version):
    return tuple(int(p) if p.isdigit() else 0 for p in version.lstrip("v").split("."))

def pick(release, current=__version__):
    """(version, url, digest) of a newer .rpm, or None."""
    version = release.get("tag_name", "")
    for a in release.get("assets", []):
        if a["name"].endswith(".noarch.rpm") and a["browser_download_url"].startswith(PREFIX):
            if number(version) > number(current):
                return version, a["browser_download_url"], a.get("digest") or ""
    return None

def latest():
    try:
        with urllib.request.urlopen(f"https://api.github.com/repos/{REPO}/releases/latest", timeout=20) as r:
            return pick(json.load(r))
    except (OSError, ValueError):
        return None

def download(url, digest, folder=None):
    folder = Path(folder or Path.home() / ".cache/pkgmaster")
    folder.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as r:
        data = r.read()
    if digest.startswith("sha256:") and hashlib.sha256(data).hexdigest() != digest[7:]:
        raise ValueError("checksum mismatch")
    target = folder / url.rsplit("/", 1)[-1]
    target.write_bytes(data)
    return str(target)
