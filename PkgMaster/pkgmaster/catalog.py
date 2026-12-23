"""Search available software and export the installed list. Changes nothing."""
import re, shlex, subprocess

def query(cmd):
    """stdout, or None when the tool is missing or fails."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None

def search(text, query=query):
    """([(name, source, size in bytes, origin, summary)], [sources that failed])"""
    term = re.sub(r"[^\w.+ -]", "", text).strip().lstrip("-")
    found, failed = [], []
    if len(term) < 2:
        return found, failed
    out = query(["dnf", "repoquery", "--available", "--latest-limit=1", "--qf",
                 "%{name}\t%{downloadsize}\t%{repoid}\t%{summary}\n", f"*{term}*"])
    if out is None:
        failed.append("rpm")
    else:
        rows = (l.split("\t", 3) for l in out.splitlines())
        found += list({f[0]: (f[0], "rpm", int(f[1] or 0), f[2], f[3]) for f in rows if len(f) == 4}.values())
    out = query(["flatpak", "search", "--columns=application,remotes,name,description", term])
    if out is None:
        failed.append("flatpak")
    else:
        rows = (l.split("\t", 3) for l in out.splitlines())
        found += [(f[0], "flatpak", 0, f[1], f"{f[2]}: {f[3]}") for f in rows if len(f) == 4]
    exact = term.lower()
    return sorted(found, key=lambda r: (r[0].lower() != exact, r[0].lower())), failed

def install_command(name, source, origin):
    if source == "flatpak":
        return shlex.join(["flatpak", "install", origin.split(",")[0], name])
    return shlex.join(["sudo", "dnf", "install", name])

def export_script(packages):
    rpms = sorted(p.name for p in packages if p.source == "rpm" and p.mine)
    lines = ["#!/bin/sh", "# Exported by pkgmaster. Read before running."]
    if rpms:
        lines.append(shlex.join(["sudo", "dnf", "install", *rpms]))
    for p in packages:
        if p.source == "flatpak" and p.category == "app":
            lines.append(shlex.join(["flatpak", "install", "flathub", p.name]))
        elif p.source in ("snap", "appimage"):
            lines.append(f"# {p.source}: {p.name!r} (install by hand)")
    return "\n".join(lines) + "\n"
