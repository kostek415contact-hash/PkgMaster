Name:           pkgmaster
Version:        0.23.0
Release:        1
Summary:        Package manager helper for Fedora KDE
License:        GPL-3.0-or-later
URL:            https://github.com/kostek415contact-hash/PkgMaster
BuildArch:      noarch
Requires:       python3 >= 3.11
Requires:       python3-pyqt6
Requires:       polkit
Requires:       libnotify
Requires:       git-core
Recommends:     smartmontools
Recommends:     fwupd

%description
Lists RPM, Flatpak, Snap and AppImage software. Installs and removes after confirmation.

%install
(cd %{src} && find pkgmaster -name '*.py' -exec install -Dm644 {} %{buildroot}/usr/share/pkgmaster/{} \;)
install -Dm755 %{src}/data/pkgmaster.sh %{buildroot}/usr/bin/pkgmaster
install -Dm644 %{src}/data/pkgmaster.desktop %{buildroot}/usr/share/applications/pkgmaster.desktop
install -Dm644 %{src}/data/pkgmaster.svg %{buildroot}/usr/share/icons/hicolor/scalable/apps/pkgmaster.svg

install -Dm755 %{src}/data/pkgmaster-helper %{buildroot}/usr/libexec/pkgmaster-helper
install -Dm644 %{src}/data/io.github.pkgmaster.policy %{buildroot}/usr/share/polkit-1/actions/io.github.pkgmaster.policy

%files
/usr/libexec/pkgmaster-helper
/usr/share/polkit-1/actions/io.github.pkgmaster.policy
/usr/bin/pkgmaster
/usr/share/pkgmaster
/usr/share/applications/pkgmaster.desktop
/usr/share/icons/hicolor/scalable/apps/pkgmaster.svg
