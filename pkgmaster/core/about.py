"""Plain-language descriptions of programs, repositories and services (English, Polish)."""
from ..i18n import LANG

def _pick(pair):
    return pair[1] if LANG == "pl" else pair[0]

# id | title | English | Polish
_PROGRAMS = """steam|Steam|Game store and library|Sklep i biblioteka gier
gamemode|GameMode|Performance mode while gaming|Tryb wydajności w grach
mangohud|MangoHud|FPS overlay|Licznik FPS na ekranie
gamescope|Gamescope|Game window compositor|Osobne okno i skalowanie gier
steam-devices|Steam devices|Controller support|Obsługa padów
goverlay|GOverlay|MangoHud settings|Ustawienia MangoHud
wine|Wine|Runs Windows programs|Uruchamia programy z Windows
winetricks|Winetricks|Wine add-ons|Dodatki do Wine
com.heroicgameslauncher.hgl|Heroic Games Launcher|Epic, GOG and Amazon games|Gry z Epic, GOG i Amazon
com.discordapp.Discord|Discord|Voice and text chat|Czat głosowy i tekstowy
net.davidotek.pupgui2|ProtonUp-Qt|Installs Proton versions|Instaluje wersje Proton
org.prismlauncher.PrismLauncher|Prism Launcher|Minecraft launcher|Launcher do Minecrafta
com.usebottles.bottles|Bottles|Windows apps in containers|Programy z Windows w butelkach
libreoffice|LibreOffice|Office suite|Pakiet biurowy
thunderbird|Thunderbird|E-mail|Poczta
okular|Okular|PDF and document viewer|Przeglądarka PDF
kcalc|KCalc|Calculator|Kalkulator
kate|Kate|Text editor|Edytor tekstu
skanpage|Skanpage|Scanning|Skanowanie
kolourpaint|KolourPaint|Simple drawing|Proste rysowanie
korganizer|KOrganizer|Calendar|Kalendarz
md.obsidian.Obsidian|Obsidian|Notes|Notatki
org.onlyoffice.desktopeditors|ONLYOFFICE|Office, MS compatible|Biuro zgodne z MS Office
vlc|VLC|Media player|Odtwarzacz multimediów
mpv|mpv|Lightweight player|Lekki odtwarzacz
kdenlive|Kdenlive|Video editor|Montaż wideo
obs-studio|OBS Studio|Recording and streaming|Nagrywanie i transmisje
audacity|Audacity|Audio editor|Edytor dźwięku
handbrake-gui|HandBrake|Video converter|Konwerter wideo
haruna|Haruna|Video player|Odtwarzacz wideo
elisa-player|Elisa|Music player|Odtwarzacz muzyki
k3b|K3b|Disc burning|Nagrywanie płyt
com.spotify.Client|Spotify|Music streaming|Muzyka online
gimp|GIMP|Photo editing|Obróbka zdjęć
inkscape|Inkscape|Vector graphics|Grafika wektorowa
krita|Krita|Digital painting|Malowanie cyfrowe
blender|Blender|3D modelling|Modelowanie 3D
darktable|darktable|RAW photos|Wywoływanie zdjęć RAW
digikam|digiKam|Photo collection|Katalog zdjęć
scribus|Scribus|Page layout|Skład publikacji
rawtherapee|RawTherapee|RAW converter|Konwerter RAW
git|Git|Version control|Kontrola wersji
gcc|GCC|C compiler|Kompilator C
gcc-c++|G++|C++ compiler|Kompilator C++
make|Make|Build tool|Narzędzie budowania
cmake|CMake|Build configuration|Konfiguracja budowania
podman|Podman|Containers|Kontenery
python3-pip|pip|Python packages|Pakiety Pythona
nodejs|Node.js|JavaScript runtime|Środowisko JavaScript
kdevelop|KDevelop|Code editor|Środowisko programistyczne
com.visualstudio.code|VS Code|Code editor|Edytor kodu
com.getpostman.Postman|Postman|API testing|Testowanie API
kicad|KiCad|Schematics and PCB|Schematy i płytki PCB
freecad|FreeCAD|3D CAD|Projektowanie 3D
openscad|OpenSCAD|CAD from code|CAD z kodu
arduino-builder|Arduino builder|Builds Arduino sketches|Kompilacja szkiców Arduino
esptool|esptool|Flashes ESP chips|Wgrywanie na ESP
minicom|minicom|Serial terminal|Terminal portu szeregowego
cc.arduino.IDE2|Arduino IDE|Arduino programming|Programowanie Arduino
com.ultimaker.cura|Cura|3D printing slicer|Slicer do druku 3D
com.prusa3d.PrusaSlicer|PrusaSlicer|3D printing slicer|Slicer do druku 3D
firefox|Firefox|Web browser|Przeglądarka
chromium|Chromium|Web browser|Przeglądarka
qbittorrent|qBittorrent|Torrents|Torrenty
filezilla|FileZilla|FTP transfers|Przesyłanie FTP
remmina|Remmina|Remote desktop|Zdalny pulpit
krdc|KRDC|Remote desktop for KDE|Zdalny pulpit KDE
kdeconnectd|KDE Connect|Phone integration|Łączność z telefonem
com.google.Chrome|Google Chrome|Web browser|Przeglądarka
org.telegram.desktop|Telegram|Messenger|Komunikator
com.slack.Slack|Slack|Team chat|Czat zespołowy
us.zoom.Zoom|Zoom|Video meetings|Wideospotkania
htop|htop|Process monitor|Monitor procesów
btop|btop|System monitor|Monitor systemu
fastfetch|fastfetch|System information|Informacje o systemie
gparted|GParted|Disk partitions|Partycje dysków
filelight|Filelight|Disk usage map|Mapa zajętości dysku
ark|Ark|Archives|Archiwa
p7zip|7-Zip|Compression|Kompresja
timeshift|Timeshift|System snapshots|Migawki systemu
kde-partitionmanager|KDE Partition Manager|Disk partitions|Partycje dysków
com.github.tchx84.Flatseal|Flatseal|Flatpak permissions|Uprawnienia Flatpak
it.mijorus.gearlever|Gear Lever|AppImage manager|Menedżer AppImage
io.github.flattool.Warehouse|Warehouse|Flatpak manager|Menedżer Flatpak"""
PROGRAMS = {r[0]: (r[1], (r[2], r[3])) for r in (l.split("|") for l in _PROGRAMS.splitlines())}

def program(name):
    """(title, description)"""
    title, pair = PROGRAMS.get(name, (name, ("", "")))
    return title, _pick(pair)

REPOS = (("-debuginfo", ("Debug symbols, only for developers", "Symbole do debugowania, tylko dla programistów")),
    ("-source", ("Source packages", "Pakiety źródłowe")),
    ("testing", ("Test versions, may be unstable", "Wersje testowe, mogą być niestabilne")),
    ("fedora-cisco", ("H.264 video codec from Cisco", "Kodek wideo H.264 od Cisco")),
    ("rpmfusion-nonfree", ("Closed software: NVIDIA drivers, Steam", "Zamknięte oprogramowanie: sterowniki NVIDIA, Steam")),
    ("rpmfusion-free", ("Extra codecs and open programs", "Dodatkowe kodeki i otwarte programy")),
    ("nvidia-container", ("Using the GPU inside containers", "Karta graficzna w kontenerach")),
    ("cuda", ("NVIDIA CUDA for computing", "NVIDIA CUDA do obliczeń")),
    ("copr:", ("Unofficial community repository", "Nieoficjalne repozytorium społeczności")),
    ("google-chrome", ("Google Chrome browser", "Przeglądarka Google Chrome")),
    ("code", ("Visual Studio Code from Microsoft", "Visual Studio Code od Microsoftu")),
    ("eim", ("Espressif tools for ESP chips", "Narzędzia Espressif do układów ESP")),
    ("updates", ("Updates of Fedora packages", "Aktualizacje pakietów Fedory")),
    ("fedora", ("Main Fedora repository", "Główne repozytorium Fedory")))

def repo(name):
    for part, pair in REPOS:
        if part in name:
            return _pick(pair)
    return _pick(("Added by you or a program", "Dodane przez Ciebie lub jakiś program"))

SERVICES = {"cups": ("Needed to print. Off: printers stop working.", "Potrzebne do drukowania. Po wyłączeniu drukarki nie działają."),
    "bluetooth": ("Headphones, mice, pads. Off: no Bluetooth.", "Słuchawki, myszki, pady. Po wyłączeniu brak Bluetooth."),
    "ModemManager": ("LTE/GSM modems. Safe to turn off without one.", "Modemy LTE/GSM. Bez modemu można wyłączyć."),
    "avahi-daemon": ("Finds network printers and devices.", "Znajduje drukarki i urządzenia w sieci."),
    "abrtd": ("Collects program crash reports.", "Zbiera raporty o awariach programów."),
    "sshd": ("Lets others log in over the network. Keep off if unused.", "Pozwala logować się przez sieć. Nieużywane lepiej wyłączyć.")}

def service(name):
    return _pick(SERVICES.get(name, ("", "")))
