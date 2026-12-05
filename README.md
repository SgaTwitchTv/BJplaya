# BJplaya

Lokalny stół do ręcznego prowadzenia rozdania blackjacka. Interfejs React i TypeScript korzysta bezpośrednio z deterministycznego silnika w Pythonie. Przy każdym ruchu pokazuje wartość oczekiwaną oraz prawdopodobieństwa zysku, remisu finansowego i straty.

## Uruchomienie

W katalogu repozytorium, z Node.js 22.12+ i Pythonem 3.9+:

```sh
npm --prefix ui ci
npm --prefix ui run build
python serve.py
```

Otwórz [stół lokalny](http://127.0.0.1:8765). Backend korzysta z biblioteki standardowej Pythona. W trybie deweloperskim zostaw działający serwer Pythona i uruchom w drugim terminalu `npm --prefix ui run dev`. Serwer Vite przekazuje żądania API na port 8765.

Wprowadź dwie karty gracza i odkrytą kartę krupiera. Przy asie lub wartości 10 potwierdź wynik sprawdzenia blackjacka. Wybieraj faktycznie zagrane ruchy i dodawaj karty zgodnie z komunikatami. „Cofnij” pozwala poprawić ostatni wpis. Historia dotyczy bieżącej karty przeglądarki i resetuje się po odświeżeniu.

## Obliczenia

`POST /api/round` przyjmuje tablicę kolejnych rang i ruchów, np. `["8","8","6","Split","3"]`. Serwer odtwarza stan, sprawdza legalność ruchów i zwraca rekomendację dla aktywnej ręki. Dozwolone zdarzenia obejmują rangi A–K, ruchy Hit, Stand, Double i Split oraz wyniki sprawdzenia blackjacka clear i blackjack. Obliczenia decyzji po sprawdzeniu są warunkowe względem braku blackjacka krupiera. Ruch Split opisuje wynik obu rąk łącznie. Podczas gry po splicie tabela ocenia aktualnie rozgrywaną rękę. Rozliczenie końcowe obejmuje wszystkie stawki.

Reguły i arkusz referencyjny opisano w [dokumentacji modelu](Blackjack_Mathematical_Model/README.md).

## Weryfikacja

```sh
python Blackjack_Mathematical_Model/Python/validation.py
python Blackjack_Mathematical_Model/Python/test_table.py
```
