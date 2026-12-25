# PkgMaster user guide

**[Polski](../pl/PRZEWODNIK.md)** · English

## Contents
1. [Installing and first start](#installing-and-first-start)
2. [The window](#the-window)
3. [Programs](#programs)
4. [Operations and History](#operations-and-history)
5. [Maintenance](#maintenance)
6. [Diagnostics](#diagnostics)
7. [Settings](#settings)
8. [Password and safety](#password-and-safety)
9. [Where things are stored](#where-things-are-stored)
10. [Troubleshooting](#troubleshooting)

## Installing and first start
Download the `.rpm` from [Releases](https://github.com/kostek415contact-hash/PkgMaster/releases):

    sudo dnf install ./pkgmaster-*.noarch.rpm

Remove it again with `sudo dnf remove pkgmaster`.

On the first start a short assistant opens (also available later from Settings):
1. **Sources**: RPM Fusion (needed for games, NVIDIA and codecs) and Flathub.
2. **Profiles**: tick the sets you want. A file saved on an old computer can be loaded here.
3. **Settings**: running in the background and the weekly update check.

The programs you chose go to **Operations**, where you confirm them. **Skip** closes the assistant and changes nothing.

## The window
The pages are listed on the left. Buttons and switches react to the pointer and to being pressed. A short message at
the bottom says when something was saved, or why a click has to wait.

| Key | Action |
|---|---|
| Ctrl+K | Search pages, settings and installed programs |
| Ctrl+F | Search field of the current list |
| F5 | Scan the system again |
| Delete | Remove the ticked programs (Installed page) |
| Ctrl+Enter | Confirm the operation |
| Ctrl+1 … Ctrl+9 | Start, Installed, Download, Profiles, External, Maintenance, Diagnostics, Operations, History |
| F1 | Help |

## Programs

### Start
Waiting updates with **Update everything**, free disk space, kernel version, shortcuts to profiles, drivers and
cleanup, and the last operations. A banner appears when the computer should be restarted.

### Installed
Every package from dnf, Flatpak, Snap and AppImage. Categories on the left: applications, the ones you installed
yourself, Flatpak/Snap/AppImage, duplicates (the same program as RPM and as Flatpak), drivers, codecs, libraries.
The **rating** is cautious: *System* (cannot be removed), *Optional*, *Unneeded*, or not rated. Drivers show whether
matching hardware was found. Tick programs and press **Remove**. The right mouse button copies the name or looks the
program up online. **Export my programs** saves a shell script that installs them again.

### Download
Type at least two letters. Results come from dnf and Flatpak. **Install** on a card sends the program to Operations.
Click a card for its description. The right mouse button copies the terminal command.

### Profiles
Sets for games, office, media, graphics, programming, electronics and CAD, internet and tools. Well-known programs
are ticked; **add-ons** are not. Installed programs are marked and skipped. You can create your own profile, save the
current system as a profile, add or remove programs, and export or load a profile file. Changing a built-in profile
makes your own copy. Add the sources first (buttons above the cards).

### External
- **GitHub project**: paste the address. PkgMaster downloads it, shows the installation part of the README and the
  install script with a simple warning list. Running requires ticking that you read it; it runs in Konsole. Scripts
  made only for another distribution are blocked.
- **AppImage**: from the project's latest release or from a file. It is copied to `~/Applications` and added to the menu.

## Operations and History
**Operations** lists what will change: packages with old and new version, download size, disk space, security fixes
and programs left out. Press **Confirm and run**. During the work you see progress and speed; the log is under a
button.
- **Preview only** shows the plan and keeps the confirm button off.
- **Snapshot before change** needs snapper (set it up in Diagnostics → Going back).
- A failed step can be retried or skipped.
- Only one operation runs at a time.

**History** shows past installations and removals. Select one and use **Undo** to do the opposite.

## Maintenance
- **Actions**: update everything, system only, Flatpak only, clear the download cache, remove orphaned packages,
  remove unused Flatpak runtimes, weekly update check with a notification.
- **Repositories**: turn sources on and off. `fedora` and `updates` cannot be turned off.
- **Autostart**: programs that start after login. Untick to stop one, or add and remove entries.
- **Disk usage**: the largest program data folders in your home directory.
- **Services**: a short list of optional services (printing, Bluetooth, modems, network discovery, crash reports, SSH).
- **Drivers**: detected graphics card, NVIDIA driver and full media codecs from RPM Fusion. With Secure Boot on, the
  NVIDIA driver needs one manual step; the program shows the command.

## Diagnostics
- **System health**: failed services, errors since startup, temperatures, disk health (needs `smartmontools`).
- **Boot time**: what took longest.
- **Report for help**: a text to paste on a forum. User and computer names are replaced. **Read it before sending**;
  error messages may still contain private details.
- **Flatpak permissions**: take away access to files, network, devices or sound. **Defaults** restores them.
- **Firmware**: updates through `fwupd`. Do not switch the computer off while they run.
- **Going back**:
  - *Package history*: return the set of packages to the state after a chosen dnf operation, with a preview. A return
    that would remove important packages (for example a kernel) is blocked. Your files are not touched.
  - *Snapshots*: set up snapper, create, delete and schedule snapshots. **Restoring files from a snapshot is not
    built in.**

## Settings

### Program
- **General**: parallel downloads (1–20), run in the background (tray, start at login), language (after a restart),
  always ask for the password.
- **Appearance**: themes, your own colours, contrast, text size, smooth page changes.
- **Program update**: checks GitHub releases, verifies the checksum, installs and restarts.

### Computer
- **About this computer**, with a copy button.
- **Default programs**: browser, e-mail, video, music, images, PDF and others.
- **Screen and power**, **Windows and effects** (including virtual desktops), **Mouse and keyboard**,
  **Files and startup**.
- **Monitor**: resolution and refresh rate. A new mode goes back after 15 seconds unless you keep it.
- **Sound**: default output and microphone.
- **Bluetooth**: on/off, connect or disconnect paired devices. Pair new devices in KDE settings.
- **Network**: DNS server (router, Cloudflare, Google, Quad9, own) and the firewall.
- **Keyboard shortcuts**: a list; editing opens the KDE window.
- **Computer and startup**: computer name, time zone, boot menu time, old kernels (the running and the newest one stay).

### System and KDE
Basic KDE switches with backup and restore, colour and global themes, wallpaper, icons and pointer, automatic updates
(off by default; they install without asking and never reboot), and **moving to a new system**: one file with your
programs and KDE settings.

## Password and safety
Changes to the system need the administrator password. It is asked once and again after 30 minutes without
operations or after closing the program. Settings can require it every time. The window itself never runs as
administrator: a separate helper does, and it accepts only a fixed set of commands with checked values.

Changes to the boot menu, kernels, packages from history and firmware can affect whether the system starts.
Keep a copy of important files.

## Where things are stored
| What | Where |
|---|---|
| Program settings | `~/.config/pkgmaster/` |
| Your profiles | `~/.config/pkgmaster/profiles/` |
| History | `~/.local/state/pkgmaster/history.jsonl` |
| Downloaded GitHub projects | `~/.local/share/pkgmaster/sources/` |
| AppImage programs | `~/Applications/` |
| Old boot menu settings | `/etc/default/grub.pkgmaster.bak` |

## Troubleshooting
- **A button seems to do nothing**: look for the message at the bottom. Another operation may be running.
- **"Nothing found"** in Monitor, Sound, Bluetooth or Network: the matching system tool (`kscreen-doctor`, `pactl`,
  `bluetoothctl`, `nmcli`) returned nothing. Report it with the Diagnostics report.
- **Downloads time out**: use **Retry**, or lower the number of parallel downloads.
- **Games or codecs are missing**: add RPM Fusion (Profiles).
- **The program update is not offered**: the newest GitHub release has no newer `.rpm`, or there is no connection.
- **Report a problem**: [GitHub Issues](https://github.com/kostek415contact-hash/PkgMaster/issues), with the report from
  Diagnostics (read it first).

Command line: `pkgmaster --list` prints the packages, `pkgmaster --check` shows a notification when updates wait.
