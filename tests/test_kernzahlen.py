"""Abstimmsummen: Kernzahlen aus tests/kernzahlen.csv gegen DB bzw. Belegseite und gegen Berichte/Atlas (QA M3).

Aufruf (Repo-Root): python3 -I tests/test_kernzahlen.py   → Exit-Code 1 bei Abweichung oder verbotener Fundstelle.
"""
import csv, pathlib, re, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATEI = ROOT / "tests" / "kernzahlen.csv"
ERLAUBT = re.compile(r"S\. ?769|S27\(769\)|fehlerhaft|Druckfehler|geklärt", re.I)


def zeilen():
    with open(DATEI, encoding="utf-8") as f:
        return list(csv.DictReader((z for z in f if not z.startswith("#")), delimiter=";"))


def pruefen():
    fehler, ok = [], 0
    texte = [p for p in (ROOT / "analysen").rglob("*.md")] + [ROOT / "dashboard" / "index.html"]
    for k in zeilen():
        con = sqlite3.connect(f"file:{ROOT / 'db' / k['db']}?mode=ro", uri=True)
        if k["art"] == "db":
            r = con.execute(k["abfrage"]).fetchall()
            if len(r) != 1:
                fehler.append(f"{k['id']} {k['bezeichnung']}: Abfrage liefert {len(r)} Werte statt 1")
                continue
            ist, soll = r[0][0], float(k["wert"])
            if ist is None or abs(ist - soll) > float(k["toleranz"] or 0):
                fehler.append(f"{k['id']} {k['bezeichnung']}: DB {ist} ≠ Kernzahl {soll} ({k['dokument_id']} S. {k['seite']})")
                continue
        else:
            t = con.execute("SELECT text FROM seite WHERE dokument_id=? AND seite=? ORDER BY verfahren='pdfplumber' DESC",
                            (k["dokument_id"], int(k["seite"]))).fetchone()
            if not t or not re.search(k["abfrage"], t[0]):
                fehler.append(f"{k['id']} {k['bezeichnung']}: Text „{k['abfrage']}“ nicht auf {k['dokument_id']} S. {k['seite']}")
                continue
        if k["verbot"]:
            for p in texte:
                for i, z in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                    m = re.search(k["verbot"], z)
                    if m and not ERLAUBT.search(z):
                        fehler.append(f"{k['id']} abweichender Quellwert ohne Hinweis auf die Klärung: "
                                      f"{p.relative_to(ROOT)}:{i}: …{z[max(0, m.start() - 40):m.end() + 40]}…")
        ok += 1
    return ok, fehler


if __name__ == "__main__":
    ok, fehler = pruefen()
    for f in fehler:
        print("!!", f)
    print(f"Kernzahlen: {ok} ok, {len(fehler)} Abweichungen")
    sys.exit(1 if fehler else 0)
