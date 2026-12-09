# CLAUDE.md — knowledge/recipes/

Książka przepisów: jeden plik = jeden przepis (`<slug>.md`), obok niego
opcjonalna historia prób (`<slug>.log.md`). Zasady dodawania przepisów
(jednostki, frontmatter, tagi, struktura pliku, manifest) są w `_index.md` —
ten plik ich nie zastępuje.

## Writers

| Źródło | Zapis | Warunki |
|---|---|---|
| Właściciel (ręcznie) | ✅ | Przepisy i historie, bez ograniczeń |
| B.O.M.B.U.R. | ✅ | Zadanie `recipe` — nowy przepis lub zmiana istniejącego, po zatwierdzeniu planu przez właściciela. Historie `<slug>.log.md` tylko dopisuje (patrz niżej) |
| Inne agenty | ❌ | Tylko odczyt |

## History files — `<slug>.log.md`

Historia prób i zmian jednego przepisu. Leży obok przepisu o tym samym slugu
(`pizza.md` → `pizza.log.md`).

Frontmatter (oprócz wymaganych pól brain/):

```yaml
type: recipe-log
recipe: <slug>          # slug przepisu, którego dotyczy historia
```

Zasady:
- Wpisy są **tylko dopisywane** — nigdy edytowane ani usuwane. Pomyłkę
  poprawia nowy wpis, który się do niej odnosi.
- Nowy wpis idzie na koniec pliku.

Format wpisu:

```markdown
## YYYY-MM-DD — co zmieniono

- **Wynik:** jak wyszło
- **Wniosek:** co z tego wynika
- **Następnym razem:** co zrobić inaczej
- **Zdjęcie:** ścieżka lub link (jeśli jest)
```

Linie Wynik / Wniosek / Następnym razem / Zdjęcie: pomijaj te, na które
właściciel nic nie powiedział — niczego się nie dopisuje od siebie.

## Makra

`kcal` i `protein_g` na porcję to **szacunek modelu** (bez bazy produktów,
bez wagi kuchennej) — przybliżenie ważniejsze niż precyzja co do grama.
Nie traktuj ich jako pomiaru.
