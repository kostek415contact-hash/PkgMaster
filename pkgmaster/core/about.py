"""Plain-language descriptions of programs, repositories and services (English, Polish)."""
from ..i18n import LANG

def _pick(pair):
    return pair[1] if LANG == "pl" else pair[0]

# id | title | English | Polish
_PROGRAMS = """steam|Steam|Game store: buy and run games|Sklep z grami: kupujesz i grasz
gamemode|GameMode|Speeds up the computer while a game runs|Przyspiesza komputer, gdy działa gra
mangohud|MangoHud|Shows FPS and temperatures over the game|Pokazuje w grze liczbę klatek i temperatury
gamescope|Gamescope|Fixes resolution and scaling in troublesome games|Naprawia rozdzielczość i skalowanie w kłopotliwych grach
steam-devices|Steam devices|Makes gamepads work|Żeby działały pady do grania
goverlay|GOverlay|Window for setting up the FPS counter|Okienko do ustawiania licznika klatek
wine|Wine|Runs Windows programs (.exe)|Uruchamia programy z Windows (.exe)
winetricks|Winetricks|Adds Windows libraries when a game will not start|Doinstalowuje biblioteki Windows, gdy gra nie chce ruszyć
com.heroicgameslauncher.hgl|Heroic Games Launcher|Epic, GOG and Amazon games|Gry z Epic, GOG i Amazon
com.discordapp.Discord|Discord|Voice and text chat|Czat głosowy i tekstowy
net.davidotek.pupgui2|ProtonUp-Qt|Newer tools for Windows games in Steam|Nowsze narzędzia do gier z Windows w Steam
org.prismlauncher.PrismLauncher|Prism Launcher|Minecraft launcher|Launcher do Minecrafta
com.usebottles.bottles|Bottles|Installs Windows programs in separate boxes|Instaluje programy z Windows w osobnych pojemnikach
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
com.getpostman.Postman|Postman|For programmers: testing web services|Dla programistów: sprawdzanie usług sieciowych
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
io.github.flattool.Warehouse|Warehouse|Flatpak manager|Menedżer Flatpak
retroarch|RetroArch|Console emulators|Emulatory konsol
dosbox-staging|DOSBox Staging|Old DOS games|Stare gry z DOS
scummvm|ScummVM|Classic adventure games|Klasyczne gry przygodowe
supertuxkart|SuperTuxKart|Kart racing game|Wyścigi gokartów
com.vysp3r.ProtonPlus|ProtonPlus|Manages Proton and Wine builds|Zarządza wersjami Proton i Wine
com.moonlight_stream.Moonlight|Moonlight|Game streaming from another PC|Granie przez sieć z innego PC
org.DolphinEmu.dolphin-emu|Dolphin Emulator|GameCube and Wii|GameCube i Wii
net.pcsx2.PCSX2|PCSX2|PlayStation 2|PlayStation 2
keepassxc|KeePassXC|Password manager|Menedżer haseł
pdfarranger|PDF Arranger|Join and split PDF pages|Łączenie i dzielenie PDF
xournalpp|Xournal++|Notes and signing PDF|Notatki i podpisywanie PDF
calibre|Calibre|E-book library|Biblioteka e-booków
simple-scan|Document Scanner|Simple scanning|Proste skanowanie
kmail|KMail|E-mail for KDE|Poczta dla KDE
com.jgraph.drawio.desktop|draw.io|Diagrams|Diagramy i schematy blokowe
org.zotero.Zotero|Zotero|Sources and bibliography|Źródła i bibliografia
net.cozic.joplin_desktop|Joplin|Notes with sync|Notatki z synchronizacją
yt-dlp|yt-dlp|Downloads videos|Pobiera filmy z sieci
easytag|EasyTAG|Music tags|Tagi plików muzycznych
soundconverter|SoundConverter|Audio converter|Konwerter dźwięku
lmms|LMMS|Music production|Tworzenie muzyki
kamoso|Kamoso|Webcam photos|Zdjęcia z kamerki
tv.kodi.Kodi|Kodi|Home media centre|Domowe centrum multimediów
org.shotcut.Shotcut|Shotcut|Simple video editor|Prosty montaż wideo
gwenview|Gwenview|Image viewer|Przeglądarka zdjęć
kcolorchooser|KColorChooser|Colour picker|Pobieranie kolorów z ekranu
pencil2d|Pencil2D|2D animation|Animacja 2D
synfigstudio|Synfig Studio|Vector animation|Animacja wektorowa
fontforge|FontForge|Font editor|Edytor czcionek
hugin|Hugin|Panoramas|Sklejanie panoram
org.upscayl.Upscayl|Upscayl|AI image upscaling|Powiększanie zdjęć z AI
com.boxy_svg.BoxySVG|Boxy SVG|SVG editor|Edytor SVG
clang|Clang|C and C++ compiler|Kompilator C i C++
gdb|GDB|Debugger|Debugger
meson|Meson|Build system|System budowania
ninja-build|Ninja|Fast builds|Szybkie budowanie
golang|Go|Go language|Język Go
rust|Rust|Rust language|Język Rust
cargo|Cargo|Rust packages|Pakiety Rusta
distrobox|Distrobox|Other distributions in containers|Inne dystrybucje w kontenerach
neovim|Neovim|Terminal editor|Edytor w terminalu
com.vscodium.codium|VSCodium|VS Code without telemetry|VS Code bez telemetrii
io.dbeaver.DBeaverCommunity|DBeaver|Database client|Klient baz danych
com.usebruno.Bruno|Bruno|API testing|Testowanie API
io.podman_desktop.PodmanDesktop|Podman Desktop|Containers in a window|Kontenery w okienku
qelectrotech|QElectroTech|Electrical diagrams|Schematy elektryczne
librecad|LibreCAD|2D technical drawings|Rysunek techniczny 2D
fritzing|Fritzing|Breadboard and prototypes|Płytki stykowe i prototypy
pulseview|PulseView|Logic analyser|Analizator stanów logicznych
ngspice|ngspice|Circuit simulation|Symulacja układów
avrdude|AVRDUDE|Programs AVR chips|Programowanie układów AVR
avr-gcc|AVR GCC|Compiler for AVR|Kompilator dla AVR
picocom|picocom|Small serial terminal|Mały terminal szeregowy
com.bambulab.BambuStudio|Bambu Studio|3D printing slicer|Slicer do druku 3D
com.orcaslicer.OrcaSlicer|OrcaSlicer|3D printing slicer|Slicer do druku 3D
ktorrent|KTorrent|Torrents for KDE|Torrenty dla KDE
nextcloud-client|Nextcloud|File sync|Synchronizacja plików
syncthing|Syncthing|Sync between own devices|Synchronizacja między urządzeniami
wireshark|Wireshark|Network analyser|Analiza sieci
nmap|Nmap|Network scanner|Skaner sieci
tigervnc|TigerVNC|VNC remote screen|Zdalny ekran VNC
com.brave.Browser|Brave|Browser that blocks ads|Przeglądarka blokująca reklamy
com.vivaldi.Vivaldi|Vivaldi|Configurable browser|Konfigurowalna przeglądarka
org.signal.Signal|Signal|Private messenger|Prywatny komunikator
com.rustdesk.RustDesk|RustDesk|Remote help|Zdalna pomoc
mc|Midnight Commander|File manager in terminal|Menedżer plików w terminalu
tmux|tmux|Terminal sessions|Sesje terminala
inxi|inxi|Hardware information|Informacje o sprzęcie
smartmontools|smartmontools|Disk health|Stan dysków
lm_sensors|lm_sensors|Temperatures|Temperatury
testdisk|TestDisk|Recovers partitions and files|Odzyskiwanie partycji i plików
bleachbit|BleachBit|Cleans the system|Czyszczenie systemu
kdiskmark|KDiskMark|Disk speed test|Test szybkości dysku
yakuake|Yakuake|Drop-down terminal|Wysuwany terminal
krusader|Krusader|Two-panel file manager|Dwupanelowy menedżer plików
org.localsend.localsend_app|LocalSend|Send files over Wi-Fi|Wysyłanie plików przez Wi-Fi
io.missioncenter.MissionCenter|Mission Center|Resource monitor|Monitor zasobów"""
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

# "when do I need it" for the less obvious ones, shown after a click on the card
_WHEN = {
    "gamemode": ("Worth it if games stutter. Steam games use it after adding  gamemoderun %command%  to their launch options.",
                 "Przydaje się, gdy gry przycinają. W Steam dopisz w opcjach uruchamiania gry:  gamemoderun %command%"),
    "mangohud": ("Only if you want to see performance numbers. In Steam add  mangohud %command%  to the launch options.",
                 "Tylko jeśli chcesz widzieć wydajność. W Steam dopisz w opcjach uruchamiania:  mangohud %command%"),
    "goverlay": ("Needed only together with MangoHud, to set it up with the mouse.",
                 "Potrzebne tylko razem z MangoHud, żeby ustawić go myszką."),
    "gamescope": ("Most people do not need it. Try it when a game has the wrong resolution or loses the mouse.",
                  "Większości niepotrzebny. Spróbuj, gdy gra ma złą rozdzielczość albo gubi mysz."),
    "wine": ("For Windows programs outside Steam and Heroic. Those two already bring their own.",
             "Do programów z Windows poza Steam i Heroic. One mają już własne."),
    "winetricks": ("Only when a program run with Wine fails and a guide tells you to add a library.",
                   "Tylko gdy program uruchamiany przez Wine nie działa, a poradnik każe doinstalować bibliotekę."),
    "net.davidotek.pupgui2": ("When a Steam or Heroic game does not start with the built-in Proton.",
                              "Gdy gra w Steam lub Heroic nie rusza na wbudowanym Protonie."),
    "com.usebottles.bottles": ("An easier way to install a Windows program than plain Wine.",
                               "Łatwiejszy sposób na program z Windows niż samo Wine."),
    "gcc": ("Needed to build programs from source code.", "Potrzebny do budowania programów ze źródeł."),
    "make": ("Used by install guides that say to run “make”.", "Używany w poradnikach, które każą wpisać „make”."),
    "python3-pip": ("Installs Python libraries.", "Instaluje biblioteki dla Pythona."),
}

def when(name):
    return _pick(_WHEN[name]) if name in _WHEN else ""
