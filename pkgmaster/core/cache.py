"""Last scan, shown instantly at start while a new one runs in the background."""
import json
from dataclasses import asdict
from pathlib import Path
from .scanner import Package

PATH = Path.home() / ".cache/pkgmaster/scan.json"

def save(packages, path=PATH):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([asdict(p) for p in packages]), encoding="utf-8")
    except OSError:
        pass

def load(path=PATH):
    try:
        return [Package(**p) for p in json.loads(path.read_text(encoding="utf-8"))]
    except (OSError, ValueError, TypeError):
        return []
