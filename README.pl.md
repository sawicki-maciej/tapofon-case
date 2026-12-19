# Tapofon · obudowa i modułowy stojak

[English](README.md) · [Odtwarzacz](https://github.com/sawicki-maciej/tapofon-pi5/blob/main/README.pl.md) · [Panel](https://github.com/sawicki-maciej/tapofon-panel/blob/main/README.pl.md)

Tapofon odtwarza album po przyłożeniu karty NFC. W obudowie mieszczą się
Raspberry Pi 5 z chłodzeniem, czytnik PN532 i okrągły CrowPanel. Karty stoją
w osobnym rzędzie. **Zacznij od przymiarki z zestawem D.** Modele przeszły
testy automatyczne. Spasowanie, chłodzenie i zasięg trzeba sprawdzić na wydruku.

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
   samego pierścienia.
3. Od spodu wsuń dwa łączniki 05 w styk próbek 06. Przymierz kartę z okładką.
   W wariancie C tak samo połącz dwa moduły 04, jeden za drugim, w pojedynczy
   rząd długości 210 mm. Karty ustaw na dłuższej krawędzi, okładkami do przodu.
   Rowki mają 2,25 mm szerokości, rozstaw 10,5 mm, pochylenie 10° do tyłu
   i miejsce na kartę o szerokości do 88,8 mm.
4. Osadź Pi w 01 z oryginalną obudową, radiatorem i wentylatorem. Zostaw
   drożne otwory od spodu i z tyłu. Umieść PN532 bezpośrednio pod nutą w 02.
   Odsuń metal od anteny. Sprawdź wysokość pinów i podłącz SPI 3,3 V według
   tabeli w instrukcji Pi. GPIO5 to fizyczny pin 29.
5. Podłącz panel przewodem USB do danych. Wyprowadź zasilanie Pi tylną
   szczeliną. Złóż połówki na próbę. Przewody powinny omijać wentylator,
   śruby i linię łączenia. Użyj czterech nakrętek M3 i czterech śrub M3 × 12 mm.
   Jeśli trzeba użyć siły, przerwij montaż. D12 pozostaje osobno z własnym zasilaniem.
6. Powtórz odczyty przez wydruk, sprawdź Wi-Fi do biblioteki, odtwarzanie
   Bluetooth i pokrętło. Zindeksuj bibliotekę i słuchaj przez godzinę. Obserwuj
   hałas, temperaturę i ograniczanie taktowania. Roboczy cel to poniżej 70°C
   podczas zwykłego odsłuchu. Wpisz wyniki do [dziennika prób](docs/validation.md).

## Dopasowanie pierścienia ekranu

Dla części 03 dostępny jest [edytowalny model CadQuery](https://github.com/sawicki-maciej/tapofon-case/blob/main/cad/ring.py)
odtworzony na podstawie siatki R1. STEP i STL z tego modelu są eksperymentalne.
Do przymiarki użyj osobnego artefaktu `tapofon-ring-experimental-<commit>`
lub wykonaj polecenia w klonie repozytorium. Wszystkie cztery zestawy R1
nadal korzystają z oryginalnych siatek.

Przygotuj osobne środowisko z Pythonem 3.13.5 na Linuksie x86_64. Plik
zależności przypina CadQuery 2.8.0 i cadquery-ocp 7.9.3.1.1. Eksport zestawów
do druku działa bez tych bibliotek.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r cad/requirements.txt
python -m unittest -v cad.test_ring
python -m cad.ring --help
python -m cad.ring
(cd build/ring && sha256sum -c SHA256SUMS)
```

Wymiary w milimetrach odczytano z siatki. Kołnierz ma średnicę 72 i grubość
1,6. Średnica zewnętrzna części osadzanej wynosi 65,8, wysokość całkowita
14,1, średnica wewnętrzna 61,6. Rant o grubości 2,5 ma otwór 52. Centralne
wycięcie 23 × 61 sięga 3,4 w głąb od góry.

Na przykład `python -m cad.ring --bore-diameter 62.0` zwiększy luz
promieniowy o 0,2 mm. To wartość próbna. Dobierz ją po zmierzeniu panelu.
Każdy eksport zastępuje pliki w `build/ring/`. Zachowaj poprzednią próbę
i zapisz parametry. Sprawdź wtyczkę, obrót, klik i stabilność mocowania przed
zatwierdzeniem nowej rewizji.

Testy domyślnego modelu porównują wszystkie wierzchołki i środki trójkątów R1
z powierzchnią bryły. Dopuszczają odległości odpowiednio 0,00001 i 0,01 mm
oraz względną różnicę objętości poniżej 0,05%. Sprawdzają też ponowny import
STEP i zamknięcie siatki STL. To pomiary w wybranych punktach. Spasowanie
oraz każdy wariant ze zmienionymi wymiarami trzeba sprawdzić osobno.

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
