"""Zeitreihen-Tabellen des Vorberichts (Teil I), die über den Planzeitraum hinaus zurückreichen.

Derzeit: Stellenübersichten „Stellenart 2022 … 2027“ (Abbildungen 2 und 3 des Vorberichts) – Entwicklung der
Planstellen, Stellen, befristeten Stellen und Projektstellen sowie der Ist-Besetzung (Stichtag 30.06. des Vorjahres).

Ausgabe: <outdir>/vorbericht_zeitreihen.csv
  dokument_id, seite, tabelle, kennzahl, jahr, wert, einheit, roh

Aufruf: python3 -I scripts/extract_vorbericht.py <pdf> <dokument_id> <outdir>
"""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text

ZAHL = re.compile(r"^-?\d+(?:\.\d{3})*(?:,\d+)?%?$")
JAHR = re.compile(r"^(19|20)\d{2}$")


def main(pdf, dok, outdir):
    W = words(pdf)
    out = []
    for pno, ws in enumerate(W, start=1):
        if pno > 120:  # nur Vorbericht
            break
        lns = lines(ws)
        jahre, prev_label, tab = None, None, None
        for i, (t, l) in enumerate(lns):
            toks = [w[0] for w in l]
            if toks[0] == "Stellenart" and len(toks) > 3 and all(JAHR.match(x) for x in toks[1:]):
                jahre = [int(x) for x in toks[1:]]
                tab = "Vorbericht Stellenübersicht"
                prev_label = None
                continue
            if not jahre:
                continue
            if toks[0].startswith("Abbildung"):
                jahre = None
                continue
            n = len(jahre)
            vals = toks[-n:] if len(toks) >= n else []
            if vals and all(ZAHL.match(v) for v in vals):
                label = " ".join(toks[:-n]).strip()
                if not label:  # Werte stehen unter der Bezeichnung, ggf. mit Zusatz in der Folgezeile
                    label = prev_label or ""
                    if i + 1 < len(lns) and line_text(lns[i + 1][1]).startswith("("):
                        label += " " + line_text(lns[i + 1][1])
                if label.startswith("- "):
                    label = "davon " + label[2:]
                for j, v in zip(jahre, vals):
                    pct = v.endswith("%")
                    num = float(v.rstrip("%").replace(".", "").replace(",", "."))
                    out.append(dict(dokument_id=dok, seite=pno, tabelle=tab, kennzahl=label, jahr=j, wert=num,
                                    einheit="%" if pct else "Stellen", roh=v))
                prev_label = None
            else:
                prev_label = line_text(l)
    outp = pathlib.Path(outdir) / "vorbericht_zeitreihen.csv"
    with open(outp, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["dokument_id", "seite", "tabelle", "kennzahl", "jahr", "wert", "einheit", "roh"])
        wr.writeheader()
        wr.writerows(out)
    print(f"{outp}: {len(out)} Werte, {len({(r['seite'], r['kennzahl']) for r in out})} Zeilen")


if __name__ == "__main__":
    main(*sys.argv[1:4])
