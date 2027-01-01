#!/usr/bin/env python3
"""Daten und Grafiken für den Hauptabschnitt V „Vermögen, Investitionen und Förderung“ der Gesamtanalyse.

Liest db/haushalt.sqlite (HH 2027 mit Ist 2025: Kontenebene der Teilergebnispläne, Finanzplan S. 121,
Seitentexte Vorbericht), data/hhJJJJ/plaene.csv (Ist der Vorjahre), data/ja/ja_eckwerte.csv (Jahresabschlüsse)
sowie die gemergten Ausgaben von T9 A4 (Mittelabfluss) und T10 V2 (Sondervermögen). Werte, die nur im
Jahresabschluss als Text stehen, sind als Konstante mit Fundstelle eingetragen (QUERBUDGET_NETTO).
Jede Zahl steht mit Beleg in daten/<id>.json; Text und Grafik lesen dieselben Werte. Gegenproben: Exit 1 bei Abweichung.

V-03 und V-04 sind die früheren Punkte C-07 (Mittelabfluss) und C-08 (Sondervermögen); ihr Code kommt unverändert
aus erzeuge_c.py (Umzug in den Hauptabschnitt V, Christian 20.12.2026).

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_v.py
Schreibt: gesamtanalyse/V_vermoegen/{daten,grafiken}/
"""
import csv
import glob
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402  gemeinsame SVG-Bausteine

ROOT = Path(__file__).resolve().parents[2]
GA = ROOT / "gesamtanalyse"
ZIEL = GA / "V_vermoegen"
DB = ROOT / "db" / "haushalt.sqlite"
T9 = ROOT / "analysen" / "hauptbefunde" / "out"
T10 = ROOT / "analysen" / "verbindlichkeiten_ruecklagen" / "out"
SKRIPT = "gesamtanalyse/werkzeuge/erzeuge_v.py"
HH = "HH2027_T1"
JAHRE_PLAN = range(2025, 2031)

FEHLER = []

# Netto-Abschreibungen Ist laut Jahresabschluss, Querbudget 99-2 (Abschreibungen minus Erträge aus Sonderposten;
# 2019–2021 einschließlich Buchverlusten). Nur als Text im JA, darum Konstante mit Fundstelle.
QUERBUDGET_NETTO = {
    2019: (5.77, "JA 2019 S. 53"), 2020: (5.26, "JA 2020/21 S. 55"), 2021: (5.23, "JA 2020/21 S. 62"),
    2022: (5.35, "JA 2022 S. 50"), 2023: (5.28, "JA 2023 S. 55"), 2024: (5.26, "JA 2024 S. 58"),
}


def pruefe(name, ist, soll, tol=0.05):
    if ist is None or abs(ist - soll) > tol:
        FEHLER.append(f"{name}: {ist} statt {soll}")


def r1(x):
    return None if x is None else round(x, 1)


def r2(x):
    return None if x is None else round(x, 2)


def db():
    return sqlite3.connect(DB)


def seite(dok, s):
    r = db().execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()
    return re.sub(r"\s+", " ", r[0]) if r else ""


def zahl(t):
    return float(t.replace(".", "").replace(",", "."))


def textbeleg(dok, s, muster, n=1):
    """Zahlen aus dem Seitentext (eine Gruppe oder mehrere)."""
    m = re.search(muster, seite(dok, s))
    if not m:
        FEHLER.append(f"Textbeleg {dok} S. {s} nicht gefunden: {muster}")
        return None if n == 1 else [None] * n
    werte = [zahl(x) for x in m.groups()]
    return werte[0] if n == 1 else werte


def konto(konten, produkte=None):
    """Summe Kontenebene der Teilergebnispläne HH 2027 (Seite >= 200; S. 97–116 sind Anlagen) je Jahr, Mio. EUR."""
    sql = (f"select jahr, sum(betrag_eur) from wert where dokument_id=? and planjahr=2027 and ebene='konto' "
           f"and seite>=200 and sachkonto in ({','.join('?' * len(konten))})")
    par = [HH, *konten]
    if produkte:
        sql += f" and produkt_nr in ({','.join('?' * len(produkte))})"
        par += produkte
    return {j: v / 1e6 for j, v in db().execute(sql + " group by jahr", par)}


def finanzplan(zeile):
    return {j: v / 1e6 for j, v in db().execute(
        "select jahr, betrag_eur from wert where dokument_id=? and seite=121 and plan='Finanzplan' and ebene='gesamt' "
        "and zeile_nr=?", (HH, zeile))}


def lies_csv(pfad, trenn=","):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=trenn))


def ist_vorjahre(konten=None, zeile=None):
    """Ist (Spalte Ergebnis) aus den Plänen zwei Jahre später: Konten (Teilergebnispläne) oder Gesamtzeile."""
    out = {}
    for f in sorted(glob.glob(str(ROOT / "data" / "hh20*" / "plaene.csv"))):
        summe, beleg = {}, {}
        for r in lies_csv(f):
            if r["art"] not in ("Ergebnis", "Ist"):
                continue
            if zeile and r["ebene"] == "gesamt" and r["zeile_nr"] == zeile and r["plan"].startswith("Ergebnis"):
                j = int(r["jahr"])
                summe[j] = summe.get(j, 0) + float(r["betrag_eur"])
                beleg[j] = f"{r['dokument_id']} S. {r['seite']}"
            if konten and r["ebene"] == "konto" and r["sachkonto"][:6] in konten and r["seite"].isdigit() \
                    and int(r["seite"]) >= 200 and r["betrag_eur"]:
                j = int(r["jahr"])
                summe[j] = summe.get(j, 0) + float(r["betrag_eur"])
                beleg[j] = r["dokument_id"]
        for j, v in summe.items():
            out.setdefault(j, (v / 1e6, beleg[j]))
    return out


def ja_invest():
    """Investitionstätigkeit Ist 2019–2024 aus den Jahresabschlüssen."""
    w = {}
    for r in lies_csv(ROOT / "data" / "ja" / "ja_eckwerte.csv", ";"):
        if r["rechenwerk"] == "Finanzrechnung" and r["abschnitt"] == "Investitionstätigkeit" \
                and r["spalte"] == f"Ist {r['ja_jahr']}" and r["position"] in ("Einzahlungen", "Auszahlungen"):
            w.setdefault(int(r["ja_jahr"]), {})[r["position"]] = (float(r["betrag_eur"]) / 1e6,
                                                                  f"{r['dokument_id']} S. {r['seite']}")
    return w


def speichere(pid, daten, svg=None):
    g.speichere(ZIEL, pid, daten, svg, erzeugt_von=SKRIPT)


# ------------------------------------------------------------------ Grundreihen
def grundreihen():
    abschr = {j: v for j, (v, _) in ist_vorjahre(zeile="16").items()}
    beleg_abschr = {j: b for j, (_, b) in ist_vorjahre(zeile="16").items()}
    pruefe("Abschreibungen Ist 2020", r2(abschr[2020]), 10.54, 0.01)
    pruefe("Abschreibungen Ist 2025", r2(abschr[2025]), 15.42, 0.01)
    # Plan 2026–2030 und Nettoabschreibungen laut Vorbericht S. 37
    t37 = r"Abschreibungen ([\d.,]+) ([\d.,]+) ([\d.,]+) ([\d.,]+) ([\d.,]+) Wertveränderungen"
    plan_abschr = textbeleg(HH, 37, t37, 5)
    netto_plan = textbeleg(HH, 37, r"Nettoabschreibungen inkl\. Wertveränderungen ([\d.,]+) ([\d.,]+) ([\d.,]+) "
                                    r"([\d.,]+) ([\d.,]+)", 5)
    sopo_plan = textbeleg(HH, 37, r"Erträge aus Auflösung SoPo ([\d.,]+) ([\d.,]+) ([\d.,]+) ([\d.,]+) ([\d.,]+)", 5)
    for i, j in enumerate(range(2026, 2031)):
        abschr[j] = plan_abschr[i] / 1000
        beleg_abschr[j] = f"{HH} S. 37"
    # Ist 2025 netto: Kontenebene (571100 minus Auflösung Sonderposten 453100, 453103 Investpauschale, 453400)
    k_abs = konto(["571100"])
    k_sopo = konto(["453100", "453103", "453400"])
    pruefe("Abschreibungen 2025 Konten = Gesamtzeile", r1(k_abs[2025]), r1(abschr[2025]), 0.1)
    netto = {j: (v, b) for j, (v, b) in QUERBUDGET_NETTO.items()}
    netto[2025] = (r2(k_abs[2025] - k_sopo[2025]), f"{HH} Kontenebene 571100 − 453100/453103/453400")
    for i, j in enumerate(range(2026, 2031)):
        netto[j] = (netto_plan[i] / 1000, f"{HH} S. 37 (inkl. Wertveränderungen)")
    pruefe("Netto 2025", r2(netto[2025][0]), 5.62, 0.01)
    pruefe("Netto 2030 (S. 37)", r2(netto[2030][0]), 7.91, 0.01)
    sopo = {2025: k_sopo[2025], **{j: sopo_plan[i] / 1000 for i, j in enumerate(range(2026, 2031))}}

    inv = ja_invest()
    ein, aus = finanzplan("17"), finanzplan("22")
    einz = {j: v["Einzahlungen"] for j, v in inv.items()}
    ausz = {j: v["Auszahlungen"] for j, v in inv.items()}
    for j in JAHRE_PLAN:
        einz[j] = (ein[j], f"{HH} S. 121 Z. 17")
        ausz[j] = (aus[j], f"{HH} S. 121 Z. 22")
    pruefe("Investitionen Ist 2020", r2(ausz[2020][0]), 12.51, 0.01)
    pruefe("Einzahlungen Ist 2020", r2(einz[2020][0]), 8.29, 0.01)
    pruefe("Investitionen Ist 2025", r2(ausz[2025][0]), 11.77, 0.01)
    pruefe("Einzahlungen Ist 2025", r2(einz[2025][0]), 19.45, 0.01)

    zert, zauf = finanzplan("7"), finanzplan("14")
    zins = {j: zert[j] - zauf[j] for j in JAHRE_PLAN}          # + = Überschuss
    pruefe("Zinssaldo 2025", r2(zins[2025]), 1.01, 0.01)
    pruefe("Zinssaldo 2030", r2(zins[2030]), -2.29, 0.01)
    return abschr, beleg_abschr, netto, sopo, einz, ausz, zins, zert, zauf


def steigerung(a, b, jahre=5):
    return round((b / a - 1) * 100), round(((b / a) ** (1 / jahre) - 1) * 100, 1)


# ------------------------------------------------------------------ V-00 Kapitelanfang
def v00(abschr, netto, einz, ausz):
    # Bilanz 31.12.2025 aus den Bilanzkennzahlen des Vorberichts (JA 2025 erstellt, ungeprüft)
    av, gk = textbeleg(HH, 23, r"Anlagevermögen x 100 ([\d.,]+) x 100 Gesamtvermögen ([\d.,]+)", 2)
    ek = textbeleg(HH, 23, r"Eigenkapital x 100 ([\d.,]+) x 100 Gesamtkapital")
    ek_sopo = textbeleg(HH, 23, r"Eigenkapital \+ Sonderposten x 100 ([\d.,]+) x 100")
    fk = textbeleg(HH, 24, r"Fremdkapital x 100 ([\d.,]+) x 100 Gesamtkapital")
    lm, kv = textbeleg(HH, 25, r"liquide Mittel x 100 ([\d.,]+) x 100 kurzfristige Verbindlichkeiten ([\d.,]+)", 2)
    lm_kf = textbeleg(HH, 25, r"liquide Mittel \+ kurzfristige Forderungen ([\d.,]+) x 100")
    m = lambda x: r1(x / 1e6)
    bilanz_2025 = {"anlagevermoegen": m(av), "gesamtkapital": m(gk), "eigenkapital": m(ek),
                   "sonderposten_ohne_gebuehrenausgleich": m(ek_sopo - ek), "fremdkapital": m(fk),
                   "liquide_mittel": m(lm), "kurzfristige_forderungen": m(lm_kf - lm),
                   "investitionskredite": m(fk - kv), "passive_rap_rest": m(gk - ek_sopo - fk),
                   "eigenkapitalquote_pct": r1(ek / gk * 100),
                   "beleg": f"{HH} S. 22–25 (Bilanzkennzahlen 2025 mit Zähler und Nenner; Rückrechnung, "
                            "Methode an JA 2024 S. 12–13 exakt bestätigt)"}
    pruefe("Bilanz 2025 Eigenkapital", bilanz_2025["eigenkapital"], 168.5)
    pruefe("Bilanz 2025 Sonderposten", bilanz_2025["sonderposten_ohne_gebuehrenausgleich"], 167.8)
    pruefe("Bilanz 2025 Investitionskredite", bilanz_2025["investitionskredite"], 42.2)
    bilanz_2024 = {"anlagevermoegen": 273.6, "liquide_mittel": 45.7, "eigenkapital": 139.8,
                   "sonderposten_ohne_gebuehrenausgleich": 169.1, "investitionskredite": 43.3,
                   "beleg": "JA 2024 S. 12–13 (data/ja/ja_eckwerte.csv; Sonderposten 2.1 + 2.4 + 2.5)"}
    s_ein = sum(einz[j][0] for j in range(2019, 2026))
    s_aus = sum(ausz[j][0] for j in range(2019, 2026))
    ga, gj = steigerung(abschr[2020], abschr[2025])
    na, nj = steigerung(netto[2020][0], netto[2025][0])
    speichere("V-00", {
        "grundrechnung": {"kosten_abschreibungen": [r2(abschr[2020]), r2(abschr[2025])],
                          "zuschuss_netto_belastung": [r2(netto[2020][0]), r2(netto[2025][0])],
                          "steigerung_kosten_pct": [ga, gj], "steigerung_zuschuss_pct": [na, nj],
                          "beleg": "HH2022_HP S. 112, HH2027_T1 S. 120; JA 2020/21 S. 55; HH2027_T1 Kontenebene"},
        "foerder_und_pauschalquote_2019_2025_pct": round(s_ein / s_aus * 100),
        "investitionen_2019_2025_mio": r1(s_aus), "einzahlungen_2019_2025_mio": r1(s_ein),
        "bilanz_2024": bilanz_2024, "bilanz_2025": bilanz_2025,
    })
    return bilanz_2025


# ------------------------------------------------------------------ V-01 Feste Folgelast
def v01(abschr, netto, sopo, zins, zert, zauf):
    jahre = list(range(2019, 2031))
    folgelast = {j: netto[j][0] - zins.get(j, 0) for j in jahre}
    pruefe("Folgelast 2025", r1(folgelast[2025]), 4.6)
    pruefe("Folgelast 2030", r1(folgelast[2030]), 10.2)
    kredit = textbeleg(HH, 35, r"Aufnahme Kommunalkredit ([\d.,]+) TEUR")

    svg = g.Svg("Die feste Folgelast aus Anlagen und Zinsen verdoppelt sich von 2025 bis 2030",
                "Netto-Abschreibung (Abschreibungen minus Erträge aus Sonderposten) 2019–2030 in Mio. EUR, "
                "ab 2025 zuzüglich Zinslast bzw. abzüglich Zinsüberschuss; 2019–2025 Ist, 2026–2030 Plan HH 2027.",
                760, 400)
    oben, unten, links, rechts = 50, 320, 60, 745
    y = g.achse_y(svg, -2, 12, 2, oben, unten, links, rechts)
    br = (rechts - links) / len(jahre)
    for i, j in enumerate(jahre):
        x, w = links + i * br + br * 0.17, br * 0.66
        n, z = netto[j][0], zins.get(j, 0)
        plan = j > 2025
        svg.rect(x, y(n), w, y(0) - y(n), g.GUT_HELL if plan else g.GUT, g.GUT if plan else None,
                 g.STRICH_PLAN if plan else None)
        top = y(n)
        if z < 0:
            svg.rect(x, y(n - z), w, y(n) - y(n - z), g.SCHLECHT)
            top = y(n - z)
        elif z > 0:
            svg.rect(x, y(0), w, y(-z) - y(0), g.IST_HELL, g.IST)
        svg.text(x + w / 2, top - 5, g.de(folgelast[j]), 11, g.TEXT, "middle", 600 if j >= 2025 else None)
        svg.text(x + w / 2, unten + 18, str(j), 11.5, g.TEXT, "middle")
    g.legende(svg, 60, 375, [("Netto-Abschreibung Ist", g.GUT, "flaeche"), ("Plan", g.GUT, "flaeche_plan"),
                             ("Zinslast", g.SCHLECHT, "flaeche"), ("Zinsüberschuss", g.IST, "flaeche_plan")])
    speichere("V-01", {
        "netto_abschreibung_mio": {str(j): {"wert": r2(netto[j][0]), "beleg": netto[j][1]} for j in jahre},
        "abschreibungen_mio": {str(j): r2(abschr[j]) for j in JAHRE_PLAN},
        "ertraege_sonderposten_mio": {str(j): r2(sopo[j]) for j in JAHRE_PLAN},
        "zinsertraege_mio": {str(j): r2(zert[j]) for j in JAHRE_PLAN},
        "zinsaufwand_mio": {str(j): r2(zauf[j]) for j in JAHRE_PLAN},
        "zinssaldo_mio": {str(j): r2(zins[j]) for j in JAHRE_PLAN},
        "folgelast_mio": {str(j): r2(folgelast[j]) for j in JAHRE_PLAN},
        "anstieg_2025_2030_mio": {"netto_abschreibung": r1(netto[2030][0] - netto[2025][0]),
                                  "zinssaldo": r1(zins[2025] - zins[2030]),
                                  "folgelast": r1(folgelast[2030] - folgelast[2025])},
        "kreditaufnahme_2027_mio": r1(kredit / 1000),
        "beleg": f"{HH} S. 37 (Plan), S. 121 Z. 7/14 (Zinsen), S. 35 (Kredit); Ist 2019–2024 Jahresabschlüsse (Querbudget 99-2)",
    }, svg)
    svg.schreibe(ZIEL / "grafiken" / "AH-V_2.svg")   # seit der Verdichtung 01.01.2027 im Anhang


# ------------------------------------------------------------------ V-02 Was der Plan nicht enthält
def v02():
    geb_ist = ist_vorjahre(konten={"521100", "521101", "521102"})
    geb_plan = konto(["521100", "521101", "521102"])
    str_ist = ist_vorjahre(konten={"522100"})
    str_plan = konto(["522100"], ["54211"])
    gebaeude = {j: (v, b) for j, (v, b) in geb_ist.items() if j in (2018, 2021, 2023, 2024)}
    strassen = {j: (v, b) for j, (v, b) in str_ist.items() if j in (2018, 2021, 2023, 2024)}
    for j in JAHRE_PLAN:
        gebaeude[j] = (geb_plan[j], f"{HH} Kontenebene")
        strassen[j] = (str_plan[j], f"{HH} S. 743")
    pruefe("Gebäude Ist 2025", r1(gebaeude[2025][0]), 10.4)
    pruefe("Gebäude Plan 2029", r1(gebaeude[2029][0]), 3.9)
    pruefe("Straßen Ist 2025", r1(strassen[2025][0]), 10.2)
    # Anlage 2: Summe „Werterhaltung gesamt“ = Kontensumme; Zahl der Einzelmaßnahmen 521102 mit Betrag
    c = db()
    anl = dict(c.execute("""select w.jahr, sum(w.betrag_eur)/1e6 from wert w join anlage_zeile z on z.zeile_id=w.anlage_zeile_id
        where z.dokument_id=? and z.anlage='Anl2_Erhaltung' and z.bezeichnung='Werterhaltung gesamt' group by w.jahr""", (HH,)))
    for j in range(2026, 2031):
        pruefe(f"Anlage 2 = Konten {j}", r2(anl[j]), r2(geb_plan[j]), 0.01)
    massn = dict(c.execute("""select w.jahr, count(distinct z.massnahme_nr) from wert w join anlage_zeile z on z.zeile_id=w.anlage_zeile_id
        where z.dokument_id=? and z.anlage='Anl2_Erhaltung' and z.sachkonto='521102' and z.zeilentyp='Detail'
        and z.massnahme_nr is not null and w.betrag_eur>0 group by w.jahr""", (HH,)))
    pruefe("Einzelmaßnahmen 2027", massn[2027], 35, 0)
    pruefe("Einzelmaßnahmen 2029", massn[2029], 10, 0)
    # Förderenden und Ersatz
    oegd_zuw = konto(["414105"], ["41411", "41431", "41441"])
    oegd_pers = konto(["501200"], ["41411", "41431", "41441"])
    ssa_zuw = konto(["414105"], ["36311"])
    ssa_sach = konto(["531809"], ["36311"])
    ssa_pers = konto(["501200"], ["36311"])
    it_abs = konto(["571100"], ["24321"])
    it_sopo = konto(["453100"], ["24321"])
    pruefe("ÖGD Zuweisung 2026", r2(oegd_zuw[2026]), 0.89, 0.01)
    pruefe("ÖGD Zuweisung 2027", r2(oegd_zuw[2027]), 0.09, 0.01)

    jahre = sorted(gebaeude)
    svg = g.Svg("Nach dem Abbau des Sanierungsstaus sinkt die geplante Werterhaltung ab 2028 wieder",
                "Erhaltungsaufwand Gebäude (Konten 521100–521102) und Unterhalt Kreisstraßen (Konto 522100) in Mio. EUR; "
                "Ist 2018–2025, Plan 2026–2030 HH 2027.", 760, 380)
    oben, unten, links, rechts = 40, 310, 60, 745
    y = g.achse_y(svg, 0, 14, 2, oben, unten, links, rechts)
    br = (rechts - links) / len(jahre)
    for i, j in enumerate(jahre):
        x, w = links + i * br + br * 0.1, br * 0.38
        plan = j > 2025
        for d, (v, farbe) in enumerate([(gebaeude[j][0], g.GUT), (strassen[j][0], g.SCHLECHT)]):
            hell = g.GUT_HELL if farbe == g.GUT else g.SCHLECHT_HELL
            xx = x + d * (w + 2)
            svg.rect(xx, y(v), w, y(0) - y(v), hell if plan else farbe, farbe if plan else None,
                     g.STRICH_PLAN if plan else None)
            svg.text(xx + w / 2, y(v) - 4, g.de(v), 9.5, g.TEXT, "middle")
        svg.text(x + w + 1, unten + 18, str(j), 11.5, g.TEXT, "middle")
    xs = links + 5 * br - 2
    svg.linie(xs, oben, xs, unten, g.GEDAEMPFT, 1, "3 3")
    g.legende(svg, 60, 360, [("Gebäude", g.GUT, "flaeche"), ("Kreisstraßen", g.SCHLECHT, "flaeche"),
                             ("Plan HH 2027", g.IST, "flaeche_plan")])
    speichere("V-02", {
        "gebaeude_mio": {str(j): {"wert": r2(v), "beleg": b} for j, (v, b) in sorted(gebaeude.items())},
        "kreisstrassen_mio": {str(j): {"wert": r2(v), "beleg": b} for j, (v, b) in sorted(strassen.items())},
        "einzelmassnahmen_521102": {str(j): massn[j] for j in sorted(massn)},
        "beleg_anlage2": f"{HH} Anlage 2 Erhaltungsaufwand S. 97–102 (Summe „Werterhaltung gesamt“ = Kontensumme)",
        "oegd_pakt": {"zuweisung_414105_mio": {str(j): r2(oegd_zuw[j]) for j in JAHRE_PLAN},
                      "personal_501200_mio": {str(j): r2(oegd_pers[j]) for j in JAHRE_PLAN},
                      "beleg": f"{HH} S. 691, 697, 702 (Produkte 41411, 41431, 41441)"},
        "schulsozialarbeit_esf": {"zuweisung_414105_mio": {str(j): r2(ssa_zuw[j]) for j in JAHRE_PLAN},
                                  "sachaufwand_531809_mio": {str(j): r2(ssa_sach[j]) for j in JAHRE_PLAN},
                                  "personal_501200_mio": {str(j): r2(ssa_pers[j]) for j in JAHRE_PLAN},
                                  "beleg": f"{HH} S. 96 (ESF+ 08/2024–07/2028), S. 639–640 (Produkt 36311)"},
        "schul_it_digitalpakt": {"abschreibung_mio": {str(j): r2(it_abs[j]) for j in JAHRE_PLAN},
                                 "aufloesung_sonderposten_mio": {str(j): r2(it_sopo[j]) for j in JAHRE_PLAN},
                                 "beleg": f"{HH} S. 108 (Maßnahmen 01.0200, 06.0062, 06.0063), S. 459–460"},
        "groesse_ab_2028_hinweis": "Einschätzung [E] aus dem Abstand zum Ist 2024–2027; nicht addierbar mit anderen Kapiteln",
    }, svg)


# ------------------------------------------------------------------ V-03 Mittelabfluss und gebundenes Geld (früher C-07)
def v03():
    z = lies_csv(T9 / "a4_mittelabfluss.csv", ";")
    reihe = [{"jahr": int(r["jahr"]), "verfuegbar": r1(float(r["verfuegbar_teur"]) / 1000),
              "ist": r1(float(r["ist_teur"]) / 1000), "quote": round(float(r["quote_verfuegbar"]) * 100),
              "uebertrag": r1(float(r["uebertrag_folgejahr_teur"]) / 1000) if r["uebertrag_folgejahr_teur"] else None,
              "beleg": r["beleg_ist"]} for r in z if r["ist_teur"]]
    w = {r["jahr"]: r for r in reihe}
    pruefe("V-03 verfügbar 2025 (A4)", w[2025]["verfuegbar"], 83.8)
    pruefe("V-03 Ist 2025 (A4)", w[2025]["ist"], 11.8)
    pruefe("V-03 Quote 2025 (A4)", w[2025]["quote"], 14, 0.5)
    pruefe("V-03 Übertrag 2025 (A4)", w[2025]["uebertrag"], 51.3)
    mittel = sum(r["quote"] for r in reihe if r["jahr"] <= 2024) / len([r for r in reihe if r["jahr"] <= 2024])
    pruefe("V-03 Quote Mittel 2019–2024 (A4)", round(mittel), 44, 0.5)
    fmb = textbeleg(HH, 35, r"Zahlungsmittelbestand am 31\.12\.2025 beträgt ([\d.,]+) TEUR")
    fmb_reihe = textbeleg(HH, 35, r"Finanzmittelbestand ([\d.,]+) ([\d.,]+) ([\d.,]+) (-?[\d.,]+) (-?[\d.,]+) (-?[\d.,]+)", 6)
    sr = textbeleg(HH, 92, r"Bestand der Sonderrücklage für Investitionen Stand 31\.12\.2025: ([\d.,]+) TEUR")
    sr_he = textbeleg(HH, 92, r"Finanzierung Haushaltsermächtigungen netto aus 2025: -([\d.,]+) TEUR")
    sr_2026 = textbeleg(HH, 92, r"voraussichtlicher Stand 31\.12\.2026 ([\d.,]+) TEUR")
    ve = textbeleg(HH, 34, r"Verpflichtungsermächtigungen in Höhe von ([\d.,]+) TEUR")
    ve_hoch = textbeleg(HH, 34, r"Hochbau ([\d.,]+) TEUR")
    pruefe("V-03 Zahlungsmittel 2025", r1(fmb / 1000), 109.2)
    pruefe("V-03 VE 2027", r1(ve / 1000), 34.1)

    svg = g.Svg("Höchstens die Hälfte der Investitionsmittel fließt ab, 2025 nur 14 %",
                "Investive Auszahlungen: verfügbare Mittel (Ansatz plus Übertrag) und Ist 2019–2025 in Mio. EUR.", 760, 440)
    oben, unten, links, rechts = 70, 330, 70, 740
    y = g.achse_y(svg, 0, 90, 15, oben, unten, links, rechts)
    br = (rechts - links) / len(reihe)
    for i, r in enumerate(reihe):
        x0 = links + i * br + br * 0.12
        bw = br * 0.36
        svg.rect(x0, y(r["verfuegbar"]), bw, y(0) - y(r["verfuegbar"]), g.IST_HELL, g.IST, "4 3")
        svg.rect(x0 + bw + 3, y(r["ist"]), bw, y(0) - y(r["ist"]), g.GUT)
        svg.text(x0 + bw / 2, y(r["verfuegbar"]) - 5, g.de(r["verfuegbar"]), 10.5, g.GEDAEMPFT, "middle")
        svg.text(x0 + bw * 1.5 + 3, y(r["ist"]) - 5, g.de(r["ist"]), 10.5, g.TEXT, "middle")
        svg.text(x0 + bw + 1.5, unten + 18, str(r["jahr"]), 11.5, g.TEXT, "middle")
        svg.text(x0 + bw + 1.5, unten + 33, f"{r['quote']} %", 11, g.SCHLECHT if r["quote"] < 30 else g.GEDAEMPFT,
                 "middle", 600)
    svg.rect(20, 382, 12, 12, g.IST_HELL, g.IST, "3 2")
    svg.text(38, 392, "verfügbar (Ansatz + Übertrag)", 11.5)
    svg.rect(250, 382, 12, 12, g.GUT)
    svg.text(268, 392, "ausgezahlt (Ist) · Prozent = Abflussquote", 11.5)
    svg.quelle("Quelle: Vorberichte und Jahresabschlüsse,",
               "2025: HH2027_T1 S. 20. Quote = Ist ÷ verfügbar [R].")
    speichere("V-03", {"investitionen_mio": reihe, "quote_mittel_2019_2024_pct": round(mittel),
                       "verfuegbar_2026_mio": {"satzung": 79.5, "nach_1_nachtrag": 73.5,
                                               "beleg": "HH2027_T1 S. 20; HH2026_NT1 S. 52; Vorberichte und Jahresabschlüsse"},
                       "ansatz_2027_mio": 33.4, "beleg_2027": "HH2027_T1 S. 9",
                       "zahlungsmittel_31_12_2025_mio": r1(fmb / 1000), "gebunden_pct": 80,
                       "finanzmittelbestand_mio": {str(j): r1(v / 1000) for j, v in zip(JAHRE_PLAN, fmb_reihe)},
                       "beleg_liquiditaet": f"{HH} S. 35",
                       "sonderruecklage_mio": {"31_12_2025": r1(sr / 1000), "fuer_uebertrag_2025": r1(sr_he / 1000),
                                               "31_12_2026": r1(sr_2026 / 1000), "beleg": f"{HH} S. 92"},
                       "ve_2027_mio": r1(ve / 1000), "ve_hochbau_mio": r1(ve_hoch / 1000), "beleg_ve": f"{HH} S. 34",
                       "foerdergeld_offene_projekte_2024_mio": 51.8,
                       "beleg_foerdergeld": "JA 2024 S. 13 (Sonderposten aus Anzahlungen; neuere Aufteilung erst JA 2025)"},
              svg)


# ------------------------------------------------------------------ V-04 Sondervermögen (früher C-08, ohne Grafik)
def v04():
    z = lies_csv(T10 / "sv_massnahmen.csv", ";")
    sv = sum(float(r["sv_2026_2030"]) for r in z) / 1e6
    n = len({r["massnahme"] for r in z if float(r["sv_2026_2030"]) > 0})
    pruefe("V-04 eingeplant 2026–2030 (T10 V2)", r1(sv), 32.9)
    in_anlage = sum(seite(HH, p).count("234600") for p in range(106, 113))
    pruefe("V-04 Maßnahmen CSV gegen Anlage 3", n, in_anlage, 0)
    pruefe("V-04 Maßnahmen Anlage 3", in_anlage, 13, 0)
    speichere("V-04", {
        "zuteilung_mio": 56.7, "eingeplant_2026_2030_mio": r1(sv), "frei_mio": r1(56.752675 - sv), "massnahmen": n,
        "massnahmen_beleg": "Konto 234600 in HH2027_T1 S. 106–112 13-mal; 12 davon in früheren Plänen",
        "beleg": "HH2027_T1 S. 94, Anlage 3 S. 106–112; frühere Investitionsprogramme [R]",
        "kreditaufnahme_2026_gesenkt_mio": 9.6, "beleg_kredit": "HH2027_T1 S. 22",
    })


# ------------------------------------------------------------------ V-05 Förderquote und Pflichtangaben
def v05(ausz):
    bedarf = textbeleg(HH, 35, r"Finanzie- ?rungsbedarf im Investitionshaushalt in Höhe von ([\d.,]+) TEUR")
    sr = textbeleg(HH, 35, r"Entnahme Sonderrücklage ([\d.,]+) TEUR")
    ip = textbeleg(HH, 35, r"Investitionspauschale ([\d.,]+) TEUR")
    sb = textbeleg(HH, 35, r"Mittel für kommunalen Straßenbau ([\d.,]+) TEUR")
    kr = textbeleg(HH, 35, r"Aufnahme Kommunalkredit ([\d.,]+) TEUR")
    inv = ausz[2027][0]
    pruefe("V-05 Summe Finanzierung = Bedarf", r1((sr + ip + sb + kr) / 1000), r1(bedarf / 1000))
    projekt = inv - bedarf / 1000
    teile = [("Projektförderung", projekt), ("Pauschalen Land", (ip + sb) / 1000), ("Sonderrücklage", sr / 1000),
             ("Kredit", kr / 1000)]
    pruefe("V-05 Projektförderung 2027", r1(projekt), 12.9)
    quote = round(projekt / inv * 100)
    quote_mit = round((projekt + (ip + sb) / 1000) / inv * 100)
    pruefe("V-05 Förderquote 2027", quote, 39, 0.5)

    svg = g.Svg("2027 ist nur gut ein Drittel der Investitionen projektbezogen gefördert, ein Drittel kommt aus Kredit",
                f"Finanzierung der Investitionen 2027 ({g.de(inv)} Mio. EUR) nach Quelle in Mio. EUR.", 760, 130)
    x, sc = 20, 720 / inv
    farben = [g.GUT, g.GUT_HELL, g.IST_HELL, g.SCHLECHT]
    for (n, v), f in zip(teile, farben):
        wd = v * sc
        svg.rect(x, 15, wd, 46, f, None if f in (g.GUT, g.SCHLECHT) else g.IST)
        svg.text(x + wd / 2, 43, g.de(v), 13, g.WEISS if f in (g.GUT, g.SCHLECHT) else g.TEXT, "middle", 600)
        svg.text(x + wd / 2, 85, n, 11.5, g.TEXT, "middle")
        svg.text(x + wd / 2, 102, f"{round(v / inv * 100)} %", 11.5, g.GEDAEMPFT, "middle")
        x += wd
    speichere("V-05", {
        "investitionen_2027_mio": r2(inv), "finanzierungsbedarf_nach_foerderung_mio": r2(bedarf / 1000),
        "finanzierung_mio": {n: r2(v) for n, v in teile},
        "foerderquote_projektbezogen_2027_pct": quote, "foerderquote_mit_pauschalen_2027_pct": quote_mit,
        "beleg": f"{HH} S. 35 (Finanzierung der Investitionen), S. 121 Z. 22",
        "norm": "§ 11 Abs. 2 und 3 KomHVO LSA (Wirtschaftlichkeitsvergleich mit Folgekosten oberhalb der Wertgrenze)",
        "wertgrenze_hh2027": "nicht gefunden; einzige Wertgrenze S. 13 (250.000 EUR) betrifft außerplanmäßige Maßnahmen",
    }, svg)
    # Seit der Verdichtung 01.01.2027 steht die Förderquote im Anhang: gleiche Grafik unter dem Anhangnamen
    svg.schreibe(ZIEL / "grafiken" / "AH-V_1.svg")


# ------------------------------------------------------------------ Geförderte Projekte Soziales, Jugend, Gesundheit (Nachhaltigkeit)
FOERDER_CSV = ZIEL / "eingabe" / "foerderprojekte_2027.csv"


def foerderprojekte():
    """Liste der geförderten Projekte (Anlage 1 und Vorbericht HH 2027) prüfen und zusammenfassen.

    Jede Zeile trägt einen wörtlichen Beleg; er muss auf einer der genannten Seiten stehen (ohne Leerraum verglichen).
    Förderanteil = Projektkosten − Eigenanteil = Betrag, der bei Fortführung ohne Förderung zusätzlich anfiele.
    Kategorie A = befristete Förderung, Ende bis 2028 oder offen; B = dauerhafte Zuweisung (Gesetz, Stiftung, Programm).
    """
    norm = lambda s: re.sub(r"\s+", "", s).replace('"', "").replace("„", "").replace("“", "")
    zeilen = list(csv.DictReader(open(FOERDER_CSV, encoding="utf-8"), delimiter=";"))
    for z in zeilen:
        seiten = [int(s) for s in z["seiten"].split(",")]
        if not any(norm(z["beleg"]) in norm(seite(z["dokument_id"], s)) for s in seiten):
            FEHLER.append(f"Förderprojekt {z['nr']}: Beleg nicht auf S. {z['seiten']} gefunden")
    def f(x):
        return float(x) if x not in ("", None) else 0.0
    summe = {}
    for kat in ("A", "B"):
        for ber in ("Soziales", "Jugend", "Gesundheit"):
            zz = [z for z in zeilen if z["kategorie"] == kat and z["bereich"] == ber]
            summe[f"{kat}_{ber}"] = {
                "projektkosten": r1(sum(f(z["projektkosten_teur"]) for z in zz)),
                "eigenanteil": r1(sum(f(z["eigenanteil_teur"]) for z in zz)),
                "foerderanteil": r1(sum(f(z["projektkosten_teur"]) - f(z["eigenanteil_teur"])
                                        for z in zz if z["projektkosten_teur"])),
                "lk_personal_vze": r1(sum(f(z["lk_personal_vze"]) for z in zz)),
                "anzahl": len(zz)}
    a_foerder = sum(v["foerderanteil"] for k, v in summe.items() if k.startswith("A_"))
    ssa = sum(f(z["projektkosten_teur"]) - f(z["eigenanteil_teur"]) for z in zeilen if z["nr"] in ("J1", "J2", "J3", "J6"))
    pruefe("Förderanteil Kategorie A (TEUR)", r1(a_foerder), 4055.7, 0.1)
    pruefe("davon Schulsozialarbeit (TEUR)", r1(ssa), 2783.0, 0.1)
    # Gegenprobe: eigenes Projektpersonal (befristete Projektstellen) = Summe Projektstellen 2027 laut S. 40
    projektstellen = sum(f(z["lk_personal_vze"]) for z in zeilen if z["stellen_bis"][:2] == "20")
    soll = zahl(re.search(r"Projektstellen\s+[\d,]+\s+[\d,]+\s+[\d,]+\s+[\d,]+\s+[\d,]+\s+([\d,]+)",
                         seite(HH, 40)).group(1))
    pruefe("Projektstellen 2027 = Liste", r1(projektstellen), r1(soll), 0.01)
    return {"zeilen": zeilen, "summe_teur": summe, "foerderanteil_A_teur": r1(a_foerder),
            "davon_schulsozialarbeit_teur": r1(ssa), "projektstellen_2027": r1(soll),
            "beleg": f"{HH} S. 40, 65–68, 79–86, 95–96, 278–279 (Anlage 1, Vorbericht, Stellenplan Informationsteil); "
                     "Schulsozialarbeit II Projektkosten = Eigenanteil 263,0 TEUR / 10 % [R], "
                     "Schulsozialarbeit I = 130,0 TEUR / 40 % [R]"}


# ------------------------------------------------------------------ AH-V Anhang: Zeitreihen
def anhang(abschr, netto, einz, ausz, zins):
    jahre = list(range(2019, 2031))
    speichere("AH-V", {
        "foerderprojekte": foerderprojekte(),
        "zeitreihe_mio": {str(j): {"investitionen": r1(ausz[j][0]), "einzahlungen_foerderung_pauschalen": r1(einz[j][0]),
                                   "abschreibungen": r1(abschr[j]), "netto_belastung": r1(netto[j][0]),
                                   "zinssaldo": r1(zins[j]) if j in zins else None} for j in jahre},
        "beleg": "Jahresabschlüsse 2019–2024 (Finanzrechnung, Querbudget 99-2), Pläne HH 2021–2027 (Ist Abschreibungen), "
                 f"{HH} S. 37 und 121",
    })


def main():
    abschr, _, netto, sopo, einz, ausz, zins, zert, zauf = grundreihen()
    v00(abschr, netto, einz, ausz)
    v01(abschr, netto, sopo, zins, zert, zauf)
    v02()
    v03()
    v04()
    v05(ausz)
    anhang(abschr, netto, einz, ausz, zins)
    if FEHLER:
        print("Gegenproben gescheitert:\n- " + "\n- ".join(FEHLER))
        return 1
    print("V-00 bis V-05 und AH-V: Daten und Grafiken geschrieben, alle Gegenproben bestanden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
