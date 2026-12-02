"""Extrahiert die Positionen 1-17 des Ergebnisplans aus den Vorbericht-Texten.
Aufruf: python3 -I extract_ergebnis.py <rawdir> <out.csv>
"""
import re, sys, csv, pathlib

raw = pathlib.Path(sys.argv[1])
out = sys.argv[2]

POS = {
    1: "Steuern und ähnliche Abgaben", 2: "Zuwendungen und allgemeine Umlagen",
    3: "sonstige Transfererträge", 4: "öffentlich-rechtliche Leistungsentgelte",
    5: "privatrechtliche Leistungsentgelte, Kostenerstattungen", 6: "sonstige ordentliche Erträge",
    7: "Finanzerträge", 8: "aktivierte Eigenleistungen", 9: "ordentliche Erträge",
    10: "Personalaufwendungen", 11: "Versorgungsaufwendungen", 12: "Sach- und Dienstleistungen",
    13: "Transferaufwendungen", 14: "sonstige ordentliche Aufwendungen",
    15: "Zinsen und sonstige Finanzaufwendungen", 16: "bilanzielle Abschreibungen",
    17: "ordentliche Aufwendungen",
}
KEY = {1: r"Steuern und ähnliche", 2: r"Zuwendungen und allgemeine Umlagen", 3: r"sonstige Transfererträge",
       4: r"öffentlich-rechtliche Leistungsentgelte", 5: r"Kostenumlagen", 6: r"sonstige ordentliche Erträge",
       7: r"Finanzerträge", 8: r"rungen", 9: r"ordentliche Erträge", 10: r"Personalaufwendungen",
       11: r"Versorgungsaufwendungen", 12: r"Dienstleistungen", 13: r"Transferaufwendungen",
       14: r"sonstige ordentliche Aufwendungen", 15: r"Finanzaufwendungen", 16: r"bilanzielle Abschreibungen",
       17: r"ordentliche Aufwendungen"}
NUM = r"(-?\d{1,3}(?:\.\d{3})*)"

rows = []
for f in sorted(raw.glob("*.txt")):
    t = re.sub(r"\s+", " ", f.read_text())
    year = f.stem.split("_")[0]
    for p, key in KEY.items():
        # "<p> <label...key...> num num num"
        m = re.search(rf"(?<![\d.]){p} [^0-9]{{0,160}}?{key}[^0-9]{{0,40}}? {NUM} {NUM} {NUM}", t)
        if m:
            a, b, c = (int(x.replace(".", "")) for x in m.groups())
            rows.append(dict(quelle=f.stem, planjahr=year, pos=p, position=POS[p],
                             vorjahr=a, planjahr_wert=b, differenz=c,
                             check=(b - a == c), zeichen=m.start()))
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
for r in rows:
    print(r["quelle"], r["pos"], r["vorjahr"], r["planjahr_wert"], r["differenz"], "OK" if r["check"] else "PRÜFEN")
