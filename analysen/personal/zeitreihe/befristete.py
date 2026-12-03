"""Fortschreibung befristeter Stellen im informatorischen Teil 2024–2027 (T4, Stufe 2).

Liest je Plan die Zeilen mit "bis TT.MM.JJJJ" (Funktion, Entgelt, Anzahl, besetzt, Befristung) und prüft für Stellen, deren
Befristung im Planjahr oder davor endet: Steht dieselbe Funktion mit derselben Entgeltgruppe im Folgeplan mit späterem Datum?
Das ist eine Fortschreibung [R]. Abgleich über Funktion + Entgeltgruppe, deshalb eine Näherung (gleiche Funktion mehrfach möglich).
Ausgabe: ergebnis/befristete_fortschreibung.csv und ergebnis/befristete_zeilen.csv
"""
import csv, re, sys
from collections import defaultdict
from datetime import date
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
from quellen import seiten  # noqa: E402

PLAENE = [(2024, "HH2024_KF", 269, 272), (2025, "HH2025_T1", 279, 282), (2026, "HH2026_T1", 285, 288), (2027, "HH2027_T1", 278, 280)]
ZEILE = re.compile(r"^(.*?)\s+(\S+)\s+(\d+,\d{3})\s+(\d+,\d{3})\s+bis\s*(\d\d)\.(\d\d)\.(\d{4})\s*(.*)$")


def z(s):
    return float(s.replace(",", "."))


zeilen = []
for jahr, dok, a, b in PLAENE:
    for s, t in seiten(dok, a, b):
        for line in t.splitlines():
            m = ZEILE.match(line.strip())
            if m:
                funk, eg, anz, bes, d, mo, y, erl = m.groups()
                zeilen.append({"planjahr": jahr, "dokument_id": dok, "seite": s, "funktion": funk.strip(),
                               "entgelt": eg, "anzahl": z(anz), "besetzt": z(bes),
                               "befristet_bis": f"{y}-{mo}-{d}", "erlaeuterung": erl.strip()})
by = defaultdict(lambda: defaultdict(list))
for r in zeilen:
    by[r["planjahr"]][(r["funktion"].lower(), r["entgelt"])].append(r)
out = []
for jahr in (2024, 2025, 2026):
    for key, rows in by[jahr].items():
        for r in rows:
            ende = date.fromisoformat(r["befristet_bis"])
            if ende > date(jahr, 12, 31):
                continue  # läuft über das Planjahr hinaus, keine Entscheidung nötig
            nach = [x for x in by[jahr + 1].get(key, []) if date.fromisoformat(x["befristet_bis"]) > ende]
            out.append({**{k: r[k] for k in ("planjahr", "dokument_id", "seite", "funktion", "entgelt", "anzahl", "besetzt", "befristet_bis", "erlaeuterung")},
                        "einst_im_folgeplan": "ja" if nach else "nein",
                        "folge_bis": nach[0]["befristet_bis"] if nach else "", "folge_anzahl": nach[0]["anzahl"] if nach else "",
                        "folge_seite": nach[0]["seite"] if nach else ""})
for name, rows in (("befristete_zeilen.csv", zeilen), ("befristete_fortschreibung.csv", out)):
    with open(HIER / "ergebnis" / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader(); w.writerows(rows)
for jahr in (2024, 2025, 2026):
    g = [r for r in out if r["planjahr"] == jahr]
    ja = [r for r in g if r["einst_im_folgeplan"] == "ja"]
    print(jahr, "auslaufend:", len(g), round(sum(r["anzahl"] for r in g), 3), "fortgeschrieben:", len(ja), round(sum(r["anzahl"] for r in ja), 3))
print({j: (len([r for r in zeilen if r["planjahr"] == j]), round(sum(r["anzahl"] for r in zeilen if r["planjahr"] == j), 3)) for j in (2024, 2025, 2026, 2027)})
