# Kto najlepiej dryblował na Mistrzostwach Świata 2022?

Analiza wszystkich zdarzeń dryblingów (`type.name == "Dribble"`) z 64 meczów MŚ 2022 w Katarze na podstawie otwartych danych **StatsBomb Open Data** (`competition_id = 43`, `season_id = 106`).

## Struktura projektu

- `src/fetch_data.py` — pobieranie i lokalne buforowanie plików JSON (`data/matches_43_106.json` oraz `data/events/{match_id}.json`), dzięki czemu kolejne uruchomienia działają całkowicie lokalnie z cache.
- `src/process_data.py` — ekstrakcja dryblingów, dokładne wyliczanie minut gry z `Starting XI`, `Substitution` oraz czerwonych/drugich żółtych kartek (z wykluczeniem serii rzutów karnych w okresie 5 i uwzględnieniem doliczonego czasu w okresach 1–4), statystyki na 90 minut, podział na tercje boiska oraz 95% przedziały ufności Wilsona.
- `src/visualize.py` — wykres punktowy (próby/90 min vs skuteczność), mapa boiska wybranego zawodnika oraz porównanie tercji boiska z przedziałami ufności Wilsona.
- `main.py` — główny skrypt uruchamiający cały potok, zapisujący tabele CSV oraz wykresy PNG do folderu `output/`.

## Uruchomienie

```bash
python main.py
```

Opcjonalnie można zmienić minimalny próg prób albo zawodnika dla mapy boiska:

```bash
python main.py --min-attempts 10 --player "Lionel Andrés Messi Cuccittini"
```

## Najważniejsze wyniki (min. 10 prób, N = 40 zawodników)

| Zawodnik | Drużyna | Pozycja | Minuty | Próby | Udane | Skuteczność | Próby / 90 | Udane / 90 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Kylian Mbappé | Francja | Left Wing | 691.2 | 50 | 30 | 60.0% | 6.51 | 3.91 |
| Lionel Messi | Argentyna | Right Center Forward | 791.2 | 36 | 26 | 72.2% | 4.09 | 2.96 |
| Jamal Musiala | Niemcy | Center Attacking Midfield | 283.5 | 33 | 22 | 66.7% | 10.48 | 6.98 |
| Ángel Di María | Argentyna | Left Wing | 327.4 | 29 | 18 | 62.1% | 7.97 | 4.95 |
| Kingsley Coman | Francja | Right Wing | 217.6 | 12 | 11 | 91.7% | 4.96 | 4.55 |
| Mohammed Kudus | Ghana | Left Center Midfield | 270.1 | 15 | 11 | 73.3% | 5.00 | 3.66 |
| Azzedine Ounahi | Maroko | Right Center Midfield | 614.2 | 12 | 10 | 83.3% | 1.76 | 1.47 |

## Wizualizacje

### 1. Próby na 90 minut kontra skuteczność
![Próby na 90 min vs skuteczność](output/dribble_scatter.png)

### 2. Mapa dryblingów lidera wolumenu: Kylian Mbappé
![Mapa dryblingów Kyliana Mbappé](output/pitch_map_mbappe.png)

### 3. Skuteczność w trzech tercjach boiska (95% CI Wilsona)
![Skuteczność w tercjach boiska](output/thirds_wilson_ci.png)

## 3 wnioski z analizy

1. **Wolumen vs efektywność zależy od roli na boisku — i daje dwóch różnych „najlepszych” dryblerów.**  
   W całym turnieju najwięcej udanych dryblingów zaliczył **Kylian Mbappé** (**30/50**, 60.0% w 691.2 min), ale w przeliczeniu na 90 minut bezkonkurencyjny był **Jamal Musiala** (**10.48 prób/90** i **6.98 udanych/90** przy 66.7% skuteczności), mimo że Niemcy odpadli po fazie grupowej. Z kolei **Lionel Messi** łączył duży wolumen z bardzo wysoką celnością (**26/36**, **72.2%**), a wśród graczy z co najmniej 10 próbami najwyższą skuteczność miał **Kingsley Coman** (**11/12**, **91.7%**, głównie jako rezerwowy).

2. **Im bliżej bramki rywala, tym trudniej utrzymać skuteczność — różnica między tercjami jest statystycznie wyraźna.**  
   Spośród **1793** wszystkich dryblingów na MŚ 2022 ponad połowa (**907**, 50.6%) miała miejsce w tercji atakującej (x ∈ [80, 120]), gdzie skuteczność wyniosła **47.2%** (95% CI Wilsona: **44.0%–50.4%**). W tercji środkowej skuteczność wzrosła do **55.9%** (365/653, CI: **52.1%–59.7%**), a w defensywnej do **61.8%** (144/233, CI: **55.4%–67.8%**). Przedziały ufności tercji atakującej oraz pozostałych dwóch tercji w ogóle na siebie nie nachodzą, co potwierdza rosnącą presję obrońców pod własnym polem karnym.

3. **Przedziały ufności Wilsona demaskują złudzenie „100%” na małych próbach strefowych.**  
   Przy podziale czołowych dryblerów na tercje boiska widać ogromną szerokość przedziałów ufności dla małych próbek: np. **3/3 (100%)** Messiego w tercji defensywnej ma 95% przedział ufności **[43.9%, 100.0%]**, a **1/2 (50%)** Di Maríi obejmuje od **9.5% do 90.5%**. Oznacza to, że bez przedziałów ufności (lub progu prób) łatwo nadinterpretować pojedyncze akcje w danej strefie jako trwałą przewagę umiejętności.

## Ograniczenie analizy

- **Brak kontekstu taktycznego i „wartości dodanej” po dryblingu oraz krótki horyzont turniejowy:**  
  Turniej reprezentacyjny to maksymalnie 3–7 meczów na zawodnika (np. tylko ~283 min Musiali przeciwko trzem rywalom), więc wyniki są wrażliwe na klasę przeciwnika i próbkę minut. Ponadto sama definicja `Dribble == Complete` w danych zdarzeniowych nie rozróżnia dryblingu w bocznej strefie bez dalszego zagrożenia od minięcia rywala prowadzącego bezpośrednio do strzału, wejścia w pole karne albo wywalczenia rzutu wolnego — do pełnej oceny jakości dryblingu należałoby połączyć go z oczekiwanym zagrożeniem (xT) lub kolejnym zdarzeniem w posiadaniu (`Carry`, `Pass`, `Shot`).
