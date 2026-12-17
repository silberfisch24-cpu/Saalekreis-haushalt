"""Startet ein Skript so, dass es gesperrte Tabellen nicht lesen kann (QA M4).

Gesperrt ist eine Tabelle, wenn die DB in `pruefung` eine Zeile pruef_art='Freigabe', ergebnis='nicht freigegeben',
bezug='Tabelle <name> (Planjahr <jahr>)' trägt (gesetzt von scripts/build_db.py, Konfiguration NICHT_FREI).
Ausnahmen stehen mit Begründung in tests/sperre_ausnahmen.csv (Skript; DB; Tabelle; Begründung; seit).

Aufruf (Repo-Root): python3 -I scripts/sperre.py <skript.py> [argumente …]
Liest das Skript eine gesperrte Tabelle ohne Ausnahme, bricht SQLite mit „not authorized“ ab (Exit-Code ≠ 0).
"""
import csv, pathlib, re, runpy, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUSNAHMEN = ROOT / "tests" / "sperre_ausnahmen.csv"
_connect = sqlite3.connect


def gesperrt(pfad):
    """Menge der gesperrten Tabellen einer DB (leer, wenn keine Prüftabelle)."""
    try:
        c = _connect(f"file:{pfad}?mode=ro", uri=True)
        rows = c.execute("SELECT bezug FROM pruefung WHERE pruef_art='Freigabe' AND ergebnis='nicht freigegeben'").fetchall()
        c.close()
    except sqlite3.Error:
        return set()
    return {m.group(1) for (b,) in rows if (m := re.match(r"Tabelle (\w+) ", b or ""))}


def ausnahmen(skript):
    if not AUSNAHMEN.exists():
        return set()
    with open(AUSNAHMEN, encoding="utf-8") as f:
        return {(r["db"], r["tabelle"]) for r in csv.DictReader((z for z in f if not z.startswith("#")), delimiter=";")
                if r["skript"] == skript}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    skript = pathlib.Path(sys.argv[1]).resolve()
    rel = skript.relative_to(ROOT).as_posix()
    erlaubt = ausnahmen(rel)

    def connect(database, *a, **kw):
        con = _connect(database, *a, **kw)
        name = pathlib.Path(str(database).split("?")[0].replace("file:", "")).name
        sperre = {t for t in gesperrt(pathlib.Path(str(database).split("?")[0].replace("file:", ""))) if (name, t) not in erlaubt}
        if sperre:
            def pruefe(aktion, a1, a2, db, quelle):
                if aktion == sqlite3.SQLITE_READ and a1 in sperre:
                    print(f"SPERRE: {rel} liest gesperrte Tabelle {a1} aus {name} (Ausnahme nur über tests/sperre_ausnahmen.csv)",
                          file=sys.stderr)
                    return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK
            con.set_authorizer(pruefe)
        return con

    sqlite3.connect = connect
    sys.argv = [str(skript)] + sys.argv[2:]
    runpy.run_path(str(skript), run_name="__main__")


if __name__ == "__main__":
    main()
