# Používá generate_tasks.py — placeholdery nahradí generátor.
"""Hodnotitel známkovaného úkolu: čtyři třídy, dědičnost a složení."""

from __future__ import annotations

import ast
import io
import traceback
from contextlib import redirect_stdout
from pathlib import Path

STUDENT_FILE = "__STUDENT_FILE__"
PRAVIDLA = __PRAVIDLA__

MIN_ATRIBUTY = int(PRAVIDLA.get("min_atributy", 3))
METODY = [str(name) for name in (PRAVIDLA.get("metody") or ["__str__"])]
NEPOCITAT = {"__init__", "__str__"}


def comment(text: str) -> None:
    print(f"Comment :=>> {text}")


def section(ok: bool, name: str) -> None:
    znacka = "OK" if ok else "CHYBA"
    print(f"Comment :=>>-{znacka}: {name}")


def _klic(name: str) -> str:
    return "".join(ch for ch in str(name).lower() if ch.isalnum())


def _tridy(tree: ast.AST) -> list[ast.ClassDef]:
    return [node for node in tree.body if isinstance(node, ast.ClassDef)]


def _metody(cls: ast.ClassDef) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    return [
        node
        for node in cls.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]


def _jen_self(method: ast.FunctionDef) -> bool:
    args = method.args
    names = [arg.arg for arg in args.posonlyargs]
    names += [arg.arg for arg in args.args]
    return (
        names == ["self"]
        and not args.kwonlyargs
        and args.vararg is None
        and args.kwarg is None
    )


def _uzly_tela(fn: ast.FunctionDef):
    stack = list(fn.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


def _sbirej_atribut(target: ast.AST, found: set[str]) -> None:
    if (
        isinstance(target, ast.Attribute)
        and isinstance(target.value, ast.Name)
        and target.value.id == "self"
        and not target.attr.startswith("_")
    ):
        found.add(target.attr)
        return
    if isinstance(target, (ast.Tuple, ast.List)):
        for item in target.elts:
            _sbirej_atribut(item, found)


def _prirazene(fn: ast.FunctionDef) -> set[str]:
    found: set[str] = set()
    for node in _uzly_tela(fn):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                _sbirej_atribut(target, found)
        elif isinstance(node, ast.AnnAssign):
            _sbirej_atribut(node.target, found)
        elif isinstance(node, ast.AugAssign):
            _sbirej_atribut(node.target, found)
    return found


def _zaklady(cls: ast.ClassDef) -> tuple[list[str], bool]:
    names: list[str] = []
    ok = True
    for base in cls.bases:
        if isinstance(base, ast.Name):
            names.append(base.id)
        elif isinstance(base, ast.Attribute):
            names.append(base.attr)
        else:
            ok = False
    return names, ok


def _vola_init_rodice(fn: ast.FunctionDef, rodice: set[str]) -> bool:
    for node in _uzly_tela(fn):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr != "__init__":
            continue
        value = node.func.value
        if (
            isinstance(value, ast.Call)
            and isinstance(value.func, ast.Name)
            and value.func.id == "super"
        ):
            return True
        if isinstance(value, ast.Name) and value.id in rodice:
            return True
    return False


def _atributy_tridy(
    cls: ast.ClassDef, by_name: dict[str, ast.ClassDef], seen: set[str]
) -> set[str]:
    if cls.name in seen:
        return set()
    seen.add(cls.name)
    inity = [method for method in _metody(cls) if method.name == "__init__"]
    if len(inity) != 1 or not isinstance(inity[0], ast.FunctionDef):
        return set()
    found = _prirazene(inity[0])
    zaklady, _ok = _zaklady(cls)
    rodice = {name for name in zaklady if name in by_name}
    if rodice and _vola_init_rodice(inity[0], rodice):
        for name in rodice:
            found |= _atributy_tridy(by_name[name], by_name, seen)
    return found


def _telo(method: ast.AST) -> str:
    body = list(method.body)
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    return "|".join(ast.dump(stmt) for stmt in body)


def _je_zakazana(name: str) -> bool:
    key = _klic(name)
    exact = {_klic(item) for item in (PRAVIDLA.get("zakazane") or [])}
    if key in exact:
        return True
    for stem in PRAVIDLA.get("zakazane_obsahuje") or []:
        token = _klic(stem)
        if token and token in key:
            return True
    return False


def _mapa_metod(cls: ast.ClassDef) -> dict[str, ast.AST]:
    return {method.name: method for method in _metody(cls)}


def _zkontroluj_metody_potomku(info: dict) -> list[str]:
    rodic = _mapa_metod(info["tridy"][info["rodic"]])
    chyby: list[str] = []
    vlastni: list[str] = []
    pretizene: list[str] = []
    for jmeno in info["potomci"]:
        dite = _mapa_metod(info["tridy"][jmeno])
        sve = [
            name
            for name in dite
            if name not in NEPOCITAT and name not in rodic
        ]
        kopie: list[str] = []
        jina: list[str] = []
        for name, method in dite.items():
            if name in NEPOCITAT or name not in rodic:
                continue
            if _telo(method) == _telo(rodic[name]):
                kopie.append(name)
            else:
                jina.append(name)
        if not sve:
            chyby.append(
                f"Třída {jmeno} musí mít vlastní metodu, kterou rodič nemá. "
                "__init__ a __str__ se nepočítají."
            )
        else:
            vlastni.append(f"{jmeno}.{sve[0]}")
        if not jina:
            if kopie:
                chyby.append(
                    f"Třída {jmeno} metodu {kopie[0]} jen kopíruje od rodiče. "
                    "Přetížená metoda má stejné jméno a jiné tělo. "
                    "__init__ a __str__ se nepočítají."
                )
            else:
                chyby.append(
                    f"Třída {jmeno} musí přetížit jednu metodu rodiče. "
                    "Stejné jméno, jiné tělo. "
                    "__init__ a __str__ se nepočítají."
                )
        else:
            pretizene.append(f"{jmeno}.{jina[0]}")
    info["vlastni"] = vlastni
    info["pretizene"] = pretizene
    return chyby


def _zkontroluj_ast(tree: ast.AST) -> tuple[list[str], dict | None]:
    chyby: list[str] = []
    tridy = _tridy(tree)
    if len(tridy) != 4:
        chyby.append(
            f"V souboru musí být právě čtyři třídy, je jich {len(tridy)}."
        )
        return chyby, None

    for cls in tridy:
        if _je_zakazana(cls.name):
            chyby.append(
                f"Třída {cls.name} je z úkolů nebo příkladů této lekce. "
                "Zvolte jiné téma."
            )

    by_name: dict[str, ast.ClassDef] = {}
    for cls in tridy:
        if cls.name in by_name:
            chyby.append(f"Třída {cls.name} je v souboru víckrát.")
        by_name[cls.name] = cls
    if len(by_name) != 4:
        return chyby, None

    deti: dict[str, list[str]] = {}
    for cls in tridy:
        zaklady, primo = _zaklady(cls)
        if not primo:
            chyby.append(f"Třída {cls.name} musí dědit přímo ze jména rodiče.")
            continue
        if len(zaklady) > 1:
            chyby.append(f"Třída {cls.name} smí mít jen jednoho rodiče.")
            continue
        nase = [name for name in zaklady if name in by_name]
        if len(nase) == 1 and zaklady == nase:
            deti.setdefault(nase[0], []).append(cls.name)

    info: dict | None = None
    if len(deti) != 1:
        chyby.append(
            "Má být jeden rodič a právě dva potomci, kteří z něj přímo dědí. "
            "Čtvrtá třída do té dědičnosti nepatří."
        )
    else:
        rodic, potomci = next(iter(deti.items()))
        if len(potomci) != 2:
            chyby.append(
                f"Třída {rodic} má mít právě dva potomky, má {len(potomci)}."
            )
        else:
            zbytek = [
                name for name in by_name if name != rodic and name not in potomci
            ]
            info = {
                "rodic": rodic,
                "potomci": potomci,
                "ctvrta": zbytek[0],
                "tridy": by_name,
            }

    for cls in tridy:
        inity = [method for method in _metody(cls) if method.name == "__init__"]
        if len(inity) != 1 or not isinstance(inity[0], ast.FunctionDef):
            chyby.append(f"Třída {cls.name} musí mít právě jeden __init__.")
            continue
        hlavicka = [arg.arg for arg in inity[0].args.posonlyargs]
        hlavicka += [arg.arg for arg in inity[0].args.args]
        if not hlavicka or hlavicka[0] != "self":
            chyby.append(f"__init__ třídy {cls.name} musí začínat parametrem self.")
        nalezene = _atributy_tridy(cls, by_name, set())
        if len(nalezene) < MIN_ATRIBUTY:
            vypis = ", ".join(sorted(nalezene)) or "žádný"
            chyby.append(
                f"Třída {cls.name} má v __init__ {len(nalezene)} atributů ({vypis}). "
                f"Potřeba jsou aspoň {MIN_ATRIBUTY}. "
                "Počítá se self.jmeno a to, co potomek převezme přes super().__init__()."
            )

    for name in METODY:
        nalezene = [
            cls.name
            for cls in tridy
            if any(
                isinstance(method, ast.FunctionDef)
                and method.name == name
                and not method.decorator_list
                and _jen_self(method)
                for method in _metody(cls)
            )
        ]
        if not nalezene:
            chyby.append(
                f"Alespoň jedna třída musí mít metodu {name}(self) "
                "bez dalšího parametru a bez dekorátoru."
            )

    if info is not None:
        chyby.extend(_zkontroluj_metody_potomku(info))
    return chyby, info


def _instrumentuj(tree: ast.AST) -> None:
    for cls in _tridy(tree):
        for method in _metody(cls):
            if method.name != "__init__" or not isinstance(method, ast.FunctionDef):
                continue
            call = ast.Expr(
                value=ast.Call(
                    func=ast.Name(id="_vpl_sleduj", ctx=ast.Load()),
                    args=[ast.Name(id="self", ctx=ast.Load())],
                    keywords=[],
                )
            )
            method.body.insert(0, call)
    ast.fix_missing_locations(tree)


def _verejne(obj: object) -> list[str] | None:
    try:
        data = vars(obj)
    except TypeError:
        return None
    return [key for key in data if not str(key).startswith("_")]


def _najdi_cizi(
    value: object, ids: set[int], vlastni_id: int, seen: set[int], depth: int = 0
) -> object | None:
    if depth > 6 or id(value) in seen:
        return None
    seen.add(id(value))
    if id(value) in ids and id(value) != vlastni_id:
        return value
    if isinstance(value, dict):
        polozky = list(value.keys()) + list(value.values())
    elif isinstance(value, (list, tuple, set, frozenset)):
        polozky = list(value)
    else:
        return None
    for item in polozky:
        found = _najdi_cizi(item, ids, vlastni_id, seen, depth + 1)
        if found is not None:
            return found
    return None


def _slozeni(
    registry: list[object], info: dict
) -> tuple[object, str, object] | None:
    ids = {id(obj) for obj in registry}
    drzitele = {info["rodic"], *info["potomci"]}
    ctvrta = info["ctvrta"]
    for owner in registry:
        if type(owner).__name__ not in drzitele:
            continue
        try:
            atributy = vars(owner)
        except TypeError:
            continue
        for key, value in atributy.items():
            if str(key).startswith("_"):
                continue
            found = _najdi_cizi(value, ids, id(owner), set())
            if found is not None and type(found).__name__ == ctvrta:
                return owner, str(key), found
    return None


def _definovano_u_nas(obj: object, jmeno: str, jmena: set[str]) -> bool:
    for cls in type(obj).__mro__:
        if cls.__name__ in jmena and jmeno in cls.__dict__:
            return True
    return False


def _zkontroluj_beh(source: str, info: dict) -> list[str]:
    zaznamy: list[object] = []

    def _vpl_sleduj(self: object) -> None:
        zaznamy.append(self)

    vstup = {"zbyva": 40}

    def _vpl_input(prompt: str = "") -> str:
        if vstup["zbyva"] <= 0:
            raise EOFError("EOF when reading a line")
        vstup["zbyva"] -= 1
        return "0"

    tree = ast.parse(source)
    _instrumentuj(tree)
    namespace = {
        "__name__": "__main__",
        "_vpl_sleduj": _vpl_sleduj,
        "input": _vpl_input,
    }
    try:
        with redirect_stdout(io.StringIO()):
            exec(compile(tree, STUDENT_FILE, "exec"), namespace, namespace)
    except Exception as exc:
        last = traceback.format_exception_only(type(exc), exc)[-1].strip()
        return [f"Program spadl při spuštění: {last}"]

    chyby: list[str] = []
    jmena = {info["rodic"], info["ctvrta"], *info["potomci"]}
    registry = [obj for obj in zaznamy if type(obj).__name__ in jmena]
    vytvorene = {type(obj).__name__ for obj in registry}
    for name in info["potomci"]:
        if name not in vytvorene:
            chyby.append(f"Při spuštění musí vzniknout instance třídy {name}.")
    if info["ctvrta"] not in vytvorene:
        chyby.append(
            f"Při spuštění musí vzniknout instance čtvrté třídy {info['ctvrta']}."
        )

    for obj in registry:
        atributy = _verejne(obj)
        if atributy is None:
            chyby.append(
                f"Třída {type(obj).__name__} musí mít obyčejné atributy self.jmeno."
            )
            continue
        if len(atributy) < MIN_ATRIBUTY:
            chyby.append(
                f"Instance {type(obj).__name__} má {len(atributy)} atributů, "
                f"potřeba jsou aspoň {MIN_ATRIBUTY}."
            )

    vazba = _slozeni(registry, info)
    if vazba is None:
        chyby.append(
            f"Instance čtvrté třídy {info['ctvrta']} musí být atributem "
            "rodiče nebo potomka. Uložte objekt, ne třídu. "
            "Seznam objektů se počítá."
        )
    else:
        info["slozeni"] = vazba

    for name in METODY:
        volano = 0
        for obj in registry:
            if not _definovano_u_nas(obj, name, jmena):
                continue
            volano += 1
            metoda = getattr(obj, name)
            try:
                with redirect_stdout(io.StringIO()):
                    vysledek = metoda()
            except Exception as exc:
                last = traceback.format_exception_only(type(exc), exc)[-1].strip()
                chyby.append(
                    f"{type(obj).__name__}.{name}() spadlo: {last}"
                )
                continue
            if name == "__str__":
                if not isinstance(vysledek, str) or not vysledek.strip():
                    chyby.append(
                        f"{type(obj).__name__}.__str__() má vracet neprázdný text."
                    )
        if volano == 0:
            chyby.append(
                f"Metoda {name} musí být na objektu, který při spuštění vznikne "
                "(klidně zděděná od rodiče)."
            )
    return chyby


def _uspech(info: dict) -> None:
    section(True, "Čtyři třídy, dědičnost, složení, atributy a metody")
    comment(
        f"Rodič {info['rodic']}, potomci {' a '.join(info['potomci'])}, "
        f"další třída {info['ctvrta']}."
    )
    if info.get("vlastni"):
        comment("Vlastní metody: " + ", ".join(info["vlastni"]) + ".")
    if info.get("pretizene"):
        comment("Přetížené metody: " + ", ".join(info["pretizene"]) + ".")
    vazba = info.get("slozeni")
    if vazba is not None:
        owner, key, found = vazba
        comment(
            f"Složení: {type(owner).__name__}.{key} drží {type(found).__name__}."
        )


def main() -> None:
    student = Path(STUDENT_FILE)
    if not student.is_file():
        comment(f"Chybí soubor {STUDENT_FILE}.")
        print("Grade :=>> 0")
        return
    try:
        source = student.read_text(encoding="utf-8-sig")
    except UnicodeError:
        comment(f"Soubor {STUDENT_FILE} musí být v kódování UTF-8.")
        print("Grade :=>> 0")
        return
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        comment(f"Soubor nejde spustit: {exc.msg} (řádek {exc.lineno}).")
        print("Grade :=>> 0")
        return

    chyby, info = _zkontroluj_ast(tree)
    if chyby or info is None:
        for text in dict.fromkeys(chyby):
            section(False, text)
        comment("Dokud struktura nesedí, spuštění se nehodnotí.")
        print("Grade :=>> 0")
        return
    beh = _zkontroluj_beh(source, info)
    if beh:
        for text in dict.fromkeys(beh):
            section(False, text)
        print("Grade :=>> 0")
        return
    _uspech(info)
    print("Grade :=>> 100")


if __name__ == "__main__":
    main()
