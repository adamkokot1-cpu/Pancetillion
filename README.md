# Pancetillion

Codzienny quiz w stylu Krillion o **Panceta Levels List** (Geometry Dash). Codziennie 5 pytań, 25 sekund na każde. Im bardziej niszowa poprawna odpowiedź, tym lepiej wysmażony bekon:

| Tier | Punkty |
|---|---|
| No bacon (brak odpowiedzi w 25 s) | 0 |
| Raw bacon | 10 |
| Medium bacon | 30 |
| Cooked bacon | 50–65 |
| Burnt bacon | 85 |
| Panceta (jedna, najbardziej niszowa) | 100 |

Dane pochodzą z [PLL+](https://pll-plus.levelslist.workers.dev/list), stan na 10.12.2026.

## Struktura

- `index.html` – gotowa gra (jeden plik, bez zależności poza fontem z Google Fonts). To ją serwuje Vercel.
- `src/data.py` – levele, gracze, victorsi i kraje z PLL+.
- `src/build.py` – układa pytania i liczy tiery.
- `src/template.html` – wygląd i logika gry (dane wstrzykiwane w miejsce `/*DATA*/`).
- `src/gen_bacon.py` – generator grafik bekonu (SVG), już wklejonych do szablonu.
- `src/make.py` – buduje `index.html`.

## Aktualizacja pytań

1. Zmień dane w `src/data.py` albo pytania w `src/build.py`.
2. Uruchom `python3 src/make.py`.
3. Zrób commit i push – Vercel sam wdroży nową wersję.
