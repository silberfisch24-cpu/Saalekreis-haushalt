"""Anlagen zur Beschlussvorlage Haushalt → CSV.

1) Anlage 2 „Änderungen des Haushaltsplanes zum Entwurf“ (je Zeile: Budget, Produkt, Sachkonto, Maßnahme,
   Erläuterung, Planentwurf, Plan neu, Differenz) → aenderungen_entwurf.csv
   Daraus lässt sich der Planstand „Entwurf“ für die geänderten Positionen ableiten.
2) Anlage 3 Anhang 2 „Saldo laufende Verwaltungstätigkeit“ der Gemeinden (TEUR) → gemeinden_saldo.csv

Aufruf: python3 -I scripts/extract_bv_anlagen.py <anl2.pdf> <dok_anl2> <anh2.pdf> <dok_anh2> <outdir>
"""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hhlib import words, lines, line_text, is_num, to_num

ABSCHNITT = re.compile(r"Änderungen zum Planentwurf \d{4}\s*-\s*(.+)$")


def anl2(pdf, dok):
    out = []
    plan = teil = None
    for pno, ws in enumerate(words(pdf), 1):
        for top, l in lines(ws):
            t = line_text(l)
            m = ABSCHNITT.search(t)
            if m:
                plan = m.group(1).strip()
                continue
            if t in ("Erträge", "Aufwendungen", "Einzahlungen", "Auszahlungen", "VE"):
                teil = t
                continue
            nums = [w for w in l if is_num(w[0]) and w[1] > 400]
            if len(nums) < 3 or not plan:
                continue
            e, n, d = (to_num(w[0]) for w in nums[-3:])
            rest = [w for w in l if w not in nums[-3:]]
            rt = line_text(rest)
            typ = "Summe" if re.match(r"Summe|Ergebnisplan$|Investitionsplan$|Finanzierungstätigkeit$", rt.strip()) \
                or rt.strip() in ("Ergebnisplan", "Investitionsplan", "Finanzierungstätigkeit") else "Detail"
            toks = [w[0] for w in rest]
            budget = produkt = sk = mn = None
            i = 0
            if toks and re.fullmatch(r"\d{2}(-\d)?|Schulen", toks[0]) and len(toks) > 1 and re.fullmatch(r"\d{5}", toks[1]):
                budget = toks[0]; i = 1
            elif toks and toks[0] == "Schulen":
                produkt = "Schulen"; i = 1
            if i < len(toks) and re.fullmatch(r"\d{5}", toks[i]):
                produkt = toks[i]; i += 1
            if i < len(toks) and re.fullmatch(r"\d{6}|verschiedene", toks[i]):
                sk = toks[i]; i += 1
            if i < len(toks) and re.fullmatch(r"\d{2}(\.\d{4})?", toks[i]):
                mn = toks[i]; i += 1
            out.append(dict(dokument_id=dok, seite=pno, abschnitt=plan, teil=teil, budget_kz=budget, produkt_nr=produkt,
                            sachkonto=sk, massnahme_nr=mn, erlaeuterung=" ".join(toks[i:]).strip() or None,
                            planentwurf=e, plan_neu=n, differenz=d, zeilentyp=typ))
    return out


def anh2(pdf, dok):
    out = []
    years = None
    for pno, ws in enumerate(words(pdf), 1):
        for top, l in lines(ws):
            toks = [w[0] for w in l]
            if "Gemeinden" in toks and any(re.fullmatch(r"20\d\d", x) for x in toks):
                years, arts = [], []
                for i, x in enumerate(toks):
                    if re.fullmatch(r"20\d\d", x):
                        years.append(int(x)); arts.append("Ist" if toks[i - 1] == "IST" else "Plan")
                continue
            if not years:
                continue
            # Zahlen (auch fehlerhaft gedruckte wie '1.530.4') rechts der Namensspalte
            l = [w for i, w in enumerate(l) if not (w[0] == "Planung" and i and l[i - 1][0] == "keine")]  # „keine Planung“ (HH 2026)
            vals = [w for w in l if w[0] == "keine" or re.fullmatch(r"-?[\d.]+,\d|-?\d{1,3}(\.\d{3})*\.\d", w[0])]
            name = " ".join(w[0] for w in l if w not in vals).strip()
            if len(vals) != len(years) or not name:
                continue
            for (y, a), w in zip(zip(years, arts), vals):
                roh = w[0]
                hinweis = None
                if roh == "keine":
                    continue  # Gemeinde hat keine Planung gemeldet
                if re.fullmatch(r"-?\d{1,3}(\.\d{3})*\.\d", roh):
                    v = float(roh.replace(".", "", roh.count(".") - 1))  # '1.530.4' -> 1530.4 (Druckfehler Dezimalpunkt)
                    hinweis = f"Druckbild '{roh}' (Punkt statt Komma) als {v} gelesen"
                else:
                    v = to_num(roh)
                out.append(dict(dokument_id=dok, seite=pno, gemeinde=name, merkmal="Saldo laufende Verwaltungstätigkeit",
                                jahr=y, art=a, wert_teur=v, roh=roh, hinweis=hinweis))
    return out


if __name__ == "__main__":
    a2, d2, h2, dh2, outdir = sys.argv[1:6]
    outdir = pathlib.Path(outdir)
    rows = anl2(a2, d2)
    if rows:  # HH 2026: Anl. 2 in verdichtetem Druckbild (Konto und Maßnahme ohne Abstand) – noch nicht gelesen
        with open(outdir / "aenderungen_entwurf.csv", "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    g = anh2(h2, dh2)
    if g:  # HH 2025: Anhang 2 ist die Abfrage der Gemeinden (Scans), keine Saldo-Tabelle
      with open(outdir / "gemeinden_saldo.csv", "w", newline="") as fh:
          wr = csv.DictWriter(fh, fieldnames=list(g[0])); wr.writeheader(); wr.writerows(g)
    print(f"Anl2: {len(rows)} Zeilen; Anh2: {len(g)} Werte")
