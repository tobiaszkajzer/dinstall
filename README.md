# dinstall

Interaktywny instalator pakietów i zestawów sieciowych dla Linuxa. Działa z
systemowymi menedżerami APT, DNF, YUM, Pacman i Zypper. W środowisku graficznym
uruchamia nowoczesny interfejs GTK 3; w terminalu zachowuje dotychczasowe TUI
i polecenia CLI. Strona projektu: <https://dinstall.devlabstudy.ovh/>.

## Wydanie v2.1.2

Wersja 2.1.2 dopracowuje pakiet RPM oraz jego instalację i usuwanie przez DNF.
Workflow wydania przygotowuje `.rpm`, `.deb`, AppImage i `SHA256SUMS.txt`.
Samoaktualizacja aplikacji obsługuje `.deb` i AppImage; pakiet RPM aktualizuje
się przez DNF albo instalując nowszy plik RPM.
`dinstall --check-update` zgłasza błędy sieci i limity API GitHub.
`dinstall --update` weryfikuje sumę przed instalacją przez APT lub wymianą
AppImage; uruchomienie ze źródeł wymaga `git pull`.

1. AppImage: pobierz z [GitHub Releases](https://github.com/DevLabStudy/dinstall-cli/releases),
   uruchom `chmod +x dinstall-x86_64.AppImage`, a następnie kliknij plik.
   Kreator umożliwia integrację z menu lub pojedyncze uruchomienie portable.
   Tryb portable możesz też wymusić flagą `--portable`; dane trafiają obok
   AppImage do `dinstall-data/` lub, gdy katalog nie jest zapisywalny, do
   `~/.config/dinstall/`.
2. Debian/Ubuntu: pobierz `dinstall_amd64.deb` i uruchom
   `sudo apt install ./dinstall_amd64.deb`.
3. Serwery headless: użyj
   `curl -fsSL https://dinstall.devlabstudy.ovh/install.sh | bash`.

Sumy plików wydania sprawdzisz przez `sha256sum -c SHA256SUMS.txt`. Wydanie
można odtworzyć z repozytorium poleceniami `./packaging/build-deb.sh` i
`./scripts/build-appimage.sh` i `./packaging/rpm/build-rpm.sh`; wypchnięcie
taga `v*` uruchamia buildy i publikację na GitHub Releases.

## Historia wersji (Changelog)

- **v2.1.2** (2026-12-21): Pakiet RPM z obsługą DNF, kompletne zależności GUI oraz poprawka brakującego modułu aktualizacji w pakietach `.deb` i AppImage.
- **v2.1.0** (2026-12-13): System automatycznych aktualizacji (Self-Update) w CLI (`--check-update`, `--update`) i GUI (baner powiadomień, „Co nowego?”, „Aktualizuj teraz”) z weryfikacją SHA256.
- **v2.0.6** (2026-12-13): Nowoczesny ciemny motyw GTK 3 (`#090d16` / `#131c2e` / `#4ade80`), naprawa wyszukiwarki GUI (katalog, bundle, asynchroniczne `apt-cache search`), ikona czyszczenia pola oraz badge `APT` / `BUNDLE` / `ZAINSTALOWANO`.
- **v2.0.5** (2026-12-13): Poprawka inicjalizacji i odstępów `Gtk.ListBox` w GTK 3 oraz headless test startu GUI.

Pełna lista zmian znajduje się w pliku [CHANGELOG.md](CHANGELOG.md) oraz w zakładce [GitHub Releases](https://github.com/DevLabStudy/dinstall-cli/releases).

## Podgląd GUI

Okno zawiera ciemny panel DevLabOS z miętowymi akcentami, boczne kategorie
programów, wyszukiwanie na żywo, karty ze statusem instalacji i zaznaczaniem
wielu pozycji. Dolny pasek pozwala instalować lub usuwać wybrane programy;
zwijany panel pokazuje postęp i logi operacji. Instalowanie używa `pkexec`,
więc okno nie musi działać jako administrator.

## Podgląd TUI

```text
dinstall — Ubuntu 24.04 (apt)
↑/↓ nawiguj   spacja zaznacz   Enter instaluj   s wyszukaj   q wyjdź

[ ] DHCP stack — DHCP server, client tools, and network diagnostics
[ ] DNS server — BIND name server and DNS query utilities
[x] Network diagnostics — Packet capture, routing, interface, and network tools
[ ] Web server — Nginx, curl, and automatic TLS certificate client
[ ] System monitoring — Interactive system, disk, and network activity monitors

Wybrane zestawy: 1
```

Sterowanie: strzałki lub `j`/`k` poruszają listą, spacja zaznacza zestaw lub
pakiet, Enter rozpoczyna instalację, `s` otwiera wyszukiwarkę, `q` wychodzi.

## Instalacja

Wybierz jedną z metod:

1. **AppImage — przenośny plik z kreatorem instalacji.** Pobierz
   [`dinstall-x86_64.AppImage`](https://github.com/DevLabStudy/dinstall-cli/releases/latest/download/dinstall-x86_64.AppImage),
   nadaj uprawnienie do uruchamiania i kliknij dwukrotnie:

   ```bash
   chmod +x dinstall-x86_64.AppImage
   ./dinstall-x86_64.AppImage
   ```

   Przy pierwszym uruchomieniu kreator pozwala zintegrować aplikację z menu
   systemowym albo uruchomić ją jednorazowo w trybie portable. Instalacja
   systemowa kopiuje obraz do `/opt/dinstall` i używa `pkexec` tylko do
   utworzenia plików systemowych.

2. **Paczka `.deb` — Debian / Ubuntu / DevLabOS.** Pobierz
   [`dinstall_amd64.deb`](https://github.com/DevLabStudy/dinstall-cli/releases/latest/download/dinstall_amd64.deb)
   i zainstaluj:

   ```bash
   sudo apt install ./dinstall_amd64.deb
   ```

3. **Szybki instalator `curl` — serwery headless i terminal.** Instalator
   wybiera pakiet `.deb` na Debianie/Ubuntu, a na innych dystrybucjach
   umieszcza pliki w `~/.local`:

   ```bash
   curl -fsSL https://dinstall.devlabstudy.ovh/install.sh | bash
   ```

   Przed uruchomieniem potoku pobierz i przejrzyj skrypt, jeśli chcesz
   zweryfikować jego działanie.

## Uruchomienie ze źródeł

Python 3.9+ jest wymagany. Dla GUI zainstaluj również `python3-gi`,
`gir1.2-gtk-3.0` i `policykit-1`; Rich jest opcjonalny.

```bash
git clone https://github.com/DevLabStudy/dinstall-cli.git
cd dinstall-cli
python3 dinstall.py
# albo jawnie:
python3 dinstall.py --gui
python3 dinstall.py --cli
python3 dinstall.py --install-wizard
```

## CLI

```bash
dinstall                         # GUI w sesji graficznej, w przeciwnym razie TUI
dinstall --gui                   # wymuś GUI
dinstall --cli                   # wymuś TUI
dinstall --tui                   # alias --cli
dinstall --install-wizard        # kreator integracji
dinstall --uninstall             # usuń dinstall z systemu przez pkexec
dinstall detect                  # dystrybucja i menedżer
dinstall search dhcp             # wyszukiwanie w natywnych repozytoriach
dinstall install curl git        # instalacja pakietów
dinstall info nginx              # szczegóły pakietu
```

Wyszukiwanie zwraca nazwę, krótki opis i informację, czy pakiet jest już
zainstalowany. Menedżery są wywoływane jako listy argumentów, bez shella;
każde polecenie ma limit czasu.

## Zestawy

Definicje zestawów dla TUI znajdują się w `bundles.json`. Każdy zestaw zawiera
identyfikator, opis i listy pakietów dla Debian/Ubuntu, Fedora/RHEL, Arch oraz openSUSE.
Nieznane dystrybucje korzystają z listy `default`.

Katalog kart GUI znajduje się w `catalog.json`. Dodaj wpis z unikalnym `id`,
nazwą, krótkim opisem, kategorią (`system`, `network`, `development`,
`multimedia` lub `internet`), nazwą ikony GTK i mapą `packages` z nazwą
pakietu dla każdego obsługiwanego menedżera (`apt`, `dnf`, `yum`, `pacman`,
`zypper`). Wpis pokaże się w GUI, a karta będzie oznaczona jako zainstalowana,
gdy pakiet jest obecny w systemie.

Instalacja jest wykonywana osobno dla każdego pakietu. Jeśli jeden pakiet
zakończy się błędem, pozostałe są nadal przetwarzane, a na końcu pojawia się
raport zainstalowanych, pominiętych i nieudanych pakietów.

## Budowanie pakietów

Debian:

```bash
./packaging/build-deb.sh
```

Fedora, Nobara oraz Rocky Linux, AlmaLinux i CentOS Stream (wersje 9+
z Pythonem 3.9 lub nowszym):

```bash
sudo dnf install rpm-build desktop-file-utils python3 tar gzip
./packaging/rpm/build-rpm.sh
cd dist
sudo dnf install ./dinstall-2.1.2-*.noarch.rpm
```

Alternatywnie, ze skomitowanych źródeł można wykonać build bezpośrednio przez
`rpmbuild`:

```bash
mkdir -p ~/rpmbuild/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS}
git archive --format=tar.gz --prefix=dinstall-2.1.2/ HEAD > ~/rpmbuild/SOURCES/dinstall-2.1.2.tar.gz
rpmbuild -ba packaging/rpm/dinstall.spec
sudo dnf install ~/rpmbuild/RPMS/noarch/dinstall-2.1.2-*.noarch.rpm
```

RPM jest pakietem `noarch`; DNF rozwiązuje zależności Pythona, GTK 3 i
PolicyKit. Usuń go przez `sudo dnf remove dinstall` i aktualizuj instalując
nowszy RPM lub przez `sudo dnf upgrade dinstall`, jeśli skonfigurowano
repozytorium z pakietem. RPM zarządza plikami
samodzielnie — dodatkowe skrypty `%post` i `%postun` nie są potrzebne.
Pakiet buduj na docelowej dystrybucji lub jej zgodnej wersji; Fedora i
pochodne RHEL mogą mieć różne wersje zależności i sufiksy pakietu.

AppImage x86_64 (na Debianie/Ubuntu z GTK 3, PyGObject, `curl` i `python3`):

```bash
./scripts/build-appimage.sh
```

Skrypt pobiera do cache `linuxdeploy`, wtyczkę GTK i `appimagetool`, a następnie
tworzy samodzielny obraz oraz plik `dinstall-x86_64.AppImage.sha256`.
GitHub Actions buduje wszystkie trzy formaty po wypchnięciu taga `v*`.
Workflow można też uruchomić ręcznie, podając istniejący tag; release zawiera
`.deb`, AppImage, RPM z Fedory oraz `SHA256SUMS.txt`.

Artefakty pojawią się w `dist/`:

- `dinstall_2.1.2_all.deb` — wersjonowany pakiet,
- `dinstall_amd64.deb` — paczka dla użytkowników Debiana/Ubuntu,
- `dinstall_latest_all.deb` — zgodna wstecz nazwa dla instalatora,
- `dinstall-x86_64.AppImage` i `dinstall-x86_64.AppImage.sha256`.
- `dinstall-2.1.2-*.noarch.rpm` — pakiet RPM zbudowany na danej dystrybucji.

Pakiet `.deb` dołącza moduł GTK, kreator, katalog aplikacji, ikonę SVG oraz
zależności GUI. Plik `packaging/dinstall.desktop` uruchamia `dinstall --gui`
z menu XFCE/Debiana; instalator systemowy AppImage tworzy własny skrót menu
i może zostać usunięty poleceniem `dinstall --uninstall`.

## Testy

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest -v
```

## Bezpieczeństwo

- Detekcja nie wykonuje zawartości `/etc/os-release`.
- Polecenia systemowe nie używają `shell=True` ani `eval`.
- Hasła nie są przekazywane w argumentach procesu; uprawnienia uzyskuje `sudo`
  lub `pkexec`.
- Instalator nie uruchamia automatycznie pobranych skryptów pakietów poza
  natywnym menedżerem systemowym.
