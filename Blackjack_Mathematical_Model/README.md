# Blackjack: deterministyczny model decyzyjny

**Wersja 1.0 · projekt dydaktyczno-badawczy · język: polski**

Repozytorium zawiera model matematyczny blackjacka, który porównuje dostępne decyzje **Stand / Hit / Double / Split** z punktu widzenia *wartości oczekiwanej zysku netto*. Wyniki są wyliczane przez enumerację stanów i rekurencję (dynamic programming), **nie** przez symulację Monte Carlo. Wersja ta świadomie **nie obsługuje ponownego splitu**; po jednym splicie powstają dokładnie dwie ręce. Nie należy traktować tego ograniczenia jako równoważnego zasadom stołu pozwalającego na resplity.

## Szybki start

1. Otwórz `Blackjack_Model.xlsx` w programie obsługującym XLSX.
2. Zacznij od `01_Parameters` i `16_Methodology`: opisują wszystkie reguły i interpretację wyniku.
3. W `15_Hand_Calculator` wpisz dwie karty gracza i odkrytą kartę krupiera (as = **1**, 10/J/Q/K = **10**). Arkusz wyszukuje odpowiedni wiersz z 550 początkowych stanów.
4. Zajrzyj do `12_EV_Comparison`, żeby zobaczyć EV każdej dostępnej akcji, albo do `08_Stand`–`11_Double`, żeby sprawdzić pełne rozkłady wypłat.
5. Do odtworzenia wyników: `python Python/validation.py`, następnie `python Python/build_workbook.py`. Zależność do wygenerowania XLSX: `artifact_tool` (w środowisku wyposażonym w tę bibliotekę).

**Ważne:** większość arkuszy zawiera *migawkę obliczeń* z silnika Python. Zmiana tekstowych parametrów w `01_Parameters` **nie przelicza** wyników. Excel samodzielnie oblicza najlepszą decyzję na podstawie zapisanych wartości EV (`12_EV_Comparison`) i udostępnia prosty kalkulator stanu, ale zmiana zasad gry wymaga zmiany silnika oraz ponownego uruchomienia skryptu.

## Zawartość ZIP

```text
Blackjack_Mathematical_Model/
├── Blackjack_Model.xlsx              # 16 arkuszy + 550 dwukartowych stanów początkowych
├── Mathematical_Methodology.pdf       # Wzory, przypadki, walidacja i ograniczenia
├── README.md                          # Ten dokument
├── build_all.py                      # Walidacja i ponowne wygenerowanie XLSX
├── generate_pdf.py                   # Ponowne wygenerowanie PDF (ReportLab)
├── requirements.txt                   # Wymagania uruchomieniowe
└── Python/
    ├── blackjack_engine.py           # Właściwe obliczenia DP
    ├── build_workbook.py             # Buduje XLSX (artifact_tool)
    ├── card_distribution.py          # Prawdopodobieństwa rang
    ├── dealer_model.py               # Rozkład krupiera po sprawdzeniu BJ
    ├── player_model.py               # Hit/stand i polityka pojedynczej ręki
    ├── split_model.py                # Dwuręczny split i korelacja przez krupiera
    ├── double_model.py               # Double po jednej karcie
    ├── transition_matrix.py          # Przejścia i głębokość dobierania
    └── validation.py                 # Testy spójności i przypadków brzegowych
```

## Założenia (model referencyjny)

| Element | Przyjęte zasady |
|---|---|
| Talia | nieskończona: A,2,…,9 po 1/13, 10/J/Q/K razem 4/13 |
| Krupier | S17: stoi także na soft 17 |
| Blackjack krupiera | amerykański *peek*; jeśli ma BJ, rozliczenie następuje **przed** decyzjami gracza |
| Naturalny blackjack gracza | tylko oryginalne dwie karty A+10, wypłata 3:2, remis przy BJ krupiera |
| Hit | można powtarzać aż do stand/bust; po każdej karcie wybór maksymalizujący przyszłe EV |
| Stand | standardowe porównanie wyniku z krupierem |
| Double | tylko na dwóch kartach; po dobraniu jednej karty obowiązkowy stand; dozwolone po splicie |
| Split | dostępny dla par identycznych wartości, tworzy **dokładnie 2 ręce**; **brak resplitu** |
| Asy po splicie | dokładnie jedna karta do każdego asa, bez dalszego hit/double |
| Ubezpieczenie / surrender | pominięte |
| Ograniczony bankroll | pominięty, dostępność split/double nie zależy od gotówki |
| Cel optymalizacji | maksymalizowanie oczekiwanego zysku **na pierwotną jednostkę stawki** |

### Dlaczego nie wystarczy suma kart?

Wartość `16` może oznaczać **10+6**, **8+8** (split) albo **A+5** (soft). Różnią się legalnymi działaniami oraz przejściami po następnych kartach. Dlatego właściwym stanem jest m.in. `(suma, liczba miękkich asów, karta krupiera, możliwość double, kontekst splitu)`.

## Co oznaczają metryki?

- **EV**: oczekiwany zysk netto w jednostkach *pierwszego* zakładu. EV = −0.15 oznacza oczekiwaną stratę 0,15 jednostki.
- **P(zysku)**: prawdopodobieństwo, że łączny wynik finansowy po rozstrzygnięciu będzie **dodatni**.
- **P(zera)**: prawdopodobieństwo, że łączny wynik wyniesie dokładnie 0 (w tym niektóre kombinacje wyników po splicie).
- **P(straty)**: prawdopodobieństwo, że łączny wynik będzie **ujemny**.
- **Var**: wariancja wyniku netto w kwadratach jednostki stawki.
- **EV Split**: średni wynik netto **obu** rąk po zaangażowaniu dodatkowej jednostki; może mieć wynik ±2 i, przy DAS, także ±3 lub ±4. Nie można go bezpośrednio odczytać z samej szansy wygrania pojedynczej ręki.

P(zysku) w tabelach to prawdopodobieństwo otrzymane **przy kontynuacji optymalizującej EV**; nie jest to osobno rozwiązana polityka maksymalizująca samo P(zysku). To dwa inne zadania optymalizacyjne.

## Spis arkuszy

| Arkusz | Co przedstawia |
|---|---|
| `01_Parameters` | Reguły i ograniczenia |
| `02_Card_Probability` | Rozkład wartości następnej karty |
| `03_Transition_Matrix` | Przejścia hard hand po dobraniu pojedynczej karty |
| `04_Dealer_Distribution` | Warunkowe końcowe wyniki dealera 17–21/bust; prawdopodobieństwo naturalnego BJ |
| `05_Hard_Hands` | Macierz decyzja + EV dla sum hard (na przykładach dwóch kart) |
| `06_Soft_Hands` | Analogiczna macierz soft hands |
| `07_Pairs` | Porównanie Hit, Stand, Double i Split dla par |
| `08_Stand` | Rozkład zysku/straty i EV stand |
| `09_Hit` | Rozkład po hit i dalszych decyzjach optymalnych |
| `10_Split` | Dwuręczne wypłaty, wariancja i EV split |
| `11_Double` | Wypłaty po double i obowiązkowym stand |
| `12_EV_Comparison` | **550 dokładnych początkowych sytuacji**: 55 nieuporządkowanych par rang × 10 kart dealera |
| `13_Optimal_Strategy` | Optymalna decyzja dla każdego stanu początkowego |
| `14_Draw_Depth` | Prawdopodobieństwa bustu przy **wymuszonych** 1–7 dobraniach, bez decyzji stand |
| `15_Hand_Calculator` | Wybór konkretnej pary i karty krupiera → wyniki z `12_EV_Comparison` |
| `16_Methodology` | Słownik matematyczny i równania rekurencyjne |

### Uwaga dotycząca `05_Hard_Hands` i `06_Soft_Hands`

W tych dwóch arkuszach sumarycznych nie każda suma odpowiada tylko jednej ręce startowej. Jest więc pokazany reprezentatywny **dwukartowy** przypadek o danej sumie, a split jest wyłączony z porównania w macierzy sum. Do ścisłego sprawdzenia konkretnego składu ręki służą `12_EV_Comparison` i `15_Hand_Calculator`. Dodatkowo po rozpoczęciu rozdania dostępność Double może już nie obowiązywać; odpowiednia polityka kontynuacji jest rozstrzygana rekurencyjnie w silniku.

## Matematyka w skrócie

Zdefiniujmy `p(c)` jako rozkład kart i `D_u(d)` jako rozkład końcowej ręki krupiera po warunku „brak BJ krupiera” (jeżeli stosowany jest peek). Użyteczność pojedynczej ręki wynosi `+1`, `0`, `−1`, a po Double odpowiednio `+2`, `0`, `−2`.

```text
EV_Stand(s,u)  = Σ_d D_u(d) · payoff(s,d)
EV_Hit(s,u)    = Σ_c p(c) · max_a EV_a(next(s,c),u)
EV_Double(s,u) = Σ_c p(c) · 2·payoff(next(s,c),dealer)
V(s,u)         = max(EV_Stand, EV_Hit, EV_Double, EV_Split)
```

Dla rozkładu wypłat po splicie nie należy zakładać niezależności wyników obu rąk bezwarunkowo: obie grają przeciw temu samemu dealerowi. Najpierw warunkujemy na jego wynik `d`, liczymy splot rozkładów wyników dwóch rąk, a potem sumujemy po `d`:

```text
P(X_split=x) = Σ_d D_u(d) · Σ_(x1+x2=x) P(X1=x1|d)P(X2=x2|d)
```

Dla zwykłego stanu wejściowego (nie-naturalnego):

```text
EV_przed_peek = −P(BJ_krupiera) + (1−P(BJ_krupiera))·EV_po_peek
```

Opis warunkowania, wyjątków i innych formuł jest w `Mathematical_Methodology.pdf`.

## Sprawdzenie i odtwarzalność

Z katalogu `Blackjack_Mathematical_Model`:

```bash
python Python/validation.py
python Python/build_workbook.py
```

Testy sprawdzają m.in. sumowanie prawdopodobieństw do 1, legalność splitów, zgodność EV z rozkładem wyniku, poprawność peek, właściwą obsługę wspólnego krupiera oraz przypadki intuicyjne (split 8+8 vs 6; stand 10+10 vs 6). Generator arkusza wymaga `artifact_tool`; silnik i testy korzystają wyłącznie ze standardowej biblioteki Pythona.

## Ograniczenia i kolejne wersje

1. **Brak resplitów**. Pełny model do 4 rąk wymaga jawnego śledzenia reguł i ograniczeń kolejnych splitów. Nie wolno zastępować go automatycznie podwajaniem EV dwóch identycznych rąk.
2. **Brak skończonego shoe** i zależności od kart już wyjętych z talii. To nie jest narzędzie do liczenia kart.
3. **Brak surrender/insurance** i szczególnych odmian zasad stołu (np. ENHC, H17, 6:5).
4. **Brak bankrolla w stanie decyzyjnym**. Stawka na split/double jest zawsze dostępna w matematycznym modelu.
5. **Brak modelu zmienności EV przy zmianie zasad w samej komórce Excel**. Dane są generowane w Pythonie, a `12_EV_Comparison` zawiera formuły porównujące akcje.
6. **„Wygrana rozdania” przy splicie** oznacza *dodatni łączny zysk netto*, nie wygraną dowolnej pojedynczej ręki.
7. **Nie obejmuje strategii dla stanu po dowolnej liczbie już dobranych kart w samym kalkulatorze Excel**; silnik DP oblicza takie stany w trakcie rekursji.

## Przykład interpretacyjny

Dla `8+8` przeciwko `6` w modelu referencyjnym Split ma większą wartość oczekiwaną niż Stand/Hit. Dla `10+10` przeciwko `6` zwykle lepszy jest Stand. To nie są arbitralne reguły tabelki „basic strategy”, tylko wyniki maksymalizacji EV przy wskazanych zasadach.

**Zastosowanie:** edukacja, analiza teorii decyzji i prawdopodobieństwa. Nie jest to gwarancja zysku ani rekomendacja finansowa; standardowy blackjack pozostaje grą o przewadze kasyna przy przeciętnej strategii gracza.
