"""Guide and list of changes shown inside the program: (English, Polish) pairs."""

GUIDE = (
    (("First steps", "Pierwsze kroki"), (
        ("On a fresh system open <b>Profiles</b>, add RPM Fusion and Flathub, then pick a set.",
         "Na świeżym systemie otwórz <b>Profile</b>, dodaj RPM Fusion i Flathub, potem wybierz zestaw."),
        ("<b>Add-ons</b> in a profile are not ticked. Tick the ones you want.",
         "<b>Dodatki</b> w profilu nie są zaznaczone. Zaznacz te, które chcesz."))),
    (("Removing", "Usuwanie"), (
        ("Tick programs on <b>Installed</b> and press <b>Remove</b>. Nothing happens before you confirm on <b>Operations</b>.",
         "Zaznacz programy w <b>Zainstalowanych</b> i kliknij <b>Usuń</b>. Nic się nie dzieje, dopóki nie potwierdzisz w <b>Operacjach</b>."),
        ("System packages cannot be ticked, and a removal that would take them along is blocked.",
         "Pakietów systemowych nie da się zaznaczyć, a usuwanie, które pociągnęłoby je za sobą, jest blokowane."))),
    (("Installing", "Instalowanie"), (
        ("<b>Download</b> searches dnf and Flatpak. <b>External</b> takes a GitHub address or an AppImage file.",
         "<b>Do pobrania</b> przeszukuje dnf i Flatpak. <b>Zewnętrzne</b> przyjmuje adres z GitHuba lub plik AppImage."),)),
    (("Keyboard", "Klawiatura"), (
        ("Ctrl+F search · F5 rescan · Delete remove ticked · Ctrl+Enter confirm · Ctrl+1…9 pages · F1 help",
         "Ctrl+F szukaj · F5 skanuj ponownie · Delete usuń zaznaczone · Ctrl+Enter potwierdź · Ctrl+1…9 zakładki · F1 pomoc"),)),
    (("Documentation", "Dokumentacja"), (
        ("The full guide: <a href=\"https://github.com/kostek415contact-hash/PkgMaster/blob/main/docs/en/GUIDE.md\">on GitHub</a>.",
         "Pełna instrukcja: <a href=\"https://github.com/kostek415contact-hash/PkgMaster/blob/main/docs/pl/PRZEWODNIK.md\">na GitHubie</a>."),)),
)

NEWS = (
    ("1.0.2", (
        ("A long download now shows its speed, the amount fetched and a moving chart, also between log lines.",
         "Przy długim pobieraniu widać prędkość, pobraną ilość i ruchomy wykres, także gdy dziennik milczy."),
    )),
    ("1.0.1", (
        ("Fixed: in operations with several steps the window stopped showing progress, and a root step could run twice.",
         "Naprawione: w operacjach z kilkoma krokami okno przestawało pokazywać postęp, a krok administratora mógł wykonać się dwa razy."),
    )),
    ("1.0.0", (
        ("Buttons show when the pointer is over them and when pressed. A message says why a click has to wait.",
         "Przyciski pokazują najechanie i wciśnięcie. Komunikat mówi, dlaczego kliknięcie musi poczekać."),
        ("The whole settings line flips its switch; larger check boxes.", "Cała linia ustawienia przełącza przełącznik; większe pola wyboru."),
        ("Full documentation in English and Polish on GitHub.", "Pełna dokumentacja po polsku i angielsku na GitHubie."),
    )),
    ("0.23.0", (
        ("Diagnostics page: health, boot time, report for help, Flatpak permissions, firmware, going back.",
         "Strona Diagnostyka: stan systemu, czas startu, raport do pomocy, uprawnienia Flatpaków, firmware, cofanie zmian."),
        ("Settings: monitor, sound, Bluetooth, network and firewall, shortcuts, desktops, computer name, time zone, boot menu, old kernels.",
         "Ustawienia: monitor, dźwięk, Bluetooth, sieć i zapora, skróty, pulpity, nazwa komputera, strefa czasowa, menu startowe, stare jądra."),
        ("Ctrl+K searches everything. Icons before installing. Smooth page changes.",
         "Ctrl+K szuka wszędzie. Ikony przed instalacją. Płynne przejścia."),
    )),
    ("0.22.0", (
        ("Many more system settings: default programs, power, screen lock, windows, effects, input, files, icons.",
         "Dużo więcej ustawień systemu: domyślne programy, zasilanie, blokada ekranu, okna, efekty, mysz, pliki, ikony."),
        ("A section about this computer.", "Sekcja „O komputerze”."),
        ("Grouped menu, settings in panels, tiles on the start page.", "Pogrupowane menu, ustawienia w panelach, kafelki na stronie Start."),
    )),
    ("0.21.0", (
        ("New look of the operations page: a list with progress instead of a console. The log is under a button.",
         "Nowy wygląd operacji: lista z postępem zamiast konsoli. Dziennik jest pod przyciskiem."),
        ("Start page: waiting updates, disk space and recent operations.", "Strona Start: czekające aktualizacje, miejsce na dysku i ostatnie operacje."),
        ("Old and new versions before an update; security fixes are marked.", "Przed aktualizacją stara i nowa wersja; poprawki bezpieczeństwa są oznaczone."),
        ("A restart notice, and updates from the tray menu.", "Informacja o potrzebie restartu i aktualizacje z menu w zasobniku."),
        ("Self-update now requires a matching checksum.", "Samoaktualizacja wymaga teraz zgodnej sumy kontrolnej."),
    )),
    ("0.20.0", (
        ("The password is asked once, not at every operation.", "Hasło podajesz raz, nie przy każdej operacji."),
        ("Profiles: only well-known programs are ticked; groups and a description after clicking a card.",
         "Profile: zaznaczone tylko znane programy; grupy i opis po kliknięciu karty."),
        ("Before installing: download size, disk space and programs left out. A failed step can be skipped.",
         "Przed instalacją: rozmiar pobierania, miejsce na dysku i pominięte programy. Nieudany krok można pominąć."),
        ("Drivers tab (NVIDIA, codecs), update everything, notifications, moving to a new system.",
         "Zakładka Sterowniki (NVIDIA, kodeki), aktualizacja wszystkiego, powiadomienia, przenoszenie na nowy system."),
        ("Icons: a letter instead of a blank page for programs not installed yet.",
         "Ikony: literka zamiast pustej kartki przy programach jeszcze niezainstalowanych."),
    )),
    ("0.19.0", (("Themes, own colours, contrast and text size", "Motywy, własne kolory, kontrast i wielkość liter"),
                ("Settings with a section list and search", "Ustawienia z listą sekcji i wyszukiwarką"),
                ("No more popup windows", "Koniec z wyskakującymi okienkami"),
                ("Cards in Download and Profiles", "Karty w „Do pobrania” i Profilach"),
                ("Many add-ons in every profile", "Dużo dodatków w każdym profilu"),
                ("Language choice, guide and this list", "Wybór języka, instrukcja i ta lista"))),
    ("0.18.0", (("Code reorganised, fewer pauses", "Uporządkowany kod, mniej przycięć"),)),
    ("0.17.0", (("Look of Grafit and a much faster package list", "Wygląd Grafita i dużo szybsza lista pakietów"),)),
)
