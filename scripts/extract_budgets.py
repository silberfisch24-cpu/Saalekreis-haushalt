"""Extrahiert (a) die Budget-/Produkttabellen des Vorberichts
   'in EUR Ergebnis 2023 Plan 2024 Plan 2025 <Kennung> <Name> Erträge a b c Aufwendungen a b c Budget - Zuschuss/Überschuss a b c'
und (b) Zuschusspositionen '- 30,0 TEUR <Zweck>' innerhalb von 'Zuschüsse und Projektförderung'-Blöcken.
Aufruf: python3 -I extract_budgets.py <rawdir> <budgets.csv> <zuschuss_items.csv>
"""
import re, sys, csv, pathlib

raw = pathlib.Path(sys.argv[1])
N = r"(-?\d{1,3}(?:\.\d{3})*(?:,\d{2})?)"
HEAD = re.compile(r"in (?:T?EUR) (Ergebnis|Plan|Nachtrag)[^\d]{0,15}(\d{4}) (?:Plan|Nachtrag|Ergebnis)[^\d]{0,15}(\d{4}) (?:Plan|Nachtrag)[^\d]{0,15}(\d{4}) ")
ROW = re.compile(rf"(.{{2,160}}?) Erträge {N} {N} {N} Aufwendungen {N} {N} {N} (?:Budget|Produkt|Zuschuss)[^\d]{{0,40}}? ?{N} {N} {N}")

def num(s):
    return float(s.replace(".", "").replace(",", "."))

brows, zrows = [], []
for f in sorted(raw.glob("*.txt")):
    t = re.sub(r"\s+", " ", f.read_text())
    for h in HEAD.finditer(t):
        m = ROW.match(t, h.end())
        if not m:
            continue
        label = m.group(1).strip()
        kenn = re.match(r"(\d{2}-\d|\d{2}|\d{5})\s*[-–]?\s*(.*)", label)
        y = [h.group(2), h.group(3), h.group(4)]
        art = [h.group(1), "Plan", "Plan"]
        for i in range(3):
            brows.append(dict(quelle=f.stem, planjahr=f.stem[:4], kennung=kenn.group(1) if kenn else "",
                              bezeichnung=(kenn.group(2) if kenn else label)[:120], jahr=y[i],
                              stand=art[i] if i == 0 else "Plan",
                              ertraege=num(m.group(2 + i)), aufwendungen=num(m.group(5 + i)),
                              saldo=num(m.group(8 + i)), zeichen=h.start()))
    for blk in re.finditer(r"Zuschüsse und Projektförderung:?(.{0,6000}?)(?=in EUR Ergebnis|Teilbudget|➢|$)", t):
        for it in re.finditer(r"\\?- (\d{1,3}(?:\.\d{3})*,\d) TEUR (.{3,700}?)(?=\\?- \d{1,3}(?:\.\d{3})*,\d TEUR|$)", blk.group(1)):
            zrows.append(dict(quelle=f.stem, planjahr=f.stem[:4], teur=num(it.group(1)),
                              zweck=it.group(2).strip()[:700], zeichen=blk.start()))

for path, rows in ((sys.argv[2], brows), (sys.argv[3], zrows)):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
import collections
print("Budgetzeilen:", collections.Counter(r["quelle"] for r in brows))
print("Zuschusspositionen:", collections.Counter(r["quelle"] for r in zrows))
