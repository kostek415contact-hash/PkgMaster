# PkgMaster

**[Polski](README.pl.md)** · English

Install, remove and maintain software on **Fedora KDE** (RPM, Flatpak, Snap, AppImage). The interface is in English
and Polish; in Polish the program is called **PakietMistrz**.

## Install
Download the `.rpm` from [Releases](https://github.com/kostek415contact-hash/PkgMaster/releases) and run:

    sudo dnf install ./pkgmaster-*.noarch.rpm

Start it from the application menu, or run `pkgmaster`. Later versions can be installed from inside the program:
**Settings → Program update**.

## Documentation
- [User guide](docs/en/GUIDE.md): every page and setting, safety, troubleshooting
- [Development](docs/en/DEVELOPMENT.md): code layout, tests, building, releasing
- [List of changes](CHANGELOG.md)

## What it does
| Page | |
|---|---|
| Start | Waiting updates, disk space, restart notice, recent operations |
| Installed | All packages, drivers matched to hardware, duplicates, removal with preview |
| Download | Search dnf and Flatpak, install |
| Profiles | Built-in and your own sets of programs |
| External | Projects from GitHub (the script is shown before it runs) and AppImage files |
| Maintenance | Updates, cleanup, repositories, autostart, services, disk usage, drivers and codecs |
| Diagnostics | Health, boot time, help report, Flatpak permissions, firmware, going back |
| Operations | Preview, confirmation, progress and log |
| History | Past operations with undo |
| Settings | The program itself, and the computer: KDE, monitor, sound, Bluetooth, network and more |

## Safety in short
- Installing and removing shows the list of changes first. Nothing happens until you confirm.
- Removals that would take system packages with them are blocked.
- Root actions go through one helper that accepts a fixed set of commands.
- Scripts from GitHub are **not sandboxed**. Read them before running.

## License
GPL-3.0-or-later
