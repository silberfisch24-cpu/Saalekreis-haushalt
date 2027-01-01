"""Anlass (Kapitelanfang Teil 1): zwei Abbildungen zur Entwicklung seit 2020 (T20.AB, 01.01.2027).

  1-00_2.svg  Stellen laut Stellenplan (Soll) 2020–2027, Linie, davon befristet
  1-00_3.svg  Jahresergebnis gegenüber dem Haushaltsplan des jeweiligen Jahres 2019–2025, zerlegt in Aufwand und Erträge
Daten aus den Langfristlinien (analysen/langfristlinien/out: TABELLEN.md Abschnitt L6, l1_jahresergebnis.csv).
Rechnet nichts neu außer Summen; Gegenprobe: Erträge + Aufwand = Abweichung (±0,15). Rundung kaufmännisch.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_1-00_anlass.py
"""
import csv
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "analysen" / "langfristlinien" / "out"
ORD = ROOT / "gesamtanalyse" / "0_einleitung" / "1_problemstellung"
VON = "gesamtanalyse/werkzeuge/erzeuge_1-00_anlass.py"


def de(x, nk=0):
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-nk), rounding=ROUND_HALF_UP)
    return f"{q:,f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def stellen():
    t = (LF / "TABELLEN.md").read_text(encoding="utf-8")
    l6 = {}
    for z in t.split("## L6")[1].split("\n## ")[0].splitlines():
        m = re.match(r"\| (\d{4}) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([^|]+)\|", z)
        if m:
            f = lambda s: float(s.replace(",", "."))
            l6[int(m[1])] = dict(dauer=f(m[2]), befristet=f(m[4]), beleg=m[5].strip())
    return l6


def abb_stellen(l6, jahre):
    summe = {j: round(l6[j]["dauer"] + l6[j]["befristet"], 1) for j in jahre}
    s = g.Svg("Die Zahl der Stellen steigt seit 2020 jedes Jahr",
              "Vollzeitstellen laut Stellenplan (Soll) 2020–2027, Linie; darunter davon befristet", 760, 400)
    l, r, o, u = 70, 740, 60, 300
    vmin, vmax = 900, 1100
    y = lambda v: o + (vmax - v) / (vmax - vmin) * (u - o)
    for t in range(vmin, vmax + 1, 50):
        s.linie(l, y(t), r, y(t))
        s.text(l - 8, y(t) + 4, de(t), 11, g.GEDAEMPFT, "end")
    s.text(l - 8, o - 30, "Vollzeitstellen laut Stellenplan (Soll), Achse beginnt bei 900", 11, g.GEDAEMPFT, "start")
    bw = (r - l) / len(jahre)
    xs = {j: l + i * bw + bw / 2 for i, j in enumerate(jahre)}
    s.pfad([(xs[j], y(summe[j])) for j in jahre], g.SCHLECHT)
    for j in jahre:
        s.punkt(xs[j], y(summe[j]), g.SCHLECHT, 4.5)
        s.text(xs[j], y(summe[j]) - 12, de(summe[j]), 11.5, g.TEXT, "middle")
        s.text(xs[j], u + 20, str(j), 11.5, g.TEXT, "middle")
        s.text(xs[j], u + 38, f"davon {de(l6[j]['befristet'])}", 10.5, g.GEDAEMPFT, "middle")
        s.text(xs[j], u + 52, "befristet", 10.5, g.GEDAEMPFT, "middle")
    s.text(l, 384, "Stellen aus dem Haushalt: Dauerstellen und befristete Stellen; ohne Projekt- und Drittmittelstellen.",
           10.5, g.GEDAEMPFT)
    s.quelle("Stellenpläne (Soll): HH2025_T1 S. 33, 35; HH2026_T1 S. 34, 36; HH2027_T1 S. 38, 40.")
    s.schreibe(ORD / "grafiken" / "1-00_2.svg")
    return {j: dict(gesamt=summe[j], befristet=l6[j]["befristet"], beleg=l6[j]["beleg"]) for j in jahre}


def jahresergebnisse():
    with open(LF / "l1_jahresergebnis.csv", encoding="utf-8") as f:
        zeilen = list(csv.DictReader(f, delimiter=";"))
    out = {}
    for z in zeilen:
        j = int(z["jahr"])
        plan, erg = float(z["plan"]), float(z["ergebnis"])
        ertr, aufw = float(z["abw_ertraege"]), -float(z["abw_aufwand"])   # aufw > 0: weniger ausgegeben
        abw = erg - plan
        if abs(ertr + aufw - abw) > 0.15:
            sys.exit(f"Gegenprobe Jahresergebnis {j}: {ertr} + {aufw} ≠ {abw}")
        out[j] = dict(plan=plan, ergebnis=erg, abweichung=round(abw, 3), weniger_ausgegeben=round(aufw, 3),
                      mehr_eingenommen=round(ertr, 3), beleg=f"{z['dokument_id']} S. {z['seite']}")
    return out


def abb_ja(L1):
    jahre = sorted(L1)
    s = g.Svg("Jedes Jahr besser als geplant: meist durch weniger Ausgaben, 2022 und 2024 durch Mehreinnahmen",
              "Jahresergebnis gegenüber dem Haushaltsplan des jeweiligen Jahres, zerlegt in Aufwand und Erträge", 760, 400)
    l, r, o, u = 60, 740, 40, 300
    vmin, vmax = -10, 25
    y = lambda v: o + (vmax - v) / (vmax - vmin) * (u - o)
    for t in range(vmin, vmax + 1, 5):
        s.linie(l, y(t), r, y(t), g.TEXT if t == 0 else g.RASTER)
        s.text(l - 8, y(t) + 4, de(t), 11, g.GEDAEMPFT, "end")
    s.text(l - 8, o - 18, "Mio. EUR", 11, g.GEDAEMPFT, "start")
    bw = (r - l) / len(jahre)
    for i, j in enumerate(jahre):
        v = L1[j]
        x, w = l + i * bw + bw * 0.22, bw * 0.56
        pos = neg = 0
        for wert, farbe in ((v["weniger_ausgegeben"], g.GUT), (v["mehr_eingenommen"], g.GUT_ZUSATZ)):
            if wert >= 0:
                y0, y1 = y(pos + wert), y(pos)
                pos += wert
            else:
                y0, y1 = y(neg), y(neg + wert)
                neg += wert
            s.rect(x, y0, w, y1 - y0 - 1, farbe)
            txt = ("+" if wert > 0 else "") + de(wert, 1)
            if y1 - y0 >= 16:
                s.text(x + w / 2, (y0 + y1) / 2 + 4, txt, 10.5, g.WEISS if farbe == g.GUT else g.TEXT, "middle")
            else:
                s.text(x + w + 3, (y0 + y1) / 2 + 4, txt, 10, g.TEXT, "start")
        s.text(x + w / 2, y(pos) - 6, "zus. " + ("+" if v["abweichung"] > 0 else "") + de(v["abweichung"], 1),
               11.5, g.TEXT, "middle")
        s.text(x + w / 2, u + 36, str(j) + (" (v)" if j == 2025 else ""), 11.5, g.TEXT, "middle")
    s.rect(l, 352, 12, 12, g.GUT)
    s.text(l + 18, 362, "weniger ausgegeben (unter null: mehr ausgegeben)", 11)
    s.rect(l + 330, 352, 12, 12, g.GUT_ZUSATZ)
    s.text(l + 348, 362, "mehr eingenommen (unter null: weniger)", 11)
    s.quelle("Jahresabschlüsse 2019–2024 (Planspalte, 2020 mit Nachtrag); 2025 vorläufig (v): HH2025_T1 S. 122, "
             "HH2025_NT1 S. 21, HH2027_T1 S. 120.")
    s.schreibe(ORD / "grafiken" / "1-00_3.svg")


def main():
    l6 = stellen()
    st = abb_stellen(l6, list(range(2020, 2028)))
    L1 = jahresergebnisse()
    abb_ja(L1)
    daten = {"id": "1-00-ANLASS", "erzeugt_von": VON, "einheit_stellen": "Vollzeitstellen (Soll laut Stellenplan)",
             "stellen": st, "einheit_ergebnis": "Mio. EUR", "jahresergebnis_gegen_plan": L1,
             "kennzeichnung": "Stellen und Jahresergebnisse Fakt [R]; 2025 vorläufig"}
    (ORD / "daten" / "1-00-ANLASS.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Anlass: 1-00_2, 1-00_3 erzeugt; Stellen 2020 {de(st[2020]['gesamt'])} → 2027 {de(st[2027]['gesamt'])}, "
          f"Jahresergebnis im Mittel {de(sum(v['abweichung'] for v in L1.values()) / len(L1), 1)} über Plan.")


if __name__ == "__main__":
    main()
