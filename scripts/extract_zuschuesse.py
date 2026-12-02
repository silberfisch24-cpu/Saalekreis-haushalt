"""Extrahiert Zuschuss-/Projektförderpositionen der Form
'36231.531800 – Bezeichnung 30,0 TEUR <Begründung>' aus den Vorbericht-Texten.
Aufruf: python3 -I extract_zuschuesse.py <rawdir> <out.csv>
"""
import re, sys, csv, pathlib

raw, out = pathlib.Path(sys.argv[1]), sys.argv[2]
PAT = re.compile(r"(\d{5})[.\s]?(\d{2}\.?\d{4}|\d{6})\s*[–-]\s*(.{3,160}?)\s(?:insgesamt\s)?(\d{1,3}(?:\.\d{3})*,\d)\s*TEUR")
rows = []
for f in sorted(raw.glob("*.txt")):
    t = re.sub(r"\s+", " ", f.read_text())
    ms = list(PAT.finditer(t))
    for i, m in enumerate(ms):
        nxt = ms[i + 1].start() if i + 1 < len(ms) else min(len(t), m.end() + 1500)
        rows.append(dict(
            quelle=f.stem, planjahr=f.stem[:4], produkt=m.group(1),
            sachkonto=m.group(2).replace(".", ""), bezeichnung=m.group(3).strip(),
            teur=float(m.group(4).replace(".", "").replace(",", ".")),
            begruendung=t[m.end():nxt].strip()[:1200], zeichen=m.start()))
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
import collections
c = collections.defaultdict(lambda: [0, 0.0])
for r in rows:
    c[r["quelle"]][0] += 1; c[r["quelle"]][1] += r["teur"]
for k, v in sorted(c.items()):
    print(k, v[0], "Positionen", round(v[1], 1), "TEUR")
