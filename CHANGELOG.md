# Changelog
## 1.0.2
- A long download is visibly alive: current speed, amount downloaded, time left and the chart come from the
  network counters and move every second, also while dnf prints nothing. The counters include all traffic of
  the computer, so the amount is approximate.

## 1.0.1
- Fixed: a step started right after another root step was sent to the helper twice. The window then held back all
  output of the following step until it ended, and the repeated step ran a second time.

## 1.0.0
- Buttons show hover and press, also inside panels and on cards. A message appears when a click has to wait.
- The whole settings line flips its switch; larger check boxes; hand cursor.
- A few settings are written off the interface thread, so the window no longer pauses.
- Full documentation in English and Polish.
- Profiles use the names of Fedora 45: 7zip, HandBrake-gui, Pencil2D; FreeCAD comes from Flathub;
  arduino-builder is gone from Fedora and was removed.

## 0.23.0
- Diagnostics page, hardware and network settings, boot menu and old kernels, snapshots, dnf history rollback.
- Ctrl+K search, icons from the Flatpak and Fedora catalogues, page fade.

## 0.22.0
- System settings: default programs, power mode, screen, windows/effects, input, files, icon and pointer themes, computer info.
- Grouped sidebar, settings panels, start page tiles.

## 0.21.0
- Operations page rebuilt: rows with state and progress, statistics, log behind a button.
- Start page, old/new versions and security marks, restart notice, tray update actions.
- Self-update requires the release digest; GitHub checks that profile programs exist.

## 0.20.0
- One authorisation per program run (helper session); optional "ask every time".
- Profiles: shorter ticked base, game groups, program details, profile install skips missing RPMs.
- Operation summary, skip a failed step, notifications, update everything.
- Drivers tab (NVIDIA, codecs), moving to a new system, letter icons.

## 0.19.0

- Grafit's themes, own colours, contrast and text size.
- Settings with grouped sections, search, help marks and restore-default buttons.
- Inline questions and a first-start page instead of popup windows (file pickers stay).
- Cards on Download and Profiles.
- Add-ons (not ticked by default) in every built-in profile.
- Language choice, built-in guide and list of changes (F1).

## 0.18.0

- Code split into `core` (logic, no Qt), `ui` and `ui/pages`.
- One way of doing background work; closing the program no longer waits for dnf or the network.
- A scan requested while another one runs is no longer lost.
- A finished background scan no longer resets the ticks on the Profiles page when nothing changed.
- Repositories, services and disk usage load separately.
- Fewer commands run on the window's thread (Flatpak remotes, update check schedule, restart).

## 0.17.0

- New look matching Grafit: graphite theme, muted blue, sidebar navigation, rounded cards, on/off switches, line icons, new application icon.
- The installed list is much faster: only visible rows are drawn, search and sorting react at once.
- Scanning runs the package tools side by side.
- Settings no longer wait for KDE and systemd; applying a theme or wallpaper does not freeze the window.

## 0.16.0
- Settings split into program and system, descriptions for repositories and services
- Profiles with names and descriptions, first-start assistant, restart after self-update
## 0.15.0
- Faster start (cached list), applications/system split, many more profile programs
- Simpler External tab with README instructions, background mode, more KDE settings
## 0.14.1
- Self-update compares the version of the package; a release with a mismatched tag now fails to build
## 0.14.0
- Program icons in lists, card layout for Maintenance and Settings
- Profiles: more built-in sets, own profiles, per-program selection
## 0.13.0
- New icon, icons on tabs and buttons, light mode and accent colors, context menu, remembered window size
- KDE color schemes, global themes, wallpaper; speed chart; automatic updates; self-update from GitHub
## 0.1.0 – 0.12.0
- Package detection, install and removal, history, maintenance, profiles, external sources, tray
