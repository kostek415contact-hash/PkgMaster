# PkgMaster development

**[Polski](../pl/ROZWOJ.md)** · English

## Requirements
Fedora, `python3` (3.11 or newer), `python3-pyqt6`, `git`; `rpm-build` to build the package.

    git clone https://github.com/kostek415contact-hash/PkgMaster.git
    cd PkgMaster
    python3 -m pkgmaster                # run from the source tree

Root actions need the installed helper (`/usr/libexec/pkgmaster-helper`), so install the RPM to try them.

## Layout
| Path | Content |
|---|---|
| `pkgmaster/core/` | Logic. Never imports Qt (a test enforces it). Commands are run through functions that tests replace. |
| `pkgmaster/ui/` | Window, shared widgets, theme, background work (`tasks`), root requests (`root`), messages (`toast`) |
| `pkgmaster/ui/pages/` | One module per page or group of settings |
| `pkgmaster/i18n.py` | All texts, `EN` and `PL` |
| `data/pkgmaster-helper` | The only code that runs as root |
| `tests/`, `tools/` | Unit tests; a check that package names in profiles still exist |

## Rules
- **The helper accepts a fixed list.** A new root action is a new branch in `build()` or `execute()` with strict
  checking of every value, plus a test that bad input is refused.
- **Nothing slow on the interface thread.** Use `tasks.run(work, then, failed)`.
- **Every click answers**: a pressed look, a changed state, or `toast.show()`.
- **Texts** go through `tr(key)`. Add both languages and check that the key is not taken.
- **Colours** are written in the graphite theme; `theme.c()` derives the others.

## Tests

    QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests

## Building

    rpmbuild -bb --define "_topdir $PWD/rb" --define "src $PWD" pkgmaster.spec

## Releasing
1. Set the version in `pkgmaster/__init__.py` and `pkgmaster.spec`.
2. Add it to `CHANGELOG.md` and at the top of `NEWS` in `pkgmaster/core/news.py`.
3. Commit, push, then `git tag vX.Y.Z && git push origin vX.Y.Z`.

GitHub Actions runs the tests in a Fedora container, builds the RPM and, for a tag matching the version, creates the
release. The program's self-update installs from there. A separate job, `names`, checks that the programs listed in
the profiles exist; it does not block a release.
