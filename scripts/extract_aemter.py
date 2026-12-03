"""Berechtigungs- und Querbudgets (Ämter/Stabsstellen → Produkte) aus Teil I, Seite „Berechtigungsbudgets“.

Die Seite ordnet jedem Berechtigungsbudget (= Amt bzw. Stabsstelle, Kennung „02-1“ …) seine Produkte zu.
Dreistellige Angaben (z. B. „216“) sind Produktgruppen und werden auf alle Produkte der Gruppe aufgelöst.
Querbudgets (99-x) beziehen sich überwiegend auf Sachkonten; ihre Zuordnung wird wörtlich übernommen,
nur ausdrücklich genannte fünfstellige Produkte werden zusätzlich aufgelöst.

Ausgaben (in <outdir>):
  aemter.csv        dokument_id, seite, budget_kz, art, bezeichnung, zuordnung_roh
  amt_produkt.csv   dokument_id, seite, budget_kz, produkt_nr, muster   (muster = Angabe im Druck, z. B. '216')

Aufruf: python3 -I scripts/extract_aemter.py <pdf> <dokument_id> <produkte.csv> <outdir>
"""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text

KZ = re.compile(r"^\d{2}(?:-\d)?$")


def find_page(W):
    for i, ws in enumerate(W, start=1):
        t = line_text(ws[:12])
        if "Berechtigungsbudgets" in t and any(w[0] == "Querbudgets" for w in ws):
            return i
    raise SystemExit("Seite „Berechtigungsbudgets“ nicht gefunden")


def main(pdf, dok, produkte_csv, outdir):
    outdir = pathlib.Path(outdir)
    W = words(pdf)
    pno = find_page(W)
    lns = lines(W[pno - 1])
    x_prod = next(w[1] for _, l in lns for w in l if w[0] == "zugehörige") - 3
    quer_top = next(t for t, l in lns if l[0][0] == "Querbudgets")
    anchors, rest = [], []
    for t, l in lns:
        if any(w[0] == "zugehörige" for w in l) or l[0][0] in ("Berechtigungsbudgets", "Querbudgets") or (len(l) == 1 and l[0][0] == str(pno)):
            continue
        if KZ.match(l[0][0]) and l[0][1] < 50:
            anchors.append(dict(top=t, kz=l[0][0], art="Querbudget" if t > quer_top else "Berechtigungsbudget",
                                name=[], prod=[]))
            l = l[1:]
        if l:
            rest.append((t, l))
    # Produktangaben laufen über mehrere Zeilen („…, 12271,“ ↵ „51151“); die Kennung steht vertikal mittig.
    # Daher zuerst Ketten von Produktzeilen bilden (Zeile endet mit „,“/„+“ oder Folgezeile beginnt mit „ohne“),
    # dann jede Kette der Kennung zuordnen, deren Zeile innerhalb der Kette liegt (sonst der nächstgelegenen).
    def section(t):
        return [a for a in anchors if (a["top"] > quer_top) == (t > quer_top)]

    chains = []
    for t, l in rest:
        name = [w for w in l if w[1] < x_prod]
        prod = [w for w in l if w[1] >= x_prod]
        if name:
            a = min(section(t), key=lambda a: (abs(a["top"] - t), a["top"]))
            a["name"].append((t, line_text(name)))
        if prod:
            txt = line_text(prod)
            if chains and (chains[-1][-1][1].endswith((",", "+")) or txt.startswith("ohne")) \
                    and (chains[-1][-1][0] > quer_top) == (t > quer_top):
                chains[-1].append((t, txt))
            else:
                chains.append([(t, txt)])
    for ch in chains:
        t0, t1 = ch[0][0], ch[-1][0]
        inner = [a for a in section(t0) if t0 - 3 <= a["top"] <= t1 + 3]
        a = inner[0] if len(inner) == 1 else min(section(t0), key=lambda a: (abs(a["top"] - (t0 + t1) / 2), a["top"]))
        a["prod"].extend(ch)
    for a in anchors:  # Kennungen ohne eigene Textzeile (Name/Produkte stehen ober- und unterhalb)
        a["name"] = " ".join(x for _, x in sorted(a["name"]))
        a["prod"] = " ".join(x for _, x in sorted(a["prod"]))
    prods = [r["produkt_nr"] for r in csv.DictReader(open(produkte_csv))]
    rows_a, rows_p = [], []
    for a in anchors:
        rows_a.append(dict(dokument_id=dok, seite=pno, budget_kz=a["kz"], art=a["art"], bezeichnung=a["name"],
                           zuordnung_roh=a["prod"]))
        if a["art"] == "Querbudget" and not re.fullmatch(r"[\d,\s]+", a["prod"]):
            continue  # Sachkonten-/„alle Produkte“-Regeln: nur wörtlich
        for m in re.findall(r"\b\d{3,5}\b", a["prod"]):
            treffer = [p for p in prods if p.startswith(m)]
            if not treffer:
                print(f"Hinweis {a['kz']}: Produkt {m} ist zugeordnet, hat aber kein Produktblatt in Teil I")
                rows_p.append(dict(dokument_id=dok, seite=pno, budget_kz=a["kz"], produkt_nr=m, muster=m,
                                   hinweis="kein Produktblatt/Teilergebnisplan in Teil I"))
            for p in treffer:
                rows_p.append(dict(dokument_id=dok, seite=pno, budget_kz=a["kz"], produkt_nr=p, muster=m, hinweis=""))
    with open(outdir / "aemter.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows_a[0]))
        wr.writeheader()
        wr.writerows(rows_a)
    with open(outdir / "amt_produkt.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows_p[0]))
        wr.writeheader()
        wr.writerows(rows_p)
    print(f"S. {pno}: {sum(a['art'] == 'Berechtigungsbudget' for a in rows_a)} Berechtigungsbudgets, "
          f"{sum(a['art'] == 'Querbudget' for a in rows_a)} Querbudgets, {len(rows_p)} Zuordnungen Amt→Produkt")


if __name__ == "__main__":
    main(*sys.argv[1:5])
