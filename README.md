# PkgMaster

Install, remove and maintain software on **Fedora KDE** (RPM, Flatpak, Snap, AppImage). UI in English and Polish.

## Install
Download the `.rpm` from [Releases](https://github.com/kostek415contact-hash/PkgMaster/releases):

    sudo dnf install ./pkgmaster-*.noarch.rpm

Start **PkgMaster** from the application menu, or run `pkgmaster` (`--list`, `--check`).

## Features
| Tab | What it does |
|---|---|
| Start | Waiting updates, disk space, restart notice, recent operations |
| Installed | All packages, drivers matched to hardware, duplicates, removal with preview |
| Download | Search dnf and Flatpak, install |
| Operations | Preview, progress, speed chart, retry, preview-only mode, snapper snapshot |
| Diagnostics | Health, boot time, report, Flatpak permissions, firmware, package rollback, snapshots |
| Maintenance | Updates, cleanup, repositories, autostart, services, disk usage |
| Settings | Program: parallel downloads, themes and own colours, language, self-update. System: KDE settings, themes and backup, automatic updates, monitor, sound, Bluetooth, network and firewall, boot menu, old kernels. Ctrl+K searches everything |
| Help (F1) | Guide and list of changes |
| Profiles | Built-in and own sets of programs and settings |
| External | GitHub install scripts (shown before running) and AppImages |
| History | Past operations with undo |

## Security
- Root actions go through `/usr/libexec/pkgmaster-helper`, which accepts a fixed set of commands. One helper process serves the
  program until it is closed or idle for 30 minutes, so the password is asked once. Settings can require it every time.
- Removals that touch system packages are blocked, also when going back in package history.
- The helper can also set the computer name, time zone and boot menu time, remove old kernels (never the running or newest one),
  roll back dnf history, manage snapper snapshots, read disk health and switch the firewall. Values are checked before use.
- External scripts are **not sandboxed**. Read them before running.
- Automatic updates are off by default and run unattended once enabled.
- Self-update installs the RPM from this repository's releases after you click and enter the password. The package is not GPG-signed.

## Development
    sudo dnf install python3-pyqt6
    python3 -m unittest discover -s tests
    python3 -m pkgmaster
    rpmbuild -bb --define "src $PWD" pkgmaster.spec

Layout: `pkgmaster/` code, `data/` helper, polkit policy and icon, `tests/`.
Release: bump the version in `pkgmaster.spec` and `pkgmaster/__init__.py`, then push a tag `vX.Y.Z`.

## Status
Beta. Not yet tested on a clean Fedora 45 installation.

## Code layout

- `pkgmaster/core/` - reading the system, parsing, commands. No Qt.
- `pkgmaster/ui/` - main window, theme, shared widgets, background tasks.
- `pkgmaster/ui/pages/` - one module per page.
- `data/` - launcher, privileged helper, polkit policy, icon.

## Po polsku
PkgMaster (w programie: PakietMistrz) instaluje, usuwa i konserwuje oprogramowanie na Fedorze KDE.
Pobierz `.rpm` z zakładki Releases i zainstaluj: `sudo dnf install ./pkgmaster-*.noarch.rpm`.
Usuwanie i instalacja zawsze pokazują najpierw podgląd. Skrypty z GitHuba przeczytaj przed uruchomieniem.

## License
GPL-3.0-or-later, see [LICENSE](LICENSE).
