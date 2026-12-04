---
id: 10-flask-pololetni-projekt
rocnik: 3
nazev: Flask — pololetní projekt
hodiny: 6
obtiznost: stredni
prerekvizity: [09-konfigurace-a-chyby]
cile:
  - Složíte jednu webovou aplikaci z lekcí 03–09
  - Navrhnete vlastní téma a strukturu stránek před kódem
  - Odevzdáte známkovaný pololetní projekt
---

# Flask — pololetní projekt

Lekce má **6 hodin** v rozvrhu (3 týdny × 2 h). Nová syntaxe
**nepřibývá** — skládáte lekce 03–09.

Formuláře, `request`, databáze a relace sem **nepatří**. To je od
[lekce 11](../11-formulare-a-request/lekce.md). Závěrečný projekt ročníku
(lekce 23–24) tohle **není**.

## Cíle lekce

- Ze zadání vypíšete stránky a routy **než** napíšete kód
- Složíte jeden web z lekcí 03–09
- Odevzdáte známkovaný pololetní projekt

## Rozvrh (3 týdny × 2 h)

| Hodiny | Co dělat |
|--------|----------|
| 1–2 | návrh tématu a stránek; učitel schválí téma; kostra složek |
| 3–4 | implementace rout, šablon, CSS, JS a obrázků |
| 5–6 | dokončení vzhledu, kontrola 404 a validita, odevzdání do AMOS |

Bez schváleného tématu v první hodině kód nepište.

## Mapa lekcí 03–09

| Lekce | V projektu musíte ukázat |
|-------|--------------------------|
| [03](../03-uvod-do-flasku/lekce.md) | `Flask(__name__)`, spuštění z kořene aplikace |
| [04](../04-routy-a-pohledy/lekce.md) | aspoň **pět** **statických** rout (včetně `/`) |
| [05](../05-sablony-jinja/lekce.md) | `render_template`, `{{ }}`, **tabulka** přes `{% for %}` |
| [06](../06-dedicnost-sablon/lekce.md) | `zaklad.html`, `{% extends %}`, `{% block %}` |
| [07](../07-staticke-soubory/lekce.md) | CSS, JS, favicon, aspoň **tři** obrázky, `alt` |
| [08](../08-dynamicke-url/lekce.md) | dynamická routa, **jen** `url_for`, 3+ položky |
| [09](../09-konfigurace-a-chyby/lekce.md) | `app.config`, `abort(404)`, vlastní `404.html` |

## Povinné součásti

Program musí splnit **vše**:

- **vlastní téma** (schválí učitel) — nesmí to být kopie z hodin
  (hasiči, planetárium, botanická zahrada, muzeum z úkolů)
- **statické routy** — aspoň **pět** pevných cest (včetně `/`)
- **dynamická routa** — `/…/<slug>` se seznamem **aspoň tří** položek
  a detailem
- **tabulka v šabloně** — na jedné stránce `<table>` vyplněná
  cyklem `{% for %}` (data z pohledu)
- **dědičnost šablon** — společný `zaklad.html`, potomci jen bloky
- **jednotné menu** — všechny hlavní stránky; je poznat aktuální stránku
- **různé `<title>`** — `{% block title %}` na každé stránce vlastní
- **odkazy výhradně přes `url_for`** — na routy i na `static/`
  (žádné natvrdo zapsané cesty)
- **CSS** ve `static/` — validní, smysluplná pravidla; vzhled jako
  **reálný web** (ne jen neupravený text)
- **JS** ve `static/` (aspoň jednoduchý skript napojený v základu)
- **favicon** ve `static/` napojený v základu
- **aspoň tři obrázky** ve `static/`; u `<img>` smysluplný **`alt`**
- **konfigurace** — `app.config["NAZEV"]` (nebo podobný klíč) a výpis
  v šabloně přes `{{ config.… }}`
- **404** — neznámý slug i neznámá cesta → vlastní šablona a stav 404
- **validní HTML** — uzavřené značky, smysluplná struktura (`lang`,
  nadpisy, odkazy), bez rozbitých šablon (`{{` ve výstupu)

**Bonus (nepovinné):** základní responsivita — čitelné i v užším okně.

Součástí hodnocení je:

- schválené téma a návrh stránek **před** kódem
- smysluplnost tématu a řešení
- validní HTML a CSS, vzhled jako reálný web
- dodržení `url_for` (natvrdo zapsané cesty = srážka)
- kvalita kódu (čitelnost, názvy, rozdělení šablon / static)
- přesné dodržení seznamu výše
- že kód umíte učiteli vysvětlit

Automatický Evaluate strukturu nehlídá — hodnotí **učitel**.

## Složky aplikace (vzor)

```tree
app.py
templates/
  zaklad.html
  index.html
  …
  404.html
static/
  styly.css
  skript.js
  favicon.svg   (nebo .png / .ico)
  obrazek1.png  (aspoň tři; .svg / .jpg / .png)
```

![Schéma: Python, šablony a static vedle sebe](diagramy/slozeni-aplikace.svg)

Menu, CSS, JS a společná hlavička patří **jen** do `zaklad.html`.
Potomci vyplní blok. Pohled renderuje potomka, ne základ.

→ připomínka struktury: `priklady/app.py`, `priklady/templates/` a `priklady/static/`

## Téma projektu

Téma je **vaše**, učitel ho schválí v první hodině. Musí dávat smysl
a splnit seznam v záložce **Úkoly**.

Obsah podle školního řádu: slušné, bez urážek, násilí, erotiky, drog,
zbraní a nenávisti.

Nápady, které nemusíte použít: půjčovna sportovních potřeb, klubová
knihovna deskových her, školní jídelníček (jen prohlížení), výletní
trasy, sbírka rostlin / minerálů.

## Časté chyby

| Chyba | Následek |
|-------|----------|
| hned kód bez návrhu stránek | chybí stránky, špatné routy |
| `href="/kontakt"` nebo `/static/…` natvrdo | srážka — jen `url_for` |
| CSS / JS / obrázek v `templates/` | Flask je nepodá jako `/static/…` |
| neznámý slug se stavem 200 | chybí `abort(404)` |
| všechno v jedné šabloně bez `extends` | chybí dědičnost |
| stejný `<title>` na všech stránkách | chybí blok title |
| `<img>` bez `alt` | srážka za HTML / přístupnost |
| méně než 3 položky u dynamické routy | nesplněné zadání |
| tabulka natvrdo v HTML bez `{% for %}` | chybí výpis z dat |
| prázdný CSS / JS jen kvůli povinnosti | špatná smysluplnost / kvalita |
| nevalidní HTML / rozbité CSS | srážka za vzhled a validitu |
| méně než 5 statických rout | nesplněné zadání |

## Shrnutí

| Pojem | Význam |
|-------|--------|
| pololetní projekt | jedna Flask aplikace z lekcí 03–09, známka |
| statická routa | pevná cesta (aspoň 5, včetně `/`) |
| dynamická routa | `/…/<slug>` + `url_for` |
| static | CSS, JS, obrázky |
| config | `app.config` + `{{ config.… }}` |

Známku určuje **učitel** (téma, návrh, smysluplnost, validní HTML/CSS,
vzhled, `url_for`, kvalita kódu, splnění seznamu, že kód umíte
vysvětlit). Responsivita je **bonus**.

## Co dál

→ [Lekce 11: Formuláře a objekt request](../11-formulare-a-request/lekce.md)
