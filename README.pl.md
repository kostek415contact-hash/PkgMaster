# PakietMistrz (PkgMaster)

Polski · **[English](README.md)**

Instalowanie, usuwanie i utrzymywanie programów w **Fedorze KDE** (RPM, Flatpak, Snap, AppImage). Interfejs po
polsku i angielsku.

## Instalacja
Pobierz plik `.rpm` z [wydań](https://github.com/kostek415contact-hash/PkgMaster/releases) i uruchom:

    sudo dnf install ./pkgmaster-*.noarch.rpm

Program znajdziesz w menu aplikacji; możesz go też uruchomić poleceniem `pkgmaster`. Kolejne wersje zainstalujesz
z samego programu: **Ustawienia → Aktualizacja programu**.

## Dokumentacja
- [Instrukcja obsługi](docs/pl/PRZEWODNIK.md): każda strona i ustawienie, bezpieczeństwo, rozwiązywanie problemów
- [Dla programistów](docs/pl/ROZWOJ.md): układ kodu, testy, budowanie, wydawanie wersji
- [Lista zmian](CHANGELOG.md) (po angielsku; po polsku jest w programie: Pomoc → Co nowego)

## Co potrafi
| Strona | |
|---|---|
| Start | Czekające aktualizacje, miejsce na dysku, informacja o restarcie, ostatnie operacje |
| Zainstalowane | Wszystkie pakiety, sterowniki dopasowane do sprzętu, duplikaty, usuwanie z podglądem |
| Do pobrania | Wyszukiwanie w dnf i Flatpak, instalacja |
| Profile | Gotowe i własne zestawy programów |
| Zewnętrzne | Projekty z GitHuba (skrypt widać przed uruchomieniem) i pliki AppImage |
| Konserwacja | Aktualizacje, czyszczenie, repozytoria, autostart, usługi, miejsce na dysku, sterowniki i kodeki |
| Diagnostyka | Stan systemu, czas startu, raport do pomocy, uprawnienia Flatpaków, firmware, cofanie zmian |
| Operacje | Podgląd, potwierdzenie, postęp i dziennik |
| Historia | Wykonane operacje z możliwością cofnięcia |
| Ustawienia | Sam program oraz komputer: KDE, monitor, dźwięk, Bluetooth, sieć i inne |

## Bezpieczeństwo w skrócie
- Przed instalacją i usuwaniem widzisz listę zmian. Nic się nie dzieje bez potwierdzenia.
- Usuwanie, które pociągnęłoby pakiety systemowe, jest blokowane.
- Czynności administratora wykonuje jeden pomocnik, który przyjmuje tylko ustalony zestaw poleceń.
- Skrypty z GitHuba **nie działają w piaskownicy**. Przeczytaj je przed uruchomieniem.

## Licencja
GPL-3.0-or-later
