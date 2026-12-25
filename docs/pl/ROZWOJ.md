# PakietMistrz: dla programistów

Polski · **[English](../en/DEVELOPMENT.md)**

## Wymagania
Fedora, `python3` (3.11 lub nowszy), `python3-pyqt6`, `git`; `rpm-build` do budowania paczki.

    git clone https://github.com/kostek415contact-hash/PkgMaster.git
    cd PkgMaster
    python3 -m pkgmaster                # uruchomienie ze źródeł

Czynności administratora wymagają zainstalowanego pomocnika (`/usr/libexec/pkgmaster-helper`), więc żeby je
wypróbować, zainstaluj RPM.

## Układ
| Ścieżka | Zawartość |
|---|---|
| `pkgmaster/core/` | Logika. Nigdy nie importuje Qt (pilnuje tego test). Polecenia idą przez funkcje, które testy podmieniają. |
| `pkgmaster/ui/` | Okno, wspólne elementy, motyw, praca w tle (`tasks`), żądania roota (`root`), komunikaty (`toast`) |
| `pkgmaster/ui/pages/` | Po jednym module na stronę lub grupę ustawień |
| `pkgmaster/i18n.py` | Wszystkie teksty, `EN` i `PL` |
| `data/pkgmaster-helper` | Jedyny kod działający jako root |
| `tests/`, `tools/` | Testy; sprawdzanie, czy nazwy pakietów z profili nadal istnieją |

## Zasady
- **Pomocnik przyjmuje ustaloną listę.** Nowa czynność roota to nowa gałąź w `build()` lub `execute()` ze ścisłym
  sprawdzaniem każdej wartości oraz test, że złe dane są odrzucane.
- **Nic wolnego w wątku interfejsu.** Używaj `tasks.run(work, then, failed)`.
- **Każde kliknięcie odpowiada**: wygląd wciśnięcia, zmiana stanu albo `toast.show()`.
- **Teksty** przez `tr(klucz)`. Dodaj oba języki i sprawdź, czy klucz nie jest zajęty.
- **Kolory** zapisuje się w motywie grafitowym; `theme.c()` wylicza pozostałe.

## Testy

    QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests

## Budowanie

    rpmbuild -bb --define "_topdir $PWD/rb" --define "src $PWD" pkgmaster.spec

## Wydawanie wersji
1. Ustaw wersję w `pkgmaster/__init__.py` i `pkgmaster.spec`.
2. Dopisz ją w `CHANGELOG.md` i na początku `NEWS` w `pkgmaster/core/news.py`.
3. Commit, push, potem `git tag vX.Y.Z && git push origin vX.Y.Z`.

GitHub Actions uruchamia testy w kontenerze Fedory, buduje RPM i dla tagu zgodnego z wersją tworzy wydanie. Stamtąd
instaluje samoaktualizacja programu. Osobne zadanie `names` sprawdza, czy programy z profili istnieją; nie blokuje
wydania.
