import locale, os
EN = {'pick_one': 'Select a program to see its details.', 'g_system': 'System and KDE', 'h_program': 'These settings change only PkgMaster.', 'h_system': 'These settings change your computer and KDE desktop.', 'w_again': 'Run the first-start assistant', 'wizard': 'First start', 'w_sources': 'Step 1: software sources', 'w_sources_hint': 'Extra places programs come from. Greyed out means already added.', 'w_profiles': 'Step 2: what do you need?', 'w_profiles_hint': 'Tick any sets. Only missing programs are installed. You can skip this.', 'w_settings': 'Step 3: how PkgMaster works', 'w_settings_hint': 'After Finish the Operations tab shows the commands and starts after your confirmation.', 'description': 'Description', 'p_all': 'Select all', 'p_none': 'Select none', 
      'sec_apps': 'Applications', 'sec_system': 'System', 'flatpak': 'Flatpak, Snap, AppImage', 'k_night': 'Night light', 'k_logout': 'Ask before logging out', 'k_session': 'Restore programs after login', 'repo_all': 'Show debug, source and testing repositories', 's_cups': 'Printing', 's_bluetooth': 'Bluetooth', 's_ModemManager': 'Mobile modems', 's_avahi-daemon': 'Finding devices on the network', 's_abrtd': 'Crash reports', 's_sshd': 'Remote login (SSH)', 'x_title': 'Install from GitHub or an AppImage file', 'x_steps': '1. Paste the address and analyze.  2. Read the instructions.  3. Add files if they ask for them, then run.', 'x_guide': 'Instructions', 'x_script': 'Script', 'x_noguide': 'This project has no README.', 
      'run': 'Run', 'dm_upgrade': 'Newest versions of all system packages, shown before installing.', 'dm_flatpak': 'Updates for programs installed from Flatpak.', 'dm_clean': 'Deletes downloaded package files to free space.', 'dm_orphans': 'Packages nothing needs anymore.', 'dm_unused': 'Flatpak runtimes no program uses.', 'g_program': 'Program', 'p_graphics': 'Graphics', 'p_cad': 'Electronics and CAD', 'p_net': 'Internet', 'p_tools': 'Tools', 'p_new': 'New profile', 'p_delete': 'Delete profile', 'p_add': 'Add program', 'p_remove': 'Remove from profile', 'p_name': 'Profile name', 'p_own': '(mine)', 'p_status': 'Status', 'p_have': 'installed', 'p_lack': 'missing', 'p_install': 'Install ticked ({})', 'p_export': 'Export…', 
      'self': 'Program update', 'm_self': 'Updating PkgMaster', 'peak': 'Peak', 'speed': 'Download speed', 'look': 'Appearance', 'mode': 'Mode', 'accent': 'Accent color', 'dark': 'Dark', 'light': 'Light', 'blue': 'Blue', 'violet': 'Violet', 'green': 'Green', 'orange': 'Orange', 'themes': 'KDE themes', 'colors': 'Color scheme', 'global_theme': 'Global theme', 'choose': 'Choose…', 'wallpaper': 'Set wallpaper…', 'auto': 'Automatic updates (dnf and system Flatpak)', 'auto_when': 'Schedule', 'auto_warn': 'Installs without asking, including the kernel. It never reboots. Do not turn the computer off while it works.', 'off': 'Off', 'daily': 'Daily', 'weekly_up': 'Weekly', 'self_check': 'Check for a new version', 'self_install': 'Download and install', 'self_new': 'New version: {}', 'self_none': 'up to date', 'copy_name': 'Copy name', 'find_online': 'Search in Download', 
      'x_args': 'Arguments for the script (see its header), e.g. paths to downloaded files', 'x_pick': 'Add files…', 'version': 'Version', 
      't_open': 'Open', 't_quit': 'Quit', 't_keep': 'Run in the background (tray, start at login)', 't_keys': 'Shortcuts: Ctrl+F search · F5 rescan · Delete remove ticked · Ctrl+Enter confirm operation · Ctrl+1…9 tabs', 
      'x_tab': 'External sources', 'x_analyze': 'Analyze', 'x_file': 'Add AppImage file…', 'x_get': 'Download selected AppImage', 'x_read': 'I have read the script and I trust its author', 'x_run': 'Run in terminal', 'x_hint': 'Paste a GitHub project address, or add an AppImage file.', 'x_working': 'Downloading…', 'x_noscript': 'No install script found. AppImages in the latest release: {}', 'x_other': 'Made for another distribution, running is blocked.', 'x_check': 'Read the script below. The check is simple and only covers this file.', 'f_sudo': 'uses administrator rights', 'f_pacman': 'uses pacman (Arch Linux)', 'f_apt': 'uses apt (Debian, Ubuntu)', 'f_dnf': 'uses dnf', 'f_pipe': 'downloads code and runs it directly', 'f_delete': 'deletes folders', 
      'updates': 'Updates waiting: {}', 'weekly': 'Weekly update check with a notification', 'm_services': 'Services', 'profiles': 'Profiles', 'welcome': 'On a fresh system: add the sources first, then pick a profile. Games need RPM Fusion.', 'rpmfusion': 'Add RPM Fusion', 'flathub': 'Add Flathub', 'p_games': 'Gaming', 'p_office': 'Office', 'p_media': 'Multimedia', 'p_dev': 'Programming', 'p_apply': 'Apply selected', 'p_save': 'Save my system as profile…', 'p_load': 'Load profile from file…', 'p_confirm': 'Install what is missing from this profile ({} programs listed)?', 
      'settings': 'Settings', 'jobs': 'Parallel downloads', 'kde': 'KDE settings', 'k_single': 'Open files with a single click', 'k_anim': 'Window animations', 'k_index': 'File indexing (Baloo)', 'k_backup': 'Back up KDE settings…', 'k_restore': 'Restore KDE settings…', 'relogin': 'Done. Log out and in to apply everything.', 'quiet': 'no output for {} s (long steps like initramfs are normal)', 'auto_add': 'Add program…', 'auto_remove': 'Remove from autostart', 
      'maintenance': 'Maintenance', 'm_tasks': 'Updates and cleanup', 'm_repos': 'Repositories', 'm_auto': 'Autostart', 'm_disk': 'Disk usage', 'm_upgrade': 'Update system (dnf)', 'm_flatpak': 'Update Flatpak apps', 'm_clean': 'Clear package cache', 'm_orphans': 'Remove orphaned packages', 'm_unused': 'Remove unused Flatpak runtimes', 'm_repo': 'Change repository', 'repo_hint': 'Tick a repository to enable it', 'nothing': 'Nothing to do', 
      'history': 'History', 'when': 'When', 'action': 'Action', 'packages': 'Packages', 'undo': 'Undo selected…', 'did_install': 'Installed', 'did_remove': 'Removed', 'duplicates': 'Duplicates', 'dry': 'Preview only', 'snapshot': 'Snapshot before change', 'nosnapper': "Needs snapper with a 'root' config", 
      'left': 'about {}:{:02d} left', 'retry': 'Retry', 'err_auth': 'Password prompt cancelled or refused', 'err_net': 'Download failed: check the internet connection', 'err_space': 'Not enough disk space', 'err_lock': 'Another program is using dnf, close it and retry', 
      'operations': 'Operations', 'delete': 'Remove…', 'install': 'Install…', 'idle': 'No operation', 'confirm': 'Confirm and run', 'cancel': 'Cancel', 'plan_install': 'Preparing installation', 'plan_remove': 'Preparing removal', 'noplan': 'dnf could not prepare the operation, see the log', 'blocked': 'BLOCKED, would remove system packages: {}', 'check': 'Check the list, then confirm', 'running': 'Working… do not turn off the computer', 'failed_op': 'Failed or cancelled (code {})', 'finished': 'Done', 'elapsed': 'Time {}:{:02d}', 
      'installed': 'Installed', 'download': 'Download', 'find': 'Program name (at least 2 letters)', 'copy': 'Copy install command', 'summary': 'Description', 'searching': 'Searching… the first time may take a few minutes', 'results': 'Results: {}', 'failed': 'Could not search: {}', 'copied': 'Copied: {}', 'export': 'Export my programs', 'saved': 'Saved: {}', 
      'mine': 'Mine', 'used': 'used', 'unused': 'unused', 'unknown': 'unknown', 'hardware': 'Hardware', 'preview': 'Preview removal', 'selected': 'Selected: {} · {:.1f} MB', 'affects': 'Removing {} would also affect: {}', 'nodeps': '{}: no installed package depends on it', 'depfail': '{}: could not check dependencies', 'danger': 'WARNING: affects system packages!', 'nochange': 'Preview only. Nothing has been changed.', 
      "title": "PackageMaster", "search": "Search", "name": "Name", "source": "Source",
      "size": "Size", "category": "Category", "rating": "Rating", "all": "All", "app": "Applications",
      "driver": "Drivers", "codec": "Codecs", "library": "Libraries", "other": "Other", "system": "System",
      "unneeded": "Unneeded", "optional": "Optional", "unrated": "Not rated",
      "scanning": "Scanning: {}", "count": "Shown: {} of {}", 'th_graphite': 'Graphite', 'th_graphite_light': 'Graphite light', 'th_christmas': 'Christmas', 'th_forest': 'Forest', 'th_ocean': 'Ocean', 'th_plum': 'Plum', 'th_black': 'Black', 'th_custom': 'Custom', 'theme': 'Theme', 'd_theme': 'A ready set of colours, or your own.', 'accent': 'Accent color', 'd_accent': 'Buttons, switches and highlights.', 'bg': 'Background', 'd_bg': 'Window colour. A light one gives a light theme.', 'fg': 'Text', 'd_fg': 'Colour of letters and icons.', 'contrast': 'Contrast', 'd_contrast': 'How strongly cards and borders stand out.', 'font': 'Text size', 'd_font': 'Text in the whole program.', 'language': 'Language', 'd_language': 'Used after the program restarts.', 'lang_auto': 'Same as the system', 'restart': 'Restart now', 's_general': 'General', 's_update': 'Program update', 'd_jobs': 'How many packages dnf downloads at the same time.', 'd_tray': 'Stays in the tray after closing and checks for updates.', 'reset': 'Restore the default', 'search_box': 'Search', 'd_kde': 'Read from your system and written at once.', 'd_auto': 'Installs updates by itself.', 'ok': 'OK', 'cancel_ask': 'Cancel', 'p_base': 'Basics only', 'p_extra': 'add-on', 'have': 'installed', 'install_one': 'Install', 'next': 'Next', 'back': 'Back', 'finish': 'Finish', 'skip': 'Skip', 'help': 'Help', 'news': "What's new", 'guide': 'Guide'}
PL = {'pick_one': 'Wybierz program, aby zobaczyć szczegóły.', 'g_system': 'System i KDE', 'h_program': 'Te ustawienia zmieniają tylko PakietMistrza.', 'h_system': 'Te ustawienia zmieniają Twój komputer i pulpit KDE.', 'w_again': 'Uruchom kreator pierwszego uruchomienia', 'wizard': 'Pierwsze uruchomienie', 'w_sources': 'Krok 1: źródła programów', 'w_sources_hint': 'Dodatkowe miejsca, skąd pobierane są programy. Wyszarzone są już dodane.', 'w_profiles': 'Krok 2: czego potrzebujesz?', 'w_profiles_hint': 'Zaznacz dowolne zestawy. Instalowane są tylko brakujące programy. Możesz pominąć.', 'w_settings': 'Krok 3: jak działa PakietMistrz', 'w_settings_hint': 'Po kliknięciu „Zakończ” zakładka Operacje pokaże polecenia i ruszy po Twoim potwierdzeniu.', 'description': 'Opis', 'p_all': 'Zaznacz wszystko', 'p_none': 'Odznacz wszystko', 
      'sec_apps': 'Aplikacje', 'sec_system': 'System', 'flatpak': 'Flatpak, Snap, AppImage', 'k_night': 'Nocne światło', 'k_logout': 'Pytaj przed wylogowaniem', 'k_session': 'Przywracaj programy po zalogowaniu', 'repo_all': 'Pokaż repozytoria debug, source i testing', 's_cups': 'Drukowanie', 's_bluetooth': 'Bluetooth', 's_ModemManager': 'Modemy komórkowe', 's_avahi-daemon': 'Wykrywanie urządzeń w sieci', 's_abrtd': 'Zgłaszanie awarii', 's_sshd': 'Zdalne logowanie (SSH)', 'x_title': 'Instalacja z GitHuba lub pliku AppImage', 'x_steps': '1. Wklej adres i kliknij Analizuj.  2. Przeczytaj instrukcję.  3. Jeśli trzeba, dodaj pliki i uruchom.', 'x_guide': 'Instrukcja', 'x_script': 'Skrypt', 'x_noguide': 'Ten projekt nie ma pliku README.', 
      'run': 'Uruchom', 'dm_upgrade': 'Najnowsze wersje pakietów systemowych, z listą przed instalacją.', 'dm_flatpak': 'Aktualizacje programów zainstalowanych z Flatpaka.', 'dm_clean': 'Kasuje pobrane pliki pakietów i zwalnia miejsce.', 'dm_orphans': 'Pakiety, których nic już nie potrzebuje.', 'dm_unused': 'Środowiska Flatpak, z których nie korzysta żaden program.', 'g_program': 'Program', 'p_graphics': 'Grafika', 'p_cad': 'Elektronika i CAD', 'p_net': 'Internet', 'p_tools': 'Narzędzia', 'p_new': 'Nowy profil', 'p_delete': 'Usuń profil', 'p_add': 'Dodaj program', 'p_remove': 'Usuń z profilu', 'p_name': 'Nazwa profilu', 'p_own': '(mój)', 'p_status': 'Stan', 'p_have': 'zainstalowany', 'p_lack': 'brak', 'p_install': 'Zainstaluj zaznaczone ({})', 'p_export': 'Eksportuj…', 
      'self': 'Aktualizacja programu', 'm_self': 'Aktualizacja PkgMaster', 'peak': 'Maksimum', 'speed': 'Prędkość pobierania', 'look': 'Wygląd', 'mode': 'Tryb', 'accent': 'Kolor akcentu', 'dark': 'Ciemny', 'light': 'Jasny', 'blue': 'Niebieski', 'violet': 'Fioletowy', 'green': 'Zielony', 'orange': 'Pomarańczowy', 'themes': 'Motywy KDE', 'colors': 'Schemat kolorów', 'global_theme': 'Motyw globalny', 'choose': 'Wybierz…', 'wallpaper': 'Ustaw tapetę…', 'auto': 'Automatyczne aktualizacje (dnf i systemowe Flatpaki)', 'auto_when': 'Kiedy', 'auto_warn': 'Instaluje bez pytania, także jądro. Nie restartuje komputera. Nie wyłączaj go w trakcie.', 'off': 'Wyłączone', 'daily': 'Codziennie', 'weekly_up': 'Co tydzień', 'self_check': 'Sprawdź nową wersję', 'self_install': 'Pobierz i zainstaluj', 'self_new': 'Nowa wersja: {}', 'self_none': 'aktualna', 'copy_name': 'Kopiuj nazwę', 'find_online': 'Szukaj w „Do pobrania”', 
      'x_args': 'Argumenty skryptu (opis w jego nagłówku), np. ścieżki do pobranych plików', 'x_pick': 'Dodaj pliki…', 'version': 'Wersja', 
      't_open': 'Otwórz', 't_quit': 'Zakończ', 't_keep': 'Działaj w tle (zasobnik, start po zalogowaniu)', 't_keys': 'Skróty: Ctrl+F szukaj · F5 skanuj ponownie · Delete usuń zaznaczone · Ctrl+Enter potwierdź operację · Ctrl+1…9 zakładki', 
      'x_tab': 'Zewnętrzne', 'x_analyze': 'Analizuj', 'x_file': 'Dodaj plik AppImage…', 'x_get': 'Pobierz zaznaczony AppImage', 'x_read': 'Przeczytałem skrypt i ufam autorowi', 'x_run': 'Uruchom w terminalu', 'x_hint': 'Wklej adres projektu z GitHuba albo dodaj plik AppImage.', 'x_working': 'Pobieranie…', 'x_noscript': 'Brak skryptu instalacyjnego. Pliki AppImage w ostatnim wydaniu: {}', 'x_other': 'Projekt dla innej dystrybucji, uruchomienie zablokowane.', 'x_check': 'Przeczytaj skrypt poniżej. Sprawdzenie jest proste i obejmuje tylko ten plik.', 'f_sudo': 'używa uprawnień administratora', 'f_pacman': 'używa pacman (Arch Linux)', 'f_apt': 'używa apt (Debian, Ubuntu)', 'f_dnf': 'używa dnf', 'f_pipe': 'pobiera kod i od razu go uruchamia', 'f_delete': 'usuwa foldery', 
      'updates': 'Czekające aktualizacje: {}', 'weekly': 'Cotygodniowe sprawdzanie aktualizacji z powiadomieniem', 'm_services': 'Usługi', 'profiles': 'Profile', 'welcome': 'Na świeżym systemie: najpierw dodaj źródła, potem wybierz profil. Gry wymagają RPM Fusion.', 'rpmfusion': 'Dodaj RPM Fusion', 'flathub': 'Dodaj Flathub', 'p_games': 'Do gier', 'p_office': 'Do biura', 'p_media': 'Multimedia', 'p_dev': 'Do programowania', 'p_apply': 'Zastosuj zaznaczony', 'p_save': 'Zapisz mój system jako profil…', 'p_load': 'Wczytaj profil z pliku…', 'p_confirm': 'Zainstalować to, czego brakuje z tego profilu (programów na liście: {})?', 
      'settings': 'Ustawienia', 'jobs': 'Liczba jednoczesnych pobrań', 'kde': 'Ustawienia KDE', 'k_single': 'Otwieraj pliki jednym kliknięciem', 'k_anim': 'Animacje okien', 'k_index': 'Indeksowanie plików (Baloo)', 'k_backup': 'Zapisz kopię ustawień KDE…', 'k_restore': 'Przywróć ustawienia KDE…', 'relogin': 'Gotowe. Wyloguj się i zaloguj, aby wszystko zadziałało.', 'quiet': 'brak nowych komunikatów od {} s (przy długich krokach, np. initramfs, to normalne)', 'auto_add': 'Dodaj program…', 'auto_remove': 'Usuń z autostartu', 
      'maintenance': 'Konserwacja', 'm_tasks': 'Aktualizacje i czyszczenie', 'm_repos': 'Repozytoria', 'm_auto': 'Autostart', 'm_disk': 'Miejsce na dysku', 'm_upgrade': 'Aktualizuj system (dnf)', 'm_flatpak': 'Aktualizuj programy Flatpak', 'm_clean': 'Wyczyść pamięć podręczną pakietów', 'm_orphans': 'Usuń osierocone pakiety', 'm_unused': 'Usuń nieużywane środowiska Flatpak', 'm_repo': 'Zmiana repozytorium', 'repo_hint': 'Zaznacz repozytorium, aby je włączyć', 'nothing': 'Nie ma nic do zrobienia', 
      'history': 'Historia', 'when': 'Kiedy', 'action': 'Operacja', 'packages': 'Pakiety', 'undo': 'Cofnij zaznaczoną…', 'did_install': 'Instalacja', 'did_remove': 'Usunięcie', 'duplicates': 'Duplikaty', 'dry': 'Tylko podgląd', 'snapshot': 'Migawka przed zmianą', 'nosnapper': 'Wymaga narzędzia snapper z konfiguracją „root”', 
      'left': 'zostało ok. {}:{:02d}', 'retry': 'Ponów', 'err_auth': 'Anulowano lub odrzucono hasło', 'err_net': 'Pobieranie nieudane: sprawdź internet', 'err_space': 'Za mało miejsca na dysku', 'err_lock': 'Inny program używa dnf, zamknij go i ponów', 
      'operations': 'Operacje', 'delete': 'Usuń…', 'install': 'Zainstaluj…', 'idle': 'Brak operacji', 'confirm': 'Potwierdź i wykonaj', 'cancel': 'Anuluj', 'plan_install': 'Przygotowanie instalacji', 'plan_remove': 'Przygotowanie usuwania', 'noplan': 'dnf nie przygotował operacji, sprawdź dziennik', 'blocked': 'ZABLOKOWANE, usunęłoby pakiety systemowe: {}', 'check': 'Sprawdź listę i potwierdź', 'running': 'Trwa operacja… nie wyłączaj komputera', 'failed_op': 'Nieudane lub anulowane (kod {})', 'finished': 'Gotowe', 'elapsed': 'Czas {}:{:02d}', 
      'installed': 'Zainstalowane', 'download': 'Do pobrania', 'find': 'Nazwa programu (co najmniej 2 litery)', 'copy': 'Kopiuj polecenie instalacji', 'summary': 'Opis', 'searching': 'Szukam… pierwszy raz może potrwać kilka minut', 'results': 'Wyniki: {}', 'failed': 'Nie udało się przeszukać: {}', 'copied': 'Skopiowano: {}', 'export': 'Eksportuj moje programy', 'saved': 'Zapisano: {}', 
      'mine': 'Moje', 'used': 'używany', 'unused': 'nieużywany', 'unknown': 'nieznany', 'hardware': 'Sprzęt', 'preview': 'Podgląd usunięcia', 'selected': 'Zaznaczone: {} · {:.1f} MB', 'affects': 'Usunięcie {} dotknęłoby też: {}', 'nodeps': '{}: żaden zainstalowany pakiet od niego nie zależy', 'depfail': '{}: nie udało się sprawdzić zależności', 'danger': 'UWAGA: dotyka pakietów systemowych!', 'nochange': 'To tylko podgląd. Nic nie zostało zmienione.', 
      "title": "PakietMistrz", "search": "Szukaj", "name": "Nazwa", "source": "Źródło",
      "size": "Rozmiar", "category": "Kategoria", "rating": "Ocena", "all": "Wszystko", "app": "Aplikacje",
      "driver": "Sterowniki", "codec": "Kodeki", "library": "Biblioteki", "other": "Inne", "system": "Systemowy",
      "unneeded": "Zbędny", "optional": "Opcjonalny", "unrated": "Nieoceniony",
      "scanning": "Skanowanie: {}", "count": "Widoczne: {} z {}", 'th_graphite': 'Grafit', 'th_graphite_light': 'Grafit jasny', 'th_christmas': 'Święta', 'th_forest': 'Las', 'th_ocean': 'Ocean', 'th_plum': 'Śliwka', 'th_black': 'Czarny', 'th_custom': 'Własny', 'theme': 'Motyw', 'd_theme': 'Gotowy zestaw kolorów albo własny.', 'accent': 'Kolor akcentu', 'd_accent': 'Przyciski, przełączniki i wyróżnienia.', 'bg': 'Tło', 'd_bg': 'Kolor okna. Jasne tło daje jasny motyw.', 'fg': 'Tekst', 'd_fg': 'Kolor liter i ikon.', 'contrast': 'Kontrast', 'd_contrast': 'Jak mocno karty i ramki odcinają się od tła.', 'font': 'Wielkość liter', 'd_font': 'Tekst w całym programie.', 'language': 'Język / Language', 'd_language': 'Działa po ponownym uruchomieniu programu.', 'lang_auto': 'Jak w systemie', 'restart': 'Uruchom ponownie', 's_general': 'Ogólne', 's_update': 'Aktualizacja programu', 'd_jobs': 'Ile pakietów dnf pobiera naraz.', 'd_tray': 'Po zamknięciu zostaje w zasobniku i sprawdza aktualizacje.', 'reset': 'Przywróć wartość domyślną', 'search_box': 'Szukaj', 'd_kde': 'Odczytane z Twojego systemu i zapisywane od razu.', 'd_auto': 'Sam instaluje aktualizacje.', 'ok': 'OK', 'cancel_ask': 'Anuluj', 'p_base': 'Tylko podstawowe', 'p_extra': 'dodatek', 'have': 'zainstalowany', 'install_one': 'Zainstaluj', 'next': 'Dalej', 'back': 'Wstecz', 'finish': 'Zakończ', 'skip': 'Pomiń', 'help': 'Pomoc', 'news': 'Co nowego', 'guide': 'Instrukcja'}
CATALOGS = {"en": EN, "pl": PL}
LANGUAGE_FILE = os.path.join(os.path.expanduser("~"), ".config", "pkgmaster", "language")

def chosen():
    """The language picked in the settings ("pl", "en"), or "" to follow the system."""
    try:
        with open(LANGUAGE_FILE, encoding="utf-8") as f:
            value = f.read().strip()
    except OSError:
        return ""
    return value if value in CATALOGS else ""

def choose(value):
    os.makedirs(os.path.dirname(LANGUAGE_FILE), exist_ok=True)
    with open(LANGUAGE_FILE, "w", encoding="utf-8") as f:
        f.write(value)

LANG = chosen() or (os.environ.get("LANG") or locale.getlocale()[0] or "en")[:2]

def tr(key, *args):
    return CATALOGS.get(LANG, EN).get(key, EN[key]).format(*args)

# 0.20.0
EN.update({
    'skip_step': 'Skip this step',
    'plan_setup': 'Install programs',
    'sum_count': 'Programs: {} - {}',
    'sum_download': 'To download: {}',
    'sum_disk': 'Change on disk: {}',
    'sum_free': 'Free on disk now: {}',
    'sum_skipped': 'Left out (not in the repositories): {}',
    'm_all': 'Update everything',
    'dm_all': 'System packages and Flatpak programs in one go.',
    'm_drivers': 'Drivers',
    'gpu': 'Graphics card: {}',
    'drv_nvidia': 'NVIDIA driver',
    'd_drv_nvidia': 'The proprietary driver from RPM Fusion. Building it takes a few minutes; restart the computer only after the operation has finished.',
    'drv_codecs': 'Video and audio codecs',
    'd_drv_codecs': 'Full FFmpeg and playback plugins from RPM Fusion, so films and streams play.',
    'secure_boot': 'Secure Boot is on. After installing, run in a terminal:  sudo mokutil --import /etc/pki/akmods/certs/public_key.der  - set a one-time password, restart, and on the blue screen choose Enroll MOK. Without this the NVIDIA driver will not load.',
    'website': 'Website',
    'close': 'Close',
    'size_installed': 'size after install: {}',
    'gr_all': 'All',
    'gr_stores': 'Stores',
    'gr_chat': 'Chat and streaming',
    'gr_speed': 'Performance and pads',
    'gr_windows': 'Windows games',
    'gr_retro': 'Emulators and classics',
    'ask_every': 'Ask for the password at every operation',
    'd_ask_every': 'Off: the password is asked once, and again only after 30 minutes without operations or after closing the program.',
    'move': 'New computer',
    'd_move': 'Saves the programs you installed and the KDE settings to one file. Load it on the new system, then install from the profile.',
    'move_save': 'Save to a file…',
    'move_load': 'Load from the old computer…',
    'move_confirm': 'Load the programs as a profile and replace the current KDE settings?',
    'moved': 'Moved programs',
})
PL.update({
    'skip_step': 'Pomiń ten krok',
    'plan_setup': 'Instalacja programów',
    'sum_count': 'Programy: {} - {}',
    'sum_download': 'Do pobrania: {}',
    'sum_disk': 'Zmiana na dysku: {}',
    'sum_free': 'Wolne na dysku: {}',
    'sum_skipped': 'Pominięte (brak w repozytoriach): {}',
    'm_all': 'Aktualizuj wszystko',
    'dm_all': 'Pakiety systemu i programy Flatpak za jednym razem.',
    'm_drivers': 'Sterowniki',
    'gpu': 'Karta graficzna: {}',
    'drv_nvidia': 'Sterownik NVIDIA',
    'd_drv_nvidia': 'Sterownik producenta z RPM Fusion. Budowanie trwa kilka minut; uruchom komputer ponownie dopiero po zakończeniu operacji.',
    'drv_codecs': 'Kodeki wideo i dźwięku',
    'd_drv_codecs': 'Pełny FFmpeg i wtyczki z RPM Fusion, żeby odtwarzały się filmy i transmisje.',
    'secure_boot': 'Secure Boot jest włączony. Po instalacji wpisz w terminalu:  sudo mokutil --import /etc/pki/akmods/certs/public_key.der  - ustaw jednorazowe hasło, uruchom ponownie i na niebieskim ekranie wybierz Enroll MOK. Bez tego sterownik NVIDIA się nie załaduje.',
    'website': 'Strona programu',
    'close': 'Zamknij',
    'size_installed': 'rozmiar po instalacji: {}',
    'gr_all': 'Wszystkie',
    'gr_stores': 'Sklepy z grami',
    'gr_chat': 'Czat i strumieniowanie',
    'gr_speed': 'Wydajność i pady',
    'gr_windows': 'Gry z Windows',
    'gr_retro': 'Emulatory i klasyka',
    'ask_every': 'Pytaj o hasło przy każdej operacji',
    'd_ask_every': 'Wyłączone: hasło raz, ponownie dopiero po 30 minutach bez operacji albo po zamknięciu programu.',
    'move': 'Nowy komputer',
    'd_move': 'Zapisuje Twoje programy i ustawienia KDE do jednego pliku. Wczytaj go na nowym systemie, a potem zainstaluj programy z profilu.',
    'move_save': 'Zapisz do pliku…',
    'move_load': 'Wczytaj ze starego systemu…',
    'move_confirm': 'Wczytać programy jako profil i zastąpić obecne ustawienia KDE?',
    'moved': 'Przeniesione programy',
})
