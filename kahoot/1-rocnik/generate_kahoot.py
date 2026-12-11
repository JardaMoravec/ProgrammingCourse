"""Vygeneruje dva Kahoot kvízy (CSV + XLSX) pro 1. ročník, lekce 01–12."""

from __future__ import annotations

import csv
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent

HEADERS = [
    "Question",
    "Answer 1",
    "Answer 2",
    "Answer 3",
    "Answer 4",
    "Time limit (sec)",
    "Correct answer(s)",
]

# Otázky <= 95 znaků, odpovědi <= 60 znaků (limity Kahoot šablony).
TEST1 = [
    (
        "Co je programování?",
        "Psaní příkazů pro počítač",
        "Jen malování webu",
        "Oprava hardwaru",
        "Psaní ve Wordu",
        20,
        "1",
    ),
    (
        "Python je hlavně:",
        "Interpretovaný jazyk",
        "Jen pro hry",
        "Jazyk pro Excel makra",
        "Assembly",
        20,
        "1",
    ),
    (
        "Odsazení v Pythonu:",
        "Určuje blok kódu",
        "Je jen pro vzhled",
        "Se nepoužívá",
        "Nahrazuje dvojtečku",
        20,
        "1",
    ),
    (
        "Proměnná v Pythonu je:",
        "Jméno odkazující na hodnotu",
        "Vždy pevný typ",
        "Jen celé číslo",
        "Soubor na disku",
        20,
        "1",
    ),
    (
        "Který název proměnné je OK?",
        "pocet_bodu",
        "2pocet",
        "pocet-bodu",
        "class",
        20,
        "1",
    ),
    ("Výsledek 7 // 2 je:", "3", "3.5", "1", "0", 20, "1"),
    (
        "Operátor % znamená:",
        "Zbytek po dělení",
        "Procenta",
        "Mocninu",
        "Dělení float",
        20,
        "1",
    ),
    ("Výsledek 2 + 3 * 4 je:", "14", "20", "24", "9", 20, "1"),
    (
        "Funkce input() vrací:",
        "Vždy text (str)",
        "Vždy int",
        "Vždy float",
        "Typ podle vstupu",
        20,
        "1",
    ),
    (
        "Jak načtete celé číslo?",
        "int(input(...))",
        "input(int(...))",
        "float(input(...))",
        "str(input(...))",
        20,
        "1",
    ),
    ("Typ hodnoty 3.14 je:", "float", "int", "str", "bool", 20, "1"),
    (
        'Výsledek "5" + "3" je:',
        '"53"',
        "8",
        "Chyba",
        "35",
        20,
        "1",
    ),
]

TEST2 = [
    ("Výsledek 5 == 5 je:", "True", "False", "5", "None", 20, "1"),
    ("Operátor nerovnosti je:", "!=", "<>", "=!", "==!", 20, "1"),
    ("True and False dá:", "False", "True", "None", "Chybu", 20, "1"),
    ("True or False dá:", "True", "False", "None", "0", 20, "1"),
    (
        "K čemu je if?",
        "Větvení podle podmínky",
        "Opakování kódu",
        "Načítání souboru",
        "Import modulu",
        20,
        "1",
    ),
    (
        "elif se vyhodnotí:",
        "Když předchozí if/elif neplatil",
        "Vždy jako první",
        "Jen po else",
        "Nikdy",
        20,
        "1",
    ),
    (
        "Blok pod if musí být:",
        "Odsazený",
        "Na stejném řádku",
        "Bez dvojtečky",
        "V závorce {}",
        20,
        "1",
    ),
    (
        "Vnořená podmínka je:",
        "if uvnitř jiného if",
        "Dva and vedle sebe",
        "Cyklus ve funkci",
        "Import ve třídě",
        20,
        "1",
    ),
    (
        "SyntaxError vzniká:",
        "Před spuštěním (špatný zápis)",
        "Jen při dělení nulou",
        "Jen u input()",
        "Nikdy v Pythonu",
        20,
        "1",
    ),
    (
        'int("abc") typicky vyhodí:',
        "ValueError",
        "SyntaxError",
        "NameError",
        "TypeError",
        20,
        "1",
    ),
    (
        "try/except slouží k:",
        "Odchycení výjimky za běhu",
        "Zrychlení programu",
        "Odsazení kódu",
        "Vytvoření proměnné",
        20,
        "1",
    ),
    (
        "while opakuje tělo:",
        "Dokud podmínka platí",
        "Přesně 10×",
        "Jen jednou",
        "Dokud není SyntaxError",
        20,
        "1",
    ),
    (
        "break v cyklu:",
        "Ukončí cyklus ihned",
        "Přeskočí jedno opakování",
        "Smaže proměnnou",
        "Restartuje program",
        20,
        "1",
    ),
    (
        "Nekonečný while hrozí, když:",
        "Podmínka nikdy nepřestane platit",
        "Použijete if",
        "Použijete print",
        "Máte try/except",
        20,
        "1",
    ),
]

# Těžší varianta: chytáky, predikce výstupu, časté omyly (stále lekce 01–12).
# Správná odpověď je záměrně na různých pozicích.
TEST3 = [
    (
        "Co vypíše: print(10 / 4)",
        "2",
        "2.5",
        "2.0 a zbytek 2",
        "Chybu",
        30,
        "2",
    ),
    (
        "Co vypíše: print(10 // 4)",
        "2.5",
        "2",
        "0",
        "10.4",
        30,
        "2",
    ),
    (
        "Co vypíše: print(2 ** 3 ** 2)?",
        "64",
        "512",
        "12",
        "36",
        30,
        "2",
    ),
    (
        'x = 5; x = "ahoj". Typ x je pak:',
        "int",
        "str",
        "bool",
        "Chyba — typ nejde měnit",
        30,
        "2",
    ),
    (
        'Co udělá: int("3.14")',
        "Vrátí 3",
        "Vrátí 3.14",
        "ValueError",
        "Vrátí 314",
        30,
        "3",
    ),
    (
        "Výsledek: True or False and False",
        "False",
        "True",
        "None",
        "Chyba",
        30,
        "2",
    ),
    (
        "Výsledek: not (3 < 2)",
        "False",
        "True",
        "3",
        "None",
        30,
        "2",
    ),
    (
        "x = 5. Která podmínka je True?",
        "x = 5",
        "x == 5",
        "x === 5",
        "x equals 5",
        30,
        "2",
    ),
    (
        "if 0: print(\"A\") else: print(\"B\")",
        "A",
        "B",
        "Nic",
        "Chyba",
        30,
        "2",
    ),
    (
        "Po if/elif — else se provede:",
        "Vždy",
        "Jen když nic výše neplatilo",
        "Jen s and",
        "Nikdy u čísel",
        30,
        "2",
    ),
    (
        "Která výjimka: 5 / 0",
        "ValueError",
        "SyntaxError",
        "ZeroDivisionError",
        "NameError",
        30,
        "3",
    ),
    (
        "except ValueError nechytí:",
        "int(\"x\")",
        "5 / 0",
        "float(\"1.5\") při chybě převodu",
        "Špatný text u int()",
        30,
        "2",
    ),
    (
        "n = 0; while n < 3: n += 1. Kolikrát tělo?",
        "0",
        "2",
        "3",
        "Nekonečně",
        30,
        "3",
    ),
    (
        "while True + break — else u while:",
        "Provede se vždy",
        "Po break se neprovede",
        "Nahradí break",
        "Běží místo try",
        30,
        "2",
    ),
    (
        "continue ve while:",
        "Ukončí celý cyklus",
        "Skočí na další opakování",
        "Smaže podmínku",
        "Vyhodí výjimku",
        30,
        "2",
    ),
    (
        'print("7" * 3) vypíše:',
        "21",
        "777",
        "7 7 7",
        "Chybu",
        30,
        "2",
    ),
]


def write_csv(path: Path, rows: list[tuple]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        writer.writerows(rows)


def col_letter(n: int) -> str:
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def write_xlsx(path: Path, rows: list[tuple]) -> None:
    sheet_rows = [HEADERS] + [list(r) for r in rows]
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        "<sheetData>",
    ]
    for r_idx, row in enumerate(sheet_rows, start=1):
        lines.append(f'<row r="{r_idx}">')
        for c_idx, val in enumerate(row, start=1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            text = escape(str(val))
            lines.append(f'<c r="{ref}" t="inlineStr"><is><t>{text}</t></is></c>')
        lines.append("</row>")
    lines += ["</sheetData>", "</worksheet>"]
    sheet = "\n".join(lines)

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Sheet1" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""

    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""

    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/workbook.xml", workbook)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/worksheets/sheet1.xml", sheet)


def check_limits(name: str, rows: list[tuple]) -> None:
    for i, row in enumerate(rows, 1):
        question, a1, a2, a3, a4, time_limit, _correct = row
        assert len(question) <= 95, f"{name} Q{i}: {len(question)} {question}"
        for answer in (a1, a2, a3, a4):
            assert len(answer) <= 60, f"{name} Q{i}: {len(answer)} {answer}"
        assert time_limit in {5, 10, 20, 30, 60, 120}


def main() -> None:
    check_limits("test1", TEST1)
    check_limits("test2", TEST2)
    check_limits("test3", TEST3)

    files = [
        ("01-zaklady-lekce-01-07", TEST1),
        ("02-rizeni-programu-lekce-08-12", TEST2),
        ("03-tezsi-lekce-01-12", TEST3),
    ]
    for stem, rows in files:
        write_csv(ROOT / f"{stem}.csv", rows)
        write_xlsx(ROOT / f"{stem}.xlsx", rows)
        print(f"OK {stem}: {len(rows)} otázek")


if __name__ == "__main__":
    main()
