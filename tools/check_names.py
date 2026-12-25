#!/usr/bin/python3
"""Do the programs in the built-in profiles exist? RPM names are asked from dnf, Flatpak ids from Flathub."""
import os, subprocess, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pkgmaster.core.profiles import BUILTIN, KINDS

def names():
    rpms, flatpaks = set(), set()
    for profile in BUILTIN.values():
        for kind in KINDS:
            (flatpaks if kind.endswith("flatpaks") else rpms).update(profile[kind])
    return sorted(rpms), sorted(flatpaks)

def missing_rpms(wanted):
    out = subprocess.run(["dnf", "repoquery", "-q", "--queryformat", "%{name}\\n", *wanted],
                         capture_output=True, text=True, check=True).stdout
    return sorted(set(wanted) - set(out.split()))

def flathub_status(app):
    try:
        with urllib.request.urlopen(f"https://flathub.org/api/v2/appstream/{app}", timeout=30):
            return 200
    except urllib.error.HTTPError as error:
        return error.code
    except OSError:
        return 0

def report(rpms, statuses):
    """(text, failed). Only a certain "not there" fails; a network problem does not."""
    gone = sorted(a for a, code in statuses.items() if code == 404)
    unknown = sorted(a for a, code in statuses.items() if code not in (200, 404))
    lines = [f"Missing RPM packages: {', '.join(rpms) or 'none'}",
             f"Missing on Flathub: {', '.join(gone) or 'none'}"]
    if unknown:
        lines.append(f"Could not check: {', '.join(unknown)}")
    return "\n".join(lines), bool(rpms or gone)

if __name__ == "__main__":
    wanted, apps = names()
    text, failed = report(missing_rpms(wanted), {a: flathub_status(a) for a in apps})
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("```\n" + text + "\n```\n")
    sys.exit(1 if failed else 0)
