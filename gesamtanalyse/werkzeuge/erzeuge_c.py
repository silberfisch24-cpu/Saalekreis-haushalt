#!/usr/bin/env python3
"""T20.C – Daten und Grafiken für Teil C (Risiken und Szenarien) der Gesamtanalyse.

Rechnet nichts neu, was es schon gibt: liest die gemergten Ausgaben von T7 (analysen/leuna_kreisumlage), T3
(über T19-Blöcke), T9 A4 (analysen/hauptbefunde/out), T10 (analysen/verbindlichkeiten_ruecklagen/out),
T12 (analysen/konnexitaet/out) und T19 (analysen/szenarien/out) sowie Seitentexte aus db/haushalt.sqlite.
Jede Zahl steht mit Beleg (dokument_id, Seite) bzw. Herkunftsdatei in daten/<id>.json; Text und Grafik lesen
dieselben Werte. Die Gegenproben vergleichen mit den Werten der Quellberichte (Exit 1 bei Abweichung).

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_c.py
Schreibt: gesamtanalyse/C_risiken_szenarien/{daten,grafiken}/
"""
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GA = ROOT / "gesamtanalyse"
ZIEL = GA / "C_risiken_szenarien"
DB = ROOT / "db" / "haushalt.sqlite"
T7 = ROOT / "analysen" / "leuna_kreisumlage"
T9 = ROOT / "analysen" / "hauptbefunde" / "out"
T10 = ROOT / "analysen" / "verbindlichkeiten_ruecklagen" / "out"
T12 = ROOT / "analysen" / "konnexitaet" / "out"
T19 = ROOT / "analysen" / "szenarien" / "out"
SKRIPT = "gesamtanalyse/werkzeuge/erzeuge_c.py"

# Farben und Schrift wie Atlas / DOKUPRAXIS §2 (gleich erzeuge_ab.py): blau/orange nur Richtung, grau Bezug/Plan
INK, MUTED, GRID, GRAU = "#17211f", "#5b6b67", "#d5dedb", "#8d9b97"
BLAU, ORANGE = "#2a6fb0", "#c84f00"
BLAU_H, ORANGE_H, GRAU_H = "#d6e4f2", "#f6dcc9", "#e7ecea"
FONT = "IBM Plex Sans, Arial, sans-serif"

FEHLER = []


def pruefe(name, ist, soll, tol=0.05):
    if ist is None or abs(ist - soll) > tol:
        FEHLER.append(f"{name}: {ist} statt {soll}")


def de(x, nk=1, vz=False):
    s = f"{x:+,.{nk}f}" if vz else f"{x:,.{nk}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".").replace("-", "−")


def r1(x):
    return round(x, 1)


# ------------------------------------------------------------------ Quellen lesen
def lies_csv(pfad, trenn=";"):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=trenn))


def lies_json(pfad):
    return json.loads(pfad.read_text(encoding="utf-8"))


def seite(dok, s):
    r = sqlite3.connect(DB).execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()
    return re.sub(r"\s+", " ", r[0]) if r else ""


def textbeleg(dok, s, muster):
    """Zahl aus dem Seitentext (Gegenprobe gegen den Quellbericht)."""
    m = re.search(muster, seite(dok, s))
    if not m:
        FEHLER.append(f"Textbeleg {dok} S. {s} nicht gefunden: {muster}")
        return None
    return float(m.group(1).replace(".", "").replace(",", "."))


def t19_szenarien():
    out = {}
    for z in lies_csv(T19 / "t19_szenarien.csv"):
        out.setdefault(z["szenario"], {})[int(z["jahr"])] = {k: float(v) for k, v in z.items()
                                                             if k not in ("szenario", "jahr", "kennzeichnung")}
    return out


def t19_hebel():
    return {z["hebel"]: {int(j): float(v) for j, v in z.items() if j != "hebel"} for z in lies_csv(T19 / "t19_hebel.csv")}


def t19_tabelle(abschnitt):
    """Zeilen einer Tabelle aus T19 out/TABELLEN.md (Abschnitt „## S6 …“) als Listen von Zellen."""
    text = (T19 / "TABELLEN.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(abschnitt)} .*?(?=^## |\Z)", text, re.S | re.M)
    if not m:
        FEHLER.append(f"T19 TABELLEN.md: Abschnitt {abschnitt} fehlt")
        return []
    zeilen = []
    for z in m.group(0).splitlines():
        if z.startswith("|") and not z.startswith("|---"):
            zeilen.append([c.strip().strip("*") for c in z.strip("|").split("|")])
    return zeilen


def zahl_de(s):
    s = s.replace("−", "-").replace("[A]", "").strip()
    return float(s.replace(".", "").replace(",", ".")) if s else None


def bloecke_th(th):
    """Ist/Plan je Jahr aus T19 out/t19_bloecke.csv: Zeile 10 (Personal) und 18 (Ergebnis) eines Teilhaushalts."""
    out = {}
    for z in lies_csv(T19 / "t19_bloecke.csv"):
        if z["teilhaushalt"] == th:
            out.setdefault(int(z["jahr"]), {})[int(z["zeile"])] = (float(z["betrag_mio"]), z["beleg"])
    return out


# ------------------------------------------------------------------ SVG-Bausteine (Stil wie erzeuge_ab.py)
def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Svg:
    def __init__(self, titel, beschreibung, b=760, h=420):
        self.b, self.h, self.teile = b, h, []
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {b} {h}" width="{b}" height="{h}" '
                 f'font-family="{FONT}" role="img" aria-labelledby="t d">')
        self.add(f'<title id="t">{esc(titel)}</title>')
        self.add(f'<desc id="d">{esc(beschreibung)}</desc>')
        self.add(f'<rect width="{b}" height="{h}" fill="#ffffff"/>')
        self.text(20, 28, titel, 17, INK, w=600)

    def add(self, s):
        self.teile.append(s)

    def text(self, x, y, t, size=12, fill=INK, anchor="start", w=None):
        fw = f' font-weight="{w}"' if w else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{fw}>'
                 f'{esc(t)}</text>')

    def linie(self, x1, y1, x2, y2, farbe=GRID, breite=1, strich=None):
        d = f' stroke-dasharray="{strich}"' if strich else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{farbe}" '
                 f'stroke-width="{breite}"{d}/>')

    def pfad(self, punkte, farbe, breite=2.5, strich=None):
        d = f' stroke-dasharray="{strich}"' if strich else ""
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in punkte)
        self.add(f'<polyline points="{pts}" fill="none" stroke="{farbe}" stroke-width="{breite}"{d}/>')

    def punkt(self, x, y, farbe, r=3.5):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{farbe}"/>')

    def rect(self, x, y, w, h, fill, stroke=None, strich=None, rx=2):
        s = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
        d = f' stroke-dasharray="{strich}"' if strich else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0.5):.1f}" height="{max(h, 0.5):.1f}" rx="{rx}" '
                 f'fill="{fill}"{s}{d}/>')

    def quelle(self, *zeilen):
        y = self.h - 12 - 15 * (len(zeilen) - 1)
        for z in zeilen:
            self.text(20, y, z, 11, MUTED)
            y += 15

    def schreibe(self, pfad):
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text("\n".join(self.teile + ["</svg>"]) + "\n", encoding="utf-8")


def achse_y(svg, vmin, vmax, schritt, oben, unten, links, rechts, einheit="Mio. EUR"):
    y = lambda v: oben + (vmax - v) / (vmax - vmin) * (unten - oben)
    t = int(vmin // schritt) * schritt
    while t <= vmax + 1e-9:
        svg.linie(links, y(t), rechts, y(t), MUTED if t == 0 else GRID, 1)
        svg.text(links - 8, y(t) + 4, de(t, 0), 11, MUTED, "end")
        t += schritt
    svg.text(links - 8, oben - 12, einheit, 11, MUTED, "end")
    return y


def linien(svg, reihen, jahre, vmin, vmax, schritt, oben=70, unten=330, links=70, rechts=700):
    """reihen: Liste (name, {jahr: wert}, farbe, strich, beschriftung_letzter)."""
    y = achse_y(svg, vmin, vmax, schritt, oben, unten, links, rechts)
    x = lambda j: links + (j - jahre[0]) / (jahre[-1] - jahre[0]) * (rechts - links)
    for j in jahre:
        svg.text(x(j), unten + 18, str(j), 11.5, INK, "middle")
    belegt = []
    for name, werte, farbe, strich, lab in reihen:
        js = sorted(werte)
        svg.pfad([(x(j), y(werte[j])) for j in js], farbe, 2.5, strich)
        for j in js:
            svg.punkt(x(j), y(werte[j]), farbe, 3)
        if lab:
            jl = js[-1]
            yy = y(werte[jl]) + 4
            while any(abs(yy - b) < 13 for b in belegt):
                yy += 13
            belegt.append(yy)
            svg.text(x(jl) + 8, yy, f"{lab} {de(werte[jl])}", 11.5, farbe, "start", 600)
    return x, y


def legende(svg, x, y, eintraege):
    for name, farbe, strich in eintraege:
        svg.linie(x, y - 4, x + 22, y - 4, farbe, 3, strich)
        svg.text(x + 28, y, name, 11.5, INK)
        x += 44 + 6.3 * len(name)


def speichere(pid, daten, svg=None):
    (ZIEL / "daten").mkdir(parents=True, exist_ok=True)
    daten = {"id": pid, "erzeugt_von": SKRIPT, **daten}
    (ZIEL / "daten" / f"{pid}.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8")
    if svg:
        svg.schreibe(ZIEL / "grafiken" / f"{pid}_1.svg")


# ------------------------------------------------------------------ C-01 Kreisumlage Hebesatz und Belastungsgrenze
def c01(hebel, sz):
    reihe = lies_json(T7 / "zeitreihe_kreisumlage.json")["reihe"]
    je_ew = lies_json(T7 / "kreisumlage_je_einwohner.json")["je_jahr"]
    werte = [{"jahr": z["jahr"], "art": z["art"], "gesamt": r1(z["kreisumlage_gesamt"] / 1e6),
              "leuna": r1(z["leuna"] / 1e6), "uebrige_19": r1(z["uebrige_19"] / 1e6),
              "beleg": z["beleg_kreisumlage"]} for z in reihe]
    w = {z["jahr"]: z for z in werte}
    pruefe("C-01 übrige 19 2019 (T7 4a)", w[2019]["uebrige_19"], 70.0)
    pruefe("C-01 übrige 19 2026 (T7 4a)", w[2026]["uebrige_19"], 96.5)
    pruefe("C-01 Kreisumlage 2027 (T7 4a)", w[2027]["gesamt"], 123.7)
    punkt = {2028: r1(hebel["H3 Kreisumlage +1 Punkte"][2028]), 2032: r1(hebel["H3 Kreisumlage +1 Punkte"][2032])}
    pruefe("C-01 1 Punkt 2028 (T19 S5)", punkt[2028], 2.6)
    pruefe("C-01 1 Punkt 2032 (T19 S5)", punkt[2032], 3.3)
    # S6 hat je Paket eine Zeile „→ Hebesatzpunkte …“; der Wert für Paket 3 ist die letzte B1-a-Zeile
    zeilen = [z for z in t19_tabelle("S6") if z[0] == "→ Hebesatzpunkte bis zum Pfad (B1-a)"]
    p3 = zahl_de(zeilen[-1][5]) if zeilen else None
    pruefe("C-01 Paket 3 Punkte 2032 (T19 S6)", p3, 14.8)

    svg = Svg("Die übrigen 19 Gemeinden zahlen fast jedes Jahr mehr, Leuna schwankt stark",
              "Kreisumlage 2019–2027 in Mio. EUR, gestapelt: übrige 19 Gemeinden und Stadt Leuna; 2019–2026 "
              "Festsetzung, 2027 Planung.", 760, 420)
    oben, unten, links, rechts = 70, 330, 70, 740
    y = achse_y(svg, 0, 180, 30, oben, unten, links, rechts)
    n = len(werte)
    br = (rechts - links) / n
    for i, z in enumerate(werte):
        x0 = links + i * br + br * 0.18
        bw = br * 0.64
        plan = z["art"] != "Festsetzung"
        svg.rect(x0, y(z["uebrige_19"]), bw, y(0) - y(z["uebrige_19"]), BLAU_H if plan else BLAU,
                 BLAU if plan else None, "4 3" if plan else None)
        svg.rect(x0, y(z["gesamt"]), bw, y(z["uebrige_19"]) - y(z["gesamt"]), GRAU_H, GRAU,
                 "4 3" if plan else None)
        svg.text(x0 + bw / 2, y(z["gesamt"]) - 5, de(z["gesamt"]), 11, INK, "middle")
        svg.text(x0 + bw / 2, y(z["uebrige_19"]) + 15, de(z["uebrige_19"]), 10.5,
                 INK if plan else "#ffffff", "middle")
        svg.text(x0 + bw / 2, unten + 18, str(z["jahr"]), 11.5, INK, "middle")
    svg.rect(20, 357, 12, 12, BLAU)
    svg.text(38, 367, "übrige 19 Gemeinden", 11.5)
    svg.rect(190, 357, 12, 12, GRAU_H, GRAU)
    svg.text(208, 367, "Stadt Leuna", 11.5)
    svg.rect(310, 357, 12, 12, BLAU_H, BLAU, "3 2")
    svg.text(328, 367, "2027 Planung, sonst Festsetzung", 11.5)
    svg.quelle("Quelle: T7 Abschnitt 4a (analysen/leuna_kreisumlage/zeitreihe_kreisumlage.json); Haushalte 2021–2027,",
               "Vorbericht Kreisumlage; 2027 HH2027_ANL3 S. 3. Hebesätze 39/41/45 v. H. seit 2011 (HH2027_T1 S. 9; HH2027_ANL3 S. 2; T7 B150).")
    speichere("C-01", {
        "kreisumlage_mio": werte,
        "je_einwohner_uebrige_19_eur": {j: je_ew[str(j)]["uebrige19_je_ew"] for j in (2019, 2026, 2027)},
        "je_einwohner_beleg": "T7 Abschnitt 4b (kreisumlage_je_einwohner.json; Vorbericht S. 7 je Haushalt)",
        "hebesatzpunkt_mio": punkt, "hebesatzpunkt_beleg": "[R] T19 S5 Hebel H3 (out/t19_hebel.csv)",
        "hebesatzpunkte_bis_pfad_2032_paket3": p3, "hebesatzpunkte_beleg": "[R] T19 S6",
        "hebesaetze_vh": {"steuerkraft_gewerbesteuer": 45, "uebrige_steuerkraft": 41, "schluesselzuweisungen": 39,
                          "beleg": "HH2027_T1 S. 9; HH2027_ANL3 S. 2 (T7 B01–B03); unverändert seit 2011: T7 B150"},
    }, svg)
    return w


# ------------------------------------------------------------------ C-02 Leuna-Effekt 2028
def c02(sz):
    s2 = {z[0]: z[1:] for z in t19_tabelle("S2")}
    plan28 = zahl_de(s2["2028"][0])
    leuna27 = zahl_de(s2["2027"][1])
    a28 = r1(sz["B1-a"][2028]["kreisumlage"])
    leunaplan28 = zahl_de(s2["2028"][6])
    leuna28_kv = zahl_de(s2["2028"][1])
    pruefe("C-02 Plan 2028 (S. 765)", plan28, 116.0)
    pruefe("C-02 Kreisumlage 2028 nach Angabe Verwaltung (T19 S2)", a28, 110.1)
    pruefe("C-02 Kreisumlage 2028 mit Leunas Plan (T19 S2)", leunaplan28, 102.6)
    pruefe("C-02 Leuna 2027 (ANL3 S. 3)", leuna27, 30.6)
    ergebnis = {z[0]: z[1:] for z in t19_tabelle("S3")}
    erg_leunaplan = zahl_de(ergebnis["2028"][4])
    pruefe("C-02 Ergebnis 2028 mit Leunas Plan (T19 S3)", erg_leunaplan, -69.9)
    werte = [("2027 Planung", 123.7, "Ist"), ("2028 Plan des Kreises", plan28, "Plan"),
             ("2028 mit Angabe Verwaltung zu Leuna", a28, "Risiko"), ("2028 mit Leunas eigenem Plan", leunaplan28, "Risiko")]
    svg = Svg("Kreisumlage 2028: bis zu 13 Mio. EUR weniger als geplant",
              "Kreisumlage 2027 und 2028 in Mio. EUR: Plan des Kreises und zwei Varianten für Leuna.", 760, 400)
    oben, unten, links, rechts = 70, 300, 70, 740
    y = achse_y(svg, 0, 140, 20, oben, unten, links, rechts)
    br = (rechts - links) / len(werte)
    for i, (lab, v, art) in enumerate(werte):
        x0 = links + i * br + br * 0.2
        bw = br * 0.6
        if art == "Ist":
            svg.rect(x0, y(v), bw, y(0) - y(v), GRAU)
        elif art == "Plan":
            svg.rect(x0, y(v), bw, y(0) - y(v), GRAU_H, GRAU, "4 3")
        else:
            svg.rect(x0, y(v), bw, y(0) - y(v), ORANGE_H, ORANGE, "4 3")
        svg.text(x0 + bw / 2, y(v) - 6, de(v), 12, INK, "middle", 600)
        if art == "Risiko":
            svg.text(x0 + bw / 2, y(v) + 18, de(v - plan28, 1, True), 12, ORANGE, "middle", 600)
        for k, teil in enumerate(lab.split(" mit ") if " mit " in lab else [lab]):
            svg.text(x0 + bw / 2, unten + 18 + 14 * k, ("mit " if k else "") + teil, 11.5, INK, "middle")
    svg.quelle("Quelle: Plan HH2027_T1 S. 765; Angabe der Verwaltung vom 07.12.2026 (Leuna 2028 rund 18 Mio. EUR unter 2027);",
               "Leunas Haushaltsplan (T7 B82–B84); übrige 19 Gemeinden +4,7 % je Jahr [M]; Rechnung T19 S2 [R].")
    speichere("C-02", {
        "kreisumlage_mio": {"2027_planung": 123.7, "2027_beleg": "HH2027_ANL3 S. 3",
                            "2028_plan_kreis": plan28, "2028_plan_beleg": "HH2027_T1 S. 765",
                            "2028_angabe_verwaltung": a28, "2028_leunas_plan": leunaplan28,
                            "2028_beleg_varianten": "[R] T19 S2 (out/TABELLEN.md)"},
        "leuna_kreisumlage_mio": {"2027": leuna27, "2028_angabe_verwaltung": leuna28_kv, "2028_leunas_plan": 5.2,
                                  "beleg": "HH2027_ANL3 S. 3; Antwort Amt für Finanzwesen 07.12.2026; T7 B82–B84"},
        "jahresergebnis_2028_mio": {"b1_a": r1(sz["B1-a"][2028]["ergebnis"]), "b1_a_leunas_plan": erg_leunaplan,
                                    "plan": r1(sz["B0"][2028]["ergebnis"]), "beleg": "[R] T19 S3"},
        "gewerbesteuer_leuna_mio": {"2024_ergebnis": 71.6, "2026_plan": 16.6, "2027_plan": 20.25,
                                    "beleg": "Haushaltsplan Leuna 2026/2027 (T7 B60–B63)"},
        "rueckfluss_fag_anteil": [0.6, 0.8], "rueckfluss_beleg": "[M] T7 Abschnitt 5; T19 S2",
    }, svg)


# ------------------------------------------------------------------ C-03 Finanzausgleich (kurz, ohne Grafik)
def c03():
    fag = lies_json(T12 / "konnexitaet.json")["fag"]
    szw = {int(j): r1(v / 1e6) for j, v in fag["411101"]["w"].items()}
    pruefe("C-03 Schlüsselzuweisung 2027 (S. 765)", szw[2027], 21.0)
    pruefe("C-03 Schlüsselzuweisung 2025", szw[2025], 0.0)
    textbeleg("HH2027_T1", 27, r"(2027)/2028 ein Übergangs-FAG")
    speichere("C-03", {
        "schluesselzuweisung_mio": szw, "beleg": "HH2027_T1 S. 765 (Konto 411101), über T12 out/konnexitaet.json",
        "schluesselzuweisung_2024_mio": 21.9, "beleg_2024": "T7 B19",
        "fag_2027": "Übergangs-FAG 2027/2028 angekündigt, Änderung für 2027 liegt nicht vor (HH2027_T1 S. 27)",
    })
    return szw


# ------------------------------------------------------------------ C-04 Konnexität
def c04():
    k = lies_json(T12 / "konnexitaet.json")["summen"]
    a = k["alle"]["2027"]
    m = lambda v: r1(v / 1e6)
    kosten = m(a["aufw"] - a["dl_bund"] - a["dl_land"] + a["gemein"])
    teile = [("Bund", m(a["zahlt_bund"]), BLAU_H), ("Land zweckgebunden", m(a["zahlt_land"]), BLAU_H),
             ("Land Auftragskostenpauschale", m(a["akp"]), BLAU_H),
             ("Gemeinden und Dritte", m(a["zahlt_dritte"]), BLAU_H), ("Kreis selbst", m(a["luecke_nach_akp"]), ORANGE)]
    pruefe("C-04 Kosten gesamt (T12)", kosten, 329.9)
    pruefe("C-04 Kreis trägt (T12)", teile[-1][1], 168.1)
    ue = k["ü"]
    luecke_ue = {"2027_satz_plan": m(ue["2027"]["luecke_nach_akp"]), "2027_satz_ist25": m(ue["2027"]["luecke_nach_akp_ist25"])}
    pruefe("C-04 Lücke übertragene Aufgaben 2027 (T12)", luecke_ue["2027_satz_plan"], 4.9)
    pruefe("C-04 Lücke übertragene Aufgaben 2027 Ist-Satz (T12)", luecke_ue["2027_satz_ist25"], 0.9)
    vor_akp = {j: m(k["alle"][str(j)]["luecke"]) for j in (2025, 2027, 2030)}
    aufg = sorted(lies_csv(T12 / "aufgaben_2027.csv"), key=lambda z: -float(z["luecke"]))
    groesste = [{"aufgabe": z["aufgabe"], "luecke_mio": m(float(z["luecke"])), "wirkungskreis": z["wk_recht"],
                 "seiten": z["seiten"]} for z in aufg if z["wk_recht"] == "e"][:5]
    pruefe("C-04 Jugendhilfe (T12)", groesste[0]["luecke_mio"], 46.5)
    pruefe("C-04 Lücke vor Pauschale 2030 (T12)", vor_akp[2030], 213.5)

    svg = Svg("Der Kreis trägt gut die Hälfte der Kosten zugewiesener Aufgaben selbst",
              "Wer bezahlt 2027 die Aufgaben, die Bund und Land dem Kreis zuweisen (329,9 Mio. EUR mit Gemeinkosten).",
              760, 250)
    links, rechts, yb, hb = 20, 740, 80, 60
    sk = (rechts - links) / kosten
    x = links
    for i, (lab, v, farbe) in enumerate(teile):
        w = v * sk
        svg.rect(x, yb, w - 2, hb, farbe, BLAU if farbe == BLAU_H else None, rx=1)
        svg.text(x + w / 2, yb + hb / 2 + 5, de(v), 13, "#ffffff" if farbe == ORANGE else INK, "middle", 600)
        ly = yb + hb + 20 + 16 * (i % 2)
        svg.text(x + w / 2, ly, lab, 11.5, INK, "middle")
        x += w
    svg.text(20, 62, f"Kosten 2027 insgesamt {de(kosten)} Mio. EUR (ohne Geld, das der Kreis nur weiterreicht)", 12, MUTED)
    svg.quelle("Quelle: T12 Konnexität, Abschnitt 2 (analysen/konnexitaet/out/konnexitaet.json) aus HH2027_T1;",
               "Auftragskostenpauschale S. 765; Gemeinkosten anteilig [M].")
    speichere("C-04", {
        "kosten_2027_mio": kosten, "finanzierung_2027_mio": {lab: v for lab, v, _ in teile},
        "groesste_luecken_eigener_wirkungskreis_2027": groesste,
        "luecke_vor_pauschale_mio": vor_akp, "luecke_uebertragene_aufgaben_mio": luecke_ue,
        "luecke_uebertragene_2030_mio": [4.0, 7.8],
        "beleg": "[R][M] T12 BERICHT Abschnitte 2–3, out/konnexitaet.json; Auftragskostenpauschale HH2027_T1 S. 765",
    }, svg)


# ------------------------------------------------------------------ C-05 Asyl (kurz, ohne Grafik)
def c05():
    pausch = textbeleg("HH2027_T1", 64, r"Fallpauschale ([\d.]+,\d\d) EUR")
    kosten = textbeleg("HH2027_T1", 64, r"mit ([\d.]+,\d\d) EUR über dieser")
    pruefe("C-05 Pauschale", pausch, 13500.0, 0.01)
    pruefe("C-05 Kosten je Person", kosten, 14652.85, 0.01)
    personen = 1300
    fehl = r1(personen * (kosten - pausch) / 1e6) if pausch and kosten else None
    pruefe("C-05 höchstens fehlend (T12 FC)", fehl, 1.5)
    speichere("C-05", {
        "pauschale_eur_je_person": pausch, "kosten_eur_je_person": kosten, "beleg": "HH2027_T1 S. 64",
        "leistungsberechtigte_plan": personen, "beleg_personen": "HH2027_T1 S. 64 (T12 Faktencheck)",
        "hoechstens_fehlend_mio": fehl, "rechenweg": "[R] 1.300 × (14.652,85 − 13.500,00) EUR",
        "erstattung_land_mio": 18.9, "leistungen_mio": 19.2, "beleg_erstattung": "HH2027_T1 S. 63, 575–580 (T12)",
        "kreis_traegt_asyl_mio": 1.7, "beleg_kreis": "[R][M] T12 Abschnitt 4 (Personal und Gemeinkosten)",
    })


# ------------------------------------------------------------------ C-06 Kostenrisiko Jugendhilfe
def c06(sz):
    b = bloecke_th("07")
    ist = {j: r1(-(b[j][18][0] + b[j][10][0])) for j in range(2020, 2026)}
    belege = {j: b[j][18][1] for j in range(2020, 2026)}
    plan = {j: r1(-sz["B0"][j]["jugend_ohne_personal"]) for j in range(2026, 2033)}
    korr = {j: r1(-sz["B1-a"][j]["jugend_ohne_personal"]) for j in range(2027, 2033)}
    pruefe("C-06 Ist 2020 (T19 S1)", ist[2020], 36.4)
    pruefe("C-06 Ist 2025 (T19 S1)", ist[2025], 52.0)
    pruefe("C-06 Plan 2027 (T19 S1)", plan[2027], 62.8)
    th07 = {j: r1(-b[j][18][0]) for j in (2027, 2030)}
    pruefe("C-06 Zuschussbedarf TH 07 2027 (S. 623)", th07[2027], 74.0)
    pruefe("C-06 Zuschussbedarf TH 07 2030 (S. 623)", th07[2030], 85.0)
    luecke = {j: r1(korr[j] - plan[j]) for j in (2028, 2030, 2032)}
    pruefe("C-06 Lücke 2029 (T19 S3)", r1(korr[2029] - plan[2029]), 3.0)
    s1 = {z[0]: z for z in t19_tabelle("S1")}
    rate_ist = s1["Jugend TH 07, Bedarf ohne Personal"][4]
    rate_plan = s1["Jugend TH 07, Bedarf ohne Personal"][5]

    svg = Svg("Jugendhilfe: Der Plan wächst langsamer als das Ist, 2032 fehlen 7,5 Mio. EUR",
              "Zuschussbedarf Teilhaushalt 07 Jugend ohne Personal in Mio. EUR: Ist 2020–2025, Plan bis 2030 "
              "(2031/2032 fortgeschrieben), korrigiert mit dem Ist-Wachstum 2020–2025.", 760, 420)
    jahre = list(range(2020, 2033))
    linien(svg, [("Ist", ist, BLAU, None, ""), ("Plan", {2025: ist[2025], **plan}, GRAU, "6 4", "Plan"),
                 ("korrigiert", {2027: plan[2027], **korr}, ORANGE, "6 4", "korrigiert")],
           jahre, 30, 100, 10, rechts=660)
    legende(svg, 20, 372, [("Ist (Ergebnis)", BLAU, None), ("Plan HH 2027, ab 2031 fortgeschrieben", GRAU, "6 4"),
                           ("korrigiert: Ist-Wachstum 7,4 % je Jahr", ORANGE, "6 4")])
    svg.quelle("Quelle: Ist 2020–2025 und Plan Teilergebnispläne TH 07 (HH2022_HP S. 291 … HH2027_T1 S. 623, Zeilen 10 und 18);",
               "Fortschreibung und Korrektur T19 S1/S3 [R] (analysen/szenarien/out/t19_szenarien.csv).")
    speichere("C-06", {
        "jugend_ohne_personal_mio": {"ist": ist, "ist_belege": belege, "plan": plan, "korrigiert": korr},
        "wachstum_je_jahr": {"ist_2020_2025": rate_ist, "plan_2027_2030": rate_plan, "beleg": "[R] T19 S1"},
        "luecke_korrigiert_gegen_plan_mio": luecke,
        "zuschussbedarf_th07_mio": th07, "beleg_th07": "HH2027_T1 S. 623 (T3 Abschnitt 1)",
        "hze_stationaer_eur_je_fall_monat": {"2026": 7758, "2027": 7618, "beleg": "HH2027_T1 S. 645 (T3 Abschnitt 2)"},
    }, svg)


# ------------------------------------------------------------------ C-07 Investitionen Mittelabfluss
def c07():
    z = lies_csv(T9 / "a4_mittelabfluss.csv")
    reihe = [{"jahr": int(r["jahr"]), "verfuegbar": r1(float(r["verfuegbar_teur"]) / 1000),
              "ist": r1(float(r["ist_teur"]) / 1000), "quote": round(float(r["quote_verfuegbar"]) * 100),
              "uebertrag": r1(float(r["uebertrag_folgejahr_teur"]) / 1000) if r["uebertrag_folgejahr_teur"] else None,
              "beleg": r["beleg_ist"]} for r in z if r["ist_teur"]]
    w = {r["jahr"]: r for r in reihe}
    pruefe("C-07 verfügbar 2025 (A4)", w[2025]["verfuegbar"], 83.8)
    pruefe("C-07 Ist 2025 (A4)", w[2025]["ist"], 11.8)
    pruefe("C-07 Quote 2025 (A4)", w[2025]["quote"], 14, 0.5)
    pruefe("C-07 Übertrag 2025 (A4)", w[2025]["uebertrag"], 51.3)
    mittel = sum(r["quote"] for r in reihe if r["jahr"] <= 2024) / len([r for r in reihe if r["jahr"] <= 2024])
    pruefe("C-07 Quote Mittel 2019–2024 (A4)", round(mittel), 44, 0.5)

    svg = Svg("Höchstens die Hälfte der Investitionsmittel fließt ab, 2025 nur 14 %",
              "Investive Auszahlungen: verfügbare Mittel (Ansatz plus Übertrag) und Ist 2019–2025 in Mio. EUR.", 760, 440)
    oben, unten, links, rechts = 70, 330, 70, 740
    y = achse_y(svg, 0, 90, 15, oben, unten, links, rechts)
    br = (rechts - links) / len(reihe)
    for i, r in enumerate(reihe):
        x0 = links + i * br + br * 0.12
        bw = br * 0.36
        svg.rect(x0, y(r["verfuegbar"]), bw, y(0) - y(r["verfuegbar"]), GRAU_H, GRAU, "4 3")
        svg.rect(x0 + bw + 3, y(r["ist"]), bw, y(0) - y(r["ist"]), BLAU)
        svg.text(x0 + bw / 2, y(r["verfuegbar"]) - 5, de(r["verfuegbar"]), 10.5, MUTED, "middle")
        svg.text(x0 + bw * 1.5 + 3, y(r["ist"]) - 5, de(r["ist"]), 10.5, INK, "middle")
        svg.text(x0 + bw + 1.5, unten + 18, str(r["jahr"]), 11.5, INK, "middle")
        svg.text(x0 + bw + 1.5, unten + 33, f"{r['quote']} %", 11, ORANGE if r["quote"] < 30 else MUTED, "middle", 600)
    svg.rect(20, 382, 12, 12, GRAU_H, GRAU, "3 2")
    svg.text(38, 392, "verfügbar (Ansatz + Übertrag)", 11.5)
    svg.rect(250, 382, 12, 12, BLAU)
    svg.text(268, 392, "ausgezahlt (Ist) · Prozent = Abflussquote", 11.5)
    svg.quelle("Quelle: T9 A4 (analysen/hauptbefunde/out/a4_mittelabfluss.csv) aus Vorberichten und Jahresabschlüssen,",
               "2025: HH2027_T1 S. 20. Quote = Ist ÷ verfügbar [R].")
    speichere("C-07", {"investitionen_mio": reihe, "quote_mittel_2019_2024_pct": round(mittel),
                       "verfuegbar_2026_mio": {"satzung": 79.5, "nach_1_nachtrag": 73.5,
                                               "beleg": "HH2027_T1 S. 20; HH2026_NT1 S. 52 (T9 A4)"},
                       "ansatz_2027_mio": 33.4, "beleg_2027": "HH2027_T1 S. 9"}, svg)


# ------------------------------------------------------------------ C-08 Sondervermögen (kurz, ohne Grafik)
def c08():
    z = lies_csv(T10 / "sv_massnahmen.csv")
    sv = sum(float(r["sv_2026_2030"]) for r in z) / 1e6
    n = len({r["massnahme"] for r in z if float(r["sv_2026_2030"]) > 0})
    pruefe("C-08 eingeplant 2026–2030 (T10 V2)", r1(sv), 32.9)
    # Gegenprobe Anzahl: Finanzierungsquelle 234600 (Sondervermögen) je Maßnahme in Anlage 3 S. 106–112
    in_anlage = sum(seite("HH2027_T1", p).count("234600") for p in range(106, 113))
    pruefe("C-08 Maßnahmen CSV gegen Anlage 3", n, in_anlage, 0)
    pruefe("C-08 Maßnahmen Anlage 3", in_anlage, 13, 0)
    speichere("C-08", {
        "zuteilung_mio": 56.7, "eingeplant_2026_2030_mio": r1(sv), "frei_mio": r1(56.7 - sv), "massnahmen": n,
        "massnahmen_beleg": "Konto 234600 in HH2027_T1 S. 106–112 13-mal; T10 V2 Kernaussage nennt 12 (Abschnitt 3.1: 12 von 13 in früheren Plänen)",
        "beleg": "HH2027_T1 S. 94, Anlage 3 S. 106–112 (T10 V2, out/sv_massnahmen.csv) [R]",
        "kreditaufnahme_2026_gesenkt_mio": 9.6, "beleg_kredit": "HH2027_T1 S. 22 (T10 V2)",
    })


# ------------------------------------------------------------------ C-09 Kredite, Zinsen, VE
def c09():
    s = lies_json(T10 / "t10_atlas.json")["schuldendienst"]
    serie = lambda k, name: {w["jahr"]: (w["wert"], w["art"], w["beleg"]) for se in s[k]["serien"]
                             if se["name"] == name for w in se["werte"]}
    stand = serie("tilgung", "Schuldenstand 31.12.")
    zins = serie("zinsen", "Zinsaufwand Kommunalkredite")
    pruefe("C-09 Schulden 2026 (V1)", r1(stand[2026][0] / 1000), 38.9)
    pruefe("C-09 Schulden 2029 (V1)", r1(stand[2029][0] / 1000), 72.8)
    pruefe("C-09 Schulden 2030 (V1)", r1(stand[2030][0] / 1000), 69.3)
    zins_27_30 = sum(zins[j][0] for j in range(2027, 2031)) / 1000
    pruefe("C-09 Zinsen 2027–2030 (V3)", r1(zins_27_30), 7.1)
    ve = s["ve"]
    pruefe("C-09 VE-Anteil 2028 (V3)", ve["anteil_investitionen_2028_prozent"], 59.4)

    reihe = [{"jahr": j, "wert": r1(stand[j][0] / 1000), "art": "Ist" if j <= 2025 else "Plan",
              "beleg": "[R] HH2027_T1 S. 36, 94, 124 (T10 V1)"} for j in sorted(stand)]
    svg = Svg("Die Kreditschulden steigen ab 2027 auf 72,8 Mio. EUR im Jahr 2029",
              "Schuldenstand Investitionskredite zum 31.12. in Mio. EUR, 2021–2025 Ist, 2026–2030 nach Plan.", 760, 400)
    oben, unten, links, rechts = 70, 320, 70, 740
    y = achse_y(svg, 0, 80, 20, oben, unten, links, rechts)
    br = (rechts - links) / len(reihe)
    for i, r in enumerate(reihe):
        x0 = links + i * br + br * 0.18
        bw = br * 0.64
        if r["art"] == "Ist":
            svg.rect(x0, y(r["wert"]), bw, y(0) - y(r["wert"]), GRAU)
        else:
            svg.rect(x0, y(r["wert"]), bw, y(0) - y(r["wert"]), ORANGE_H, ORANGE, "4 3")
        svg.text(x0 + bw / 2, y(r["wert"]) - 5, de(r["wert"]), 11, INK, "middle")
        svg.text(x0 + bw / 2, unten + 18, str(r["jahr"]), 11.5, INK, "middle")
    svg.rect(20, 357, 12, 12, GRAU)
    svg.text(38, 367, "Ist", 11.5)
    svg.rect(80, 357, 12, 12, ORANGE_H, ORANGE, "3 2")
    svg.text(98, 367, "Plan (ohne Kassenkredite: Finanzmittelbestand 2030 −85,1 Mio. EUR, S. 122)", 11.5)
    svg.quelle("Quelle: T10 V1 (analysen/verbindlichkeiten_ruecklagen/out/t10_atlas.json) aus HH2027_T1 S. 36, 94, 124 [R].")
    speichere("C-09", {
        "schuldenstand_mio": reihe,
        "zinsen_kommunalkredite_tsd": {j: v[0] for j, v in zins.items()}, "zinsen_2027_2030_mio": r1(zins_27_30),
        "beleg_zinsen": "HH2027_T1 S. 36, 767 (T10 V3)",
        "ve_2027_mio": 34.1, "ve_faellig_2028_mio": 25.7, "ve_anteil_investitionen_2028_pct": ve["anteil_investitionen_2028_prozent"],
        "beleg_ve": "HH2027_T1 S. 9, 121, 124 (T10 V3)",
        "kassenkredit_zins_je_prozentpunkt_mio": 0.9, "beleg_kassenkredit": "[M] T10 V3 (Kassenkreditbedarf S. 122)",
        "finanzmittelbestand_2030_mio": -85.1, "beleg_fmb": "HH2027_T1 S. 122",
    }, svg)


# ------------------------------------------------------------------ C-10 Korrigierte Planung
def c10(sz):
    jahre = list(range(2026, 2033))
    pfad_start = sz["B0"][2027]["ergebnis"]
    pfad = {2027 + i: r1(pfad_start * (1 - i / 5)) + 0.0 for i in range(6)}
    reihen = {k: {j: r1(sz[k][j]["ergebnis"]) for j in jahre} for k in ("B0", "B1-a", "B1-b", "B1-c")}
    pruefe("C-10 B1-a 2028 (T19)", reihen["B1-a"][2028], -62.4)
    pruefe("C-10 B1-a 2032 (T19)", reihen["B1-a"][2032], -118.1)
    pruefe("C-10 B1-c 2032 (T19)", reihen["B1-c"][2032], -133.2)
    pruefe("C-10 Plan 2030 (S. 120)", reihen["B0"][2030], -48.0)
    pruefe("C-10 Pfad 2028 (T19 S4b)", pfad[2028], -28.0)
    s3 = [z for z in t19_tabelle("S3") if len(z) == 4 and z[0] in ("Personal", "Jugend ohne Personal",
                                                                   "Soziales ohne Personal", "übrige ohne Personal",
                                                                   "Deckungsmittel TH 10 (darin Kreisumlage)",
                                                                   "Kassenkreditzins")]
    zerlegung = {z[0]: zahl_de(z[3]) for z in s3}
    pruefe("C-10 Zerlegung übrige 2029 (T19 S3)", zerlegung.get("übrige ohne Personal"), -16.0)
    s4 = {z[0]: z[1:] for z in t19_tabelle("S4")}
    ek = {"B0_2029": zahl_de(s4["2029"][0]), "B1a_2029": zahl_de(s4["2029"][1]), "B0_2030": zahl_de(s4["2030"][0])}
    s3j = {z[0]: z[1:] for z in t19_tabelle("S3") if len(z) == 8}
    wie_plan = {j: r1(zahl_de(s3j[str(j)][5]) - reihen["B1-a"][j]) for j in (2028, 2032)}
    pruefe("C-10 übrige wie Plan 2028 (T19 S3)", wie_plan[2028], 9.2)

    svg = Svg("Mit dem bisherigen Kostenwachstum steigt das Defizit bis 2032 auf 118 Mio. EUR",
              "Jahresergebnis 2026–2032 in Mio. EUR: Plan HH 2027 (ab 2031 fortgeschrieben), korrigierte Planung "
              "Szenario a und c, Ausgleichspfad.", 760, 420)
    linien(svg, [("Pfad", pfad, GRAU, "2 3", "Pfad"), ("Plan", reihen["B0"], GRAU, "6 4", "Plan"),
                 ("a", reihen["B1-a"], ORANGE, None, "korrigiert a"),
                 ("c", reihen["B1-c"], ORANGE, "6 4", "korrigiert c")],
           jahre, -140, 0, 20, rechts=640)
    legende(svg, 20, 372, [("Plan HH 2027", GRAU, "6 4"), ("korrigiert a (Leuna wie bisher)", ORANGE, None),
                           ("c (Leuna −20 Mio., übrige −5 %)", ORANGE, "6 4"), ("Ausgleichspfad", GRAU, "2 3")])
    svg.quelle("Quelle: Plan HH2027_T1 S. 120; korrigierte Planung und Pfad T19 S3/S4b [R][M] "
               "(analysen/szenarien/out/t19_szenarien.csv).")
    speichere("C-10", {"jahresergebnis_mio": reihen, "ausgleichspfad_mio": pfad,
                       "zerlegung_abstand_2029_mio": zerlegung, "eigenkapital_mio": ek,
                       "empfindlichkeit_uebrige_wie_plan_mio": wie_plan,
                       "beleg": "[R] T19 S3, S4, S4b; Plan HH2027_T1 S. 120"}, svg)
    return reihen, pfad


# ------------------------------------------------------------------ C-11 Ausgleichspfad und Best Case
def c11(reihen, pfad):
    s6 = t19_tabelle("S6")
    erg = lambda name: next((zahl_de(z[5]) for z in s6 if z[0] == f"→ Ergebnis B1-a mit {name}"), None)
    p1, p2, p3 = erg("Paket 1 „Dämpfen“"), erg("Paket 2 „Konsequent“"), erg("Paket 3 „Inflationsdeckel“")
    s6a = t19_tabelle("S6a")
    best = next((z for z in s6a if z[0].startswith("B „Paket 2 plus“") and z[1] == "2 %" and z[2] == "a"), None)
    best_c = next((z for z in s6a if z[0].startswith("B „Paket 2 plus“") and z[1] == "2 %" and z[2] == "c"), None)
    b32, b_ek, b_pkt = (zahl_de(best[7]), zahl_de(best[8]), zahl_de(best[9])) if best else (None,) * 3
    pruefe("C-11 Paket 1 2032 (T19 S6)", p1, -93.0)
    pruefe("C-11 Paket 2 2032 (T19 S6)", p2, -82.4)
    pruefe("C-11 Paket 3 2032 (T19 S6)", p3, -48.4)
    pruefe("C-11 Best Case 2032 (T19 S6a)", b32, -15.9)
    pruefe("C-11 Best Case Punkte (T19 S6a)", b_pkt, 4.9)
    s7 = {z[0]: z[1:] for z in t19_tabelle("S7")}
    daempfung = {"zulaessig_2032": zahl_de(s7["2032"][3]), "ohne_massnahmen_2032": zahl_de(s7["2032"][4]),
                 "zuschussbedarf_2027": 236.8, "beleg": "[R] T19 S7"}
    pruefe("C-11 zulässiger Zuschussbedarf 2032 (T19 S7)", daempfung["zulaessig_2032"], 213.0)
    best4 = next((z for z in s6a if z[0].startswith("B „Paket 2 plus“") and z[1] == "4 %" and z[2] == "a"), None)
    deckel_diff = r1(zahl_de(best4[7]) - b32) if best4 and b32 is not None else None
    pruefe("C-11 Unterschied Deckel 2 %/4 % 2032 (T19 S6a)", deckel_diff, -23.9)
    s4b = {z[0]: z[1:] for z in t19_tabelle("S4b")}
    noetig = {2028 + i: zahl_de(v) for i, v in enumerate(s4b["nötige Verbesserung gegenüber B1-a"])}
    pruefe("C-11 nötige Verbesserung 2032 (T19 S4b)", noetig[2032], 118.1)
    s4a = {z[0]: zahl_de(z[1]) for z in t19_tabelle("S4a") if len(z) == 3 and z[0] != "Maßnahme 2027"}
    sperre27 = [r1(s4a["Haushaltssperre 5 %, Wirkung 50 %"]), r1(s4a["Haushaltssperre 5 %, Wirkung 100 %"])]
    pruefe("C-11 Sperre 2027 höchstens (T19 S4a)", sperre27[1], 2.0)

    balken = [("ohne Maßnahmen", reihen["B1-a"][2032]), ("Paket 1 Dämpfen", p1), ("Paket 2 Konsequent", p2),
              ("Paket 3 Deckel +2 %", p3), ("Best Case (Paket 2 plus, Deckel 2 %)", b32)]
    svg = Svg("Kein Paket erreicht 2032 den Ausgleich, der Best Case lässt rund 16 Mio. EUR offen",
              "Jahresergebnis 2032 in Mio. EUR im Szenario a (Leuna wie bisher) ohne und mit Maßnahmenpaketen; Ziel 0.",
              760, 380)
    links, rechts, oben = 260, 720, 60
    vmin = -140
    t = vmin
    while t <= 0:
        xx = rechts - (t / vmin) * (rechts - links)
        svg.linie(xx, oben, xx, oben + 5 * 46, MUTED if t == 0 else GRID, 1)
        svg.text(xx, oben + 5 * 46 + 16, de(t, 0), 11, MUTED, "middle")
        t += 20
    for i, (lab, v) in enumerate(balken):
        yy = oben + 8 + i * 46
        w = (v / vmin) * (rechts - links)
        farbe = ORANGE if i == 0 else ORANGE_H
        svg.rect(rechts - w, yy, w, 28, farbe, None if i == 0 else ORANGE)
        svg.text(links - 10, yy + 19, lab, 12, INK, "end")
        svg.text(rechts - w - 6, yy + 19, de(v), 12, INK, "end", 600)
    svg.text(rechts + 4, oben - 6, "Ziel 0", 11, MUTED, "middle")
    svg.quelle("Quelle: T19 S6, S6a [R][M] (analysen/szenarien/out/TABELLEN.md). Ausgleichspfad: Fehlbetrag 2027",
               "(35,0 Mio. EUR, HH2027_T1 S. 120) sinkt in fünf gleichen Schritten auf 0 im Jahr 2032.")
    speichere("C-11", {
        "ausgleichspfad_mio": pfad, "noetige_verbesserung_gegen_b1a_mio": noetig,
        "ergebnis_2032_mio": {lab: v for lab, v in balken},
        "best_case": {"ergebnis_2032_a": b32, "ergebnis_2032_c": zahl_de(best_c[7]) if best_c else None,
                      "eigenkapital_ende_2032": b_ek, "hebesatzpunkte_bis_ausgleich_2032": b_pkt,
                      "hebesatzpunkte_c": zahl_de(best_c[9]) if best_c else None},
        "notwendige_daempfung_th01_09_mio": daempfung, "best_case_deckel_4_minus_2_pct_2032_mio": deckel_diff,
        "haushaltssperre_5pct_2027_mio": sperre27, "beleg_sperre": "[R] T19 S4a",
        "beleg": "[R][M] T19 S4b, S5, S6, S6a (analysen/szenarien/out/TABELLEN.md, t19_hebel.csv)",
    }, svg)


# ------------------------------------------------------------------ C-00 Kapitelanfang (00_kapitelanfang.md): Übersichtsgrafik
def c00(sz):
    s3 = {z[0]: zahl_de(z[3]) for z in t19_tabelle("S3") if len(z) == 4 and z[0] != "Block"}
    namen = [("übrige Bereiche (Schulen, Straßen, Verwaltung, Kultur)", "übrige ohne Personal"),
             ("Personal", "Personal"), ("Soziales", "Soziales ohne Personal"), ("Jugend", "Jugend ohne Personal"),
             ("Kreisumlage", "Deckungsmittel TH 10 (darin Kreisumlage)"), ("Zinsen Kassenkredit", "Kassenkreditzins")]
    werte = [(lab, -s3[k]) for lab, k in namen]
    summe = r1(sum(v for _, v in werte))
    pruefe("C-00 Abstand 2029 (T19 S3)", r1(sz["B0"][2029]["ergebnis"] - sz["B1-a"][2029]["ergebnis"]), summe, 0.15)
    svg = Svg("2029 fehlen 32 Mio. EUR mehr als geplant, vor allem durch Kostenwachstum",
              "Abstand korrigierte Planung (Szenario a) zum Plan 2029 nach Blöcken in Mio. EUR.", 760, 330)
    links, rechts, oben = 330, 700, 56
    vmax = 20
    for t in range(0, vmax + 1, 5):
        xx = links + t / vmax * (rechts - links)
        svg.linie(xx, oben, xx, oben + len(werte) * 36, MUTED if t == 0 else GRID, 1)
        svg.text(xx, oben + len(werte) * 36 + 16, de(t, 0), 11, MUTED, "middle")
    for i, (lab, v) in enumerate(werte):
        yy = oben + 6 + i * 36
        svg.rect(links, yy, v / vmax * (rechts - links), 24, ORANGE)
        svg.text(links - 10, yy + 17, lab, 12, INK, "end")
        svg.text(links + v / vmax * (rechts - links) + 6, yy + 17, de(v), 12, INK, "start", 600)
    svg.quelle(f"Quelle: T19 S3 [R]: Plan HH2027_T1 S. 120 gegen korrigierte Planung (C-10); zusammen {de(summe)} Mio. EUR.")
    speichere("C-00", {"abstand_2029_mio": {lab: r1(v) for lab, v in werte}, "summe_mio": summe,
                       "beleg": "[R] T19 S3 (Zerlegung 2029)"}, svg)


def main():
    sz = t19_szenarien()
    hebel = t19_hebel()
    c00(sz)
    c01(hebel, sz)
    c02(sz)
    c03()
    c04()
    c05()
    c06(sz)
    c07()
    c08()
    c09()
    reihen, pfad = c10(sz)
    c11(reihen, pfad)
    if FEHLER:
        print("Gegenproben gescheitert:\n- " + "\n- ".join(FEHLER))
        return 1
    print("C-00 bis C-11: Daten und Grafiken geschrieben, alle Gegenproben bestanden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
