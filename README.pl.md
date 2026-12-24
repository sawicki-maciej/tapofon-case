# Tapofon · obudowa i modułowy stojak

[English](README.md) · [Odtwarzacz](https://github.com/sawicki-maciej/tapofon-pi5/blob/main/README.pl.md) · [Panel](https://github.com/sawicki-maciej/tapofon-panel/blob/main/README.pl.md)

Tapofon odtwarza album po przyłożeniu karty NFC. W obudowie mieszczą się
Raspberry Pi 5 z chłodzeniem, czytnik PN532 i okrągły CrowPanel. Karty stoją
w osobnym rzędzie. **Zacznij od przymiarki z zestawem D.** Modele przeszły
testy automatyczne. Spasowanie, chłodzenie i zasięg trzeba sprawdzić na wydruku.

## Porównaj filamenty

| [Biały błyszczący PETG](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/renders/tapofon-petg.jpg) | [PLA z dodatkiem drewna](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/renders/tapofon-wood.jpg) |
| --- | --- |
| ![Biały błyszczący Tapofon z zagłębioną nutą i czarnym pokrętłem](https://raw.githubusercontent.com/sawicki-maciej/tapofon-case/main/docs/renders/tapofon-petg.jpg) | ![Tapofon z drewnopodobnego PLA z widocznymi poziomymi warstwami druku](https://raw.githubusercontent.com/sawicki-maciej/tapofon-case/main/docs/renders/tapofon-wood.jpg) |

Obie wizualizacje pokazują te same siatki R1 części 01–03 w identycznym kadrze
i oświetleniu. Wygląd ekranu, pokrętła i łbów śrub jest poglądowy. Kolor, połysk
i faktura warstw zależą od filamentu i ustawień drukarki. Zestawy do druku
zachowują pierwotne kolory. [Opis sceny i odtwarzanie renderów](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/renders/README.md).

## Wybierz zestaw

Zaloguj się do GitHuba i otwórz udany przebieg [Print sets na gałęzi main](https://github.com/sawicki-maciej/tapofon-case/actions/workflows/print.yml).
Pobierz `tapofon-case-<commit>`, rozpakuj ZIP i w jego katalogu wykonaj
`sha256sum -c SHA256SUMS`, a na macOS `shasum -a 256 -c SHA256SUMS`.
Przerwij w razie błędu. Po 14 dniach artefakt wygasa. Mając prawa zapisu,
wybierz **Run workflow** lub odtwórz pliki lokalnie według instrukcji poniżej.

| Wariant | Przeznaczenie | Części | Sztuk | Obrys w mm |
| --- | --- | --- | ---: | --- |
| D | Przymiarka pierścienia i łączenia | 03, 2×05, 2×06 | 5 | 178 × 76 |
| B | Odtwarzacz i 10 kart | 01, 02, 03, 04 | 4 | 388 × 299 |
| C | Odtwarzacz i 20 kart | 01, 02, 03, 2×04, 2×05 | 7 | 388 × 299 |
| A | Pierwotna wycena pięciu plików, tylko próbka stojaka | 01, 02, 03, 05, 06 | 5 | 388 × 266 |

1. Wyczyść listę w wyceniarce lub programie do cięcia. Dodaj **jeden**
   `3MF/Tapofon-*.3mf` jako osobne modele albo wszystkie STL z **jednego**
   odpowiedniego katalogu.
2. Ustaw po jednej sztuce każdego pliku, łącznie z numerowanymi kopiami.
   Sprawdź liczbę po automatycznym łączeniu duplikatów. Pasujący pierścień
   i łączniki z D możesz wykorzystać ponownie. Odejmij je wtedy z zamówienia.
   Część 06 mieści tylko dwie karty.
3. Ustaw milimetry i skalę 100%. Porównaj wymiary z tabelą. Odstępy w układzie
   mają co najmniej 8 mm. Możesz rozłożyć elementy na kilku stołach, zachowując
   orientację w osi Z. Jeśli program łączy układ w jedną dużą bryłę, użyj
   osobnych STL.

| Nr | Element | Wymiary w mm | Proponowany PETG |
| --- | --- | --- | --- |
| 01 | Dół | 190 × 186 × 88 | Ciemna zieleń |
| 02 | Góra | 190 × 186 × 75 | Ciepła biel |
| 03 | Wymienny pierścień panelu | 72 × 72 × 14,1 | Kolor miedziany |
| 04 | Stojak na 10 kart | 98 × 105 × 21 | Ciemna zieleń |
| 05 | Łącznik na podwójny jaskółczy ogon | 10,05 × 18 × 3,45 | Ciemna zieleń |
| 06 | Próbka dwóch rowków | 98 × 21 × 21 | Ciemna zieleń |

Na początek proponujemy FDM, dyszę 0,4 mm, warstwę 0,20 mm, cztery obrysy,
15–25% wypełnienia grubych części i 100% dla łączników. Obejrzyj mosty,
nawisy, podpory, gniazda nakrętek i pierwszą warstwę w podglądzie druku.
W razie pominięcia kolorów podczas importu ustaw je ręcznie.

## Montaż i próby

Korpus z 26 ściankami ma według projektu około 190 × 186 × 150 mm, ścianki
2,4 mm i ekran nachylony pod kątem 45°. Wymiary oryginalnej obudowy Pi
(98,5 × 70,3 × 33 mm) i panelu (60 × 60 × 27,5 mm) są **założeniami**.
Przed drukiem połówek zmierz swoje urządzenia, wtyczki i wysokość pinów.
Zostaw za odtwarzaczem miejsce na przewód zasilający.

1. Uruchom na stole [Pi](https://github.com/sawicki-maciej/tapofon-pi5/blob/main/README.pl.md)
   oraz [panel](https://github.com/sawicki-maciej/tapofon-panel/blob/main/README.pl.md).
   Przed montażem lub zmianą przewodów zamknij system i odłącz zasilanie.
2. Przymierz 03 do nieruchomej części panelu. Sprawdź wtyczkę USB, pełny
   obrót i klik. W razie oporu przerwij próbę. Może wystarczyć korekta
   samego pierścienia. Pierścień tylko centruje panel. Projekt proponuje
   po przymiarce cienką taśmę montażową na częściach nieruchomych: między
   wewnętrzną półką 03 a brzegiem podstawy panelu i pod kołnierzem 03. Bez niej
   panel może obracać się razem z pokrętłem. Włóż 03 w otwór od zewnątrz,
   przeprowadź przez niego kabel i przyklej panel. Na czas klejenia zasil panel
   z komputera, a Pi zostaw odłączone. Napis „Czekam na Pi” pokaże, kiedy panel
   jest w poziomie. Nie naklejaj taśmy na elementy elektroniczne. Pomysły na mocowanie bez taśmy
   zbiera [zgłoszenie 2](https://github.com/sawicki-maciej/tapofon-case/issues/2).
3. Od spodu wsuń dwa łączniki 05 w styk próbek 06. Przymierz kartę z okładką.
   W wariancie C tak samo połącz dwa moduły 04, jeden za drugim, w pojedynczy
   rząd długości 210 mm. Karty ustaw na dłuższej krawędzi, okładkami do przodu.
   Rowki mają 2,25 mm szerokości, rozstaw 10,5 mm, pochylenie 10° do tyłu
   i miejsce na kartę o szerokości do 88,8 mm.
4. Osadź Pi w 01 z oryginalną obudową, radiatorem i wentylatorem. Połóż je na
   dwóch belkach, na cienkich podkładkach, portami USB w lewo, patrząc od
   przodu, a USB-C do tyłu. Przymocuj je
   opaskami przez otwory w belkach, tam gdzie nie zasłonią wentylacji. Zostaw
   drożne otwory od spodu i z tyłu. Umieść PN532 bezpośrednio pod nutą w 02.
   Przytrzymaj go między dwoma żebrami opaską z tworzywa przez ich okienka,
   z przekładką izolacyjną. Żebra nie mają ograniczników, więc płytka może się
   wysunąć. Odsuń metal od anteny. Sprawdź wysokość pinów i podłącz SPI 3,3 V
   według tabeli w instrukcji Pi. GPIO5 to fizyczny pin 29.
5. Podłącz panel przewodem USB do danych. Wyprowadź zasilanie Pi tylną
   szczeliną i odciąż przewód miękką opaską przy uchwycie w środku. Złóż
   połówki na próbę. Przewody powinny omijać wentylator, śruby i linię
   łączenia. Użyj czterech nakrętek M3 i czterech śrub M3 × 12 mm.
   Gniazda nakrętek są otwarte od środka, więc zabezpiecz nakrętki przed
   wypadnięciem, zanim złapią je śruby.
   Jeśli trzeba użyć siły, przerwij montaż. D12 pozostaje osobno z własnym zasilaniem.
6. Powtórz odczyty przez wydruk, sprawdź Wi-Fi do biblioteki, odtwarzanie
   Bluetooth i pokrętło. Zindeksuj bibliotekę i słuchaj przez godzinę. Obserwuj
   hałas, temperaturę i ograniczanie taktowania. Roboczy cel to poniżej 70°C
   podczas zwykłego odsłuchu. Wpisz wyniki do [dziennika prób](docs/validation.md).

## Porównanie modeli OpenSCAD z R1

[Modele OpenSCAD](https://github.com/sawicki-maciej/tapofon-case/tree/main/cad) odtwarzają odzyskane siatki. Osobny artefakt
`tapofon-case-candidates-<commit>` zawiera pliki STL kandydatów i wyniki
w `comparison.txt`. Do `dist/` i czterech zestawów do druku trafiają
wyłącznie [siatki R1](https://github.com/sawicki-maciej/tapofon-case/tree/main/meshes).

| Część | Źródło | Pomiary |
| --- | --- | --- |
| 03 | [Pierścień](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/03_ring.scad) | 148 odcinków na pełny okrąg, oddzielne łuki w czterech podcięciach |
| 05 | [Łącznik](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/05_connector.scad) | Promień 0,55 mm, 7 + 26 + 19 odcinków w każdej ćwiartce |
| 04 | [Stojak](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/04_stand.scad) | 10 rowków co 10,5 mm, trzy poprzeczki |
| 06 | [Próbka](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/06_sample.scad) | Ten sam moduł stojak(n), tylko przednia poprzeczka i przednie gniazda |
| 01 | [Dół](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/01_lower.scad) | 24 naroża sferyczne, 14 ukośnych otworów, cztery gniazda nakrętek |
| 02 | [Góra](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/02_upper.scad) | Dziewięć otworów, wycięcie ekranu i grawer nuty |

Pobierz cały katalog `cad/`. Otwórz plik z numerem części. Obie połówki
korzystają z `shell.scad`, a 02 wykorzystuje też wycięcie przewodu z 01.
Oba stojaki wywołują wspólny moduł `stojak(n)` w pliku `stand.scad`.
Po jego edycji sprawdzisz oba warianty poleceniem `python -m tests.candidates 04 06`.
Podanie numerów części kieruje wyniki do `build/selection/`. Każdy udany przebieg
zastępuje poprzedni wybór. Pełny przebieg odświeża `build/candidates/`.

Przygotuj środowisko Pythona według instrukcji poniżej. Na Linuksie x86-64
potrzebujesz też curl, sha256sum i kompilatora C++17 (g++). Skrypt pobiera
OpenSCAD 2021.01, sprawdza przypiętą [sumę SHA-256 wydawcy](https://files.openscad.org/OpenSCAD-2021.01-x86_64.AppImage.sha256)
i rozpakowuje AppImage bez FUSE. Modele korzystają z wbudowanych funkcji
OpenSCAD. Testy nie wymagają dodatkowych pakietów Pythona.

```sh
python -m tests.candidates 03  # szybki test, wyniki w build/selection/
python -m tests.candidates     # wszystkie modele
(cd build/candidates && sha256sum -c SHA256SUMS)
```

[Test](https://github.com/sawicki-maciej/tapofon-case/blob/main/docs/comparison.md) wymaga jednej zamkniętej i prawidłowo zorientowanej
bryły. Sprawdza wymiary i krańce na każdej osi z tolerancją 0,01 mm,
objętość z tolerancją 0,5% i odległość całych powierzchni do 0,05 mm
**w obu kierunkach**. Przerwij w razie błędu. Zgodność z R1 nie zastępuje
przymiarki fizycznych części.

## Odtwarzanie plików i testy

W [repozytorium źródłowym](https://github.com/sawicki-maciej/tapofon-case)
wykonaj `python3 export.py` z Pythonem 3.13. Eksport do `dist/` korzysta
tylko z biblioteki standardowej. Aby powtórzyć testy CI na Linuksie
z Pythonem 3.13.5, wykonaj poniższe polecenia.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -s tests -v
python export.py
(cd dist && sha256sum -c SHA256SUMS)
```

Podstawą [rewizji R1](CHANGELOG.md) jest sześć tekstowych siatek OBJ
odzyskanych z plików do druku. Brak oryginalnego modelu parametrycznego
i złożenia STEP. Testy sprawdzają spójność, orientację, wymiary, dodatnią
objętość, rowki, odstępy, liczbę części, kolory, import w trybie ścisłym
lib3mf i powtarzalność. Z sumami oryginałów porównują dane po 80-bajtowym
nagłówku każdego STL oraz uporządkowane współrzędne trójkątów 3MF.
Luzy montażowe trzeba zmierzyć na rzeczywistych częściach.

[Licencja sprzętu · CERN-OHL-P-2.0](LICENSE)
