# PakietMistrz: instrukcja obsługi

Polski · **[English](../en/GUIDE.md)**

## Spis treści
1. [Instalacja i pierwsze uruchomienie](#instalacja-i-pierwsze-uruchomienie)
2. [Okno programu](#okno-programu)
3. [Programy](#programy)
4. [Operacje i Historia](#operacje-i-historia)
5. [Konserwacja](#konserwacja)
6. [Diagnostyka](#diagnostyka)
7. [Ustawienia](#ustawienia)
8. [Hasło i bezpieczeństwo](#hasło-i-bezpieczeństwo)
9. [Gdzie co jest zapisane](#gdzie-co-jest-zapisane)
10. [Rozwiązywanie problemów](#rozwiązywanie-problemów)

## Instalacja i pierwsze uruchomienie
Pobierz plik `.rpm` z [wydań](https://github.com/kostek415contact-hash/PkgMaster/releases):

    sudo dnf install ./pkgmaster-*.noarch.rpm

Odinstalowanie: `sudo dnf remove pkgmaster`.

Przy pierwszym uruchomieniu otwiera się krótki asystent (można go włączyć ponownie w Ustawieniach):
1. **Źródła**: RPM Fusion (potrzebne do gier, NVIDII i kodeków) oraz Flathub.
2. **Profile**: zaznacz zestawy, które chcesz. Można tu wczytać plik zapisany na starym komputerze.
3. **Ustawienia**: praca w tle i cotygodniowe sprawdzanie aktualizacji.

Wybrane programy trafiają do **Operacji**, gdzie je potwierdzasz. **Pomiń** zamyka asystenta i niczego nie zmienia.

## Okno programu
Strony są na liście po lewej. Przyciski i przełączniki reagują na najechanie i wciśnięcie. Krótki komunikat na dole
mówi, że coś zapisano, albo dlaczego kliknięcie musi poczekać.

| Klawisz | Działanie |
|---|---|
| Ctrl+K | Szukanie stron, ustawień i zainstalowanych programów |
| Ctrl+F | Pole szukania bieżącej listy |
| F5 | Ponowne skanowanie systemu |
| Delete | Usunięcie zaznaczonych programów (strona Zainstalowane) |
| Ctrl+Enter | Potwierdzenie operacji |
| Ctrl+1 … Ctrl+9 | Start, Zainstalowane, Do pobrania, Profile, Zewnętrzne, Konserwacja, Diagnostyka, Operacje, Historia |
| F1 | Pomoc |

## Programy

### Start
Czekające aktualizacje z przyciskiem aktualizacji wszystkiego, wolne miejsce, wersja jądra, skróty do profili,
sterowników i czyszczenia oraz ostatnie operacje. Pasek informuje, gdy warto uruchomić komputer ponownie.

### Zainstalowane
Wszystkie pakiety z dnf, Flatpak, Snap i AppImage. Kategorie po lewej: aplikacje, zainstalowane przez Ciebie,
Flatpak/Snap/AppImage, duplikaty (ten sam program jako RPM i Flatpak), sterowniki, kodeki, biblioteki.
**Ocena** jest ostrożna: *Systemowy* (nie da się usunąć), *Opcjonalny*, *Zbędny* albo nieoceniony. Przy sterownikach
widać, czy wykryto pasujący sprzęt. Zaznacz programy i kliknij **Usuń**. Prawy przycisk myszy kopiuje nazwę albo
szuka programu online. **Eksportuj moje programy** zapisuje skrypt, który zainstaluje je ponownie.

### Do pobrania
Wpisz co najmniej dwie litery. Wyniki pochodzą z dnf i Flatpak. **Zainstaluj** na karcie przenosi program do
Operacji. Kliknięcie karty pokazuje opis. Prawy przycisk myszy kopiuje polecenie terminala.

### Profile
Zestawy: gry, biuro, multimedia, grafika, programowanie, elektronika i CAD, internet, narzędzia. Zaznaczone są znane
programy, **dodatki** nie. Zainstalowane są oznaczone i pomijane. Możesz utworzyć własny profil, zapisać obecny
system jako profil, dodawać i usuwać programy oraz eksportować i wczytywać plik profilu. Zmiana profilu wbudowanego
tworzy Twoją kopię. Najpierw dodaj źródła (przyciski nad kartami).

### Zewnętrzne
- **Projekt z GitHuba**: wklej adres. Program pobiera projekt, pokazuje część README o instalacji i skrypt
  instalacyjny z prostą listą ostrzeżeń. Uruchomienie wymaga zaznaczenia, że przeczytałeś skrypt; działa w Konsoli.
  Skrypty tylko dla innej dystrybucji są blokowane.
- **AppImage**: z najnowszego wydania projektu albo z pliku. Trafia do `~/Applications` i do menu.

## Operacje i Historia
**Operacje** pokazują, co się zmieni: pakiety ze starą i nową wersją, rozmiar pobierania, miejsce na dysku, poprawki
bezpieczeństwa i pominięte programy. Kliknij **Potwierdź i wykonaj**. W trakcie widać postęp i prędkość, a dziennik
jest pod przyciskiem.
- **Tylko podgląd** pokazuje plan i blokuje przycisk potwierdzenia.
- **Migawka przed zmianą** wymaga snappera (Diagnostyka → Cofanie zmian).
- Nieudany krok można ponowić lub pominąć.
- Naraz działa jedna operacja.

**Historia** pokazuje wykonane instalacje i usunięcia. Zaznacz wpis i użyj **Cofnij**, żeby zrobić odwrotność.

## Konserwacja
- **Czynności**: aktualizacja wszystkiego, samego systemu, samych Flatpaków, czyszczenie pobranych plików, usunięcie
  osieroconych pakietów i nieużywanych środowisk Flatpak, cotygodniowe sprawdzanie z powiadomieniem.
- **Repozytoria**: włączanie i wyłączanie źródeł. `fedora` i `updates` nie da się wyłączyć.
- **Autostart**: programy uruchamiane po zalogowaniu. Odznacz, żeby wyłączyć; można dodawać i usuwać wpisy.
- **Miejsce na dysku**: największe foldery z danymi programów w Twoim katalogu domowym.
- **Usługi**: krótka lista usług opcjonalnych (drukowanie, Bluetooth, modemy, wykrywanie w sieci, raporty awarii, SSH).
- **Sterowniki**: wykryta karta graficzna, sterownik NVIDIA i pełne kodeki z RPM Fusion. Przy włączonym Secure Boot
  sterownik NVIDIA wymaga jednego ręcznego kroku; program pokazuje polecenie.

## Diagnostyka
- **Stan systemu**: usługi, które się wysypały, błędy od uruchomienia, temperatury, stan dysków (wymaga
  `smartmontools`).
- **Czas uruchamiania**: co trwało najdłużej.
- **Raport do pomocy**: tekst do wklejenia na forum. Nazwa użytkownika i komputera jest zastąpiona. **Przeczytaj
  przed wysłaniem**, bo komunikaty błędów mogą zawierać prywatne dane.
- **Uprawnienia Flatpaków**: odbieranie dostępu do plików, sieci, urządzeń lub dźwięku. **Domyślne** przywraca.
- **Firmware**: aktualizacje przez `fwupd`. Nie wyłączaj komputera w trakcie.
- **Cofanie zmian**:
  - *Historia pakietów*: powrót zestawu pakietów do stanu po wybranej operacji dnf, z podglądem. Powrót, który
    usunąłby ważne pakiety (np. jądro), jest blokowany. Twoje pliki zostają bez zmian.
  - *Migawki*: konfiguracja snappera, tworzenie, usuwanie i harmonogram. **Przywracania plików z migawki w programie
    nie ma.**

## Ustawienia

### Program
- **Ogólne**: liczba pobrań naraz (1–20), praca w tle (zasobnik, start po zalogowaniu), język (po restarcie),
  pytanie o hasło za każdym razem.
- **Wygląd**: motywy, własne kolory, kontrast, wielkość tekstu, płynne przejścia.
- **Aktualizacja programu**: sprawdza wydania na GitHubie, weryfikuje sumę kontrolną, instaluje i restartuje.

### Komputer
- **O komputerze**, z przyciskiem kopiowania.
- **Domyślne programy**: przeglądarka, poczta, wideo, muzyka, obrazy, PDF i inne.
- **Ekran i zasilanie**, **Okna i efekty** (także pulpity wirtualne), **Mysz i klawiatura**, **Pliki i start**.
- **Monitor**: rozdzielczość i odświeżanie. Nowy tryb cofa się po 15 sekundach, jeśli go nie zatwierdzisz.
- **Dźwięk**: domyślne wyjście i mikrofon.
- **Bluetooth**: włączanie, łączenie i rozłączanie sparowanych urządzeń. Nowe paruj w ustawieniach KDE.
- **Sieć**: serwer DNS (router, Cloudflare, Google, Quad9, własny) i zapora.
- **Skróty klawiszowe**: lista; edycja otwiera okno KDE.
- **Komputer i rozruch**: nazwa komputera, strefa czasowa, czas menu startowego, stare jądra (działające i najnowsze
  zostają).

### System i KDE
Podstawowe przełączniki KDE z kopią i przywracaniem, motywy kolorów i globalne, tapeta, ikony i kursor,
automatyczne aktualizacje (domyślnie wyłączone; instalują bez pytania i nigdy nie restartują) oraz
**przenoszenie na nowy system**: jeden plik z programami i ustawieniami KDE.

## Hasło i bezpieczeństwo
Zmiany w systemie wymagają hasła administratora. Program pyta o nie raz, a potem po 30 minutach bez operacji lub po
zamknięciu programu. W ustawieniach można włączyć pytanie za każdym razem. Samo okno nigdy nie działa jako
administrator: robi to osobny pomocnik, który przyjmuje tylko ustalony zestaw poleceń ze sprawdzonymi wartościami.

Zmiany menu startowego, jąder, cofanie pakietów i firmware mogą wpłynąć na to, czy system wstanie.
Miej kopię ważnych plików.

## Gdzie co jest zapisane
| Co | Gdzie |
|---|---|
| Ustawienia programu | `~/.config/pkgmaster/` |
| Własne profile | `~/.config/pkgmaster/profiles/` |
| Historia | `~/.local/state/pkgmaster/history.jsonl` |
| Pobrane projekty z GitHuba | `~/.local/share/pkgmaster/sources/` |
| Programy AppImage | `~/Applications/` |
| Poprzednie ustawienia menu startowego | `/etc/default/grub.pkgmaster.bak` |

## Rozwiązywanie problemów
- **Przycisk jakby nic nie robił**: sprawdź komunikat na dole. Może trwać inna operacja.
- **„Nic nie znaleziono”** w sekcjach Monitor, Dźwięk, Bluetooth lub Sieć: narzędzie systemowe (`kscreen-doctor`,
  `pactl`, `bluetoothctl`, `nmcli`) nic nie zwróciło. Zgłoś to z raportem z Diagnostyki.
- **Pobieranie przerywa się przez limit czasu**: użyj **Ponów** albo zmniejsz liczbę pobrań naraz.
- **Brakuje gier lub kodeków**: dodaj RPM Fusion (Profile).
- **Program nie proponuje aktualizacji**: najnowsze wydanie na GitHubie nie ma nowszego `.rpm` albo nie ma
  połączenia.
- **Zgłoszenie błędu**: [GitHub Issues](https://github.com/kostek415contact-hash/PkgMaster/issues), z raportem z
  Diagnostyki (najpierw go przeczytaj).

Wiersz poleceń: `pkgmaster --list` wypisuje pakiety, `pkgmaster --check` powiadamia o czekających aktualizacjach.
