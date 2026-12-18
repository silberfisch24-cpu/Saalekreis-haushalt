"""Einleitung Teil 1 (Problemstellung) und Teil 2 (Zielsetzung) der Gesamtanalyse: Daten und Grafiken (T20.AB, 17.12.2026).

Rechnet nichts neu, was es schon gibt: Reihen aus T19 (analysen/szenarien/out), Jahresabschlüsse (data/ja),
Haushalt 2027 (db/haushalt.sqlite) und T12 (analysen/konnexitaet/out). Gegenproben gegen die veröffentlichten Werte;
bei Abweichung Exit 1.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_einleitung_12.py
"""
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GA = ROOT / "gesamtanalyse"
T19 = ROOT / "analysen" / "szenarien" / "out"
T12 = ROOT / "analysen" / "konnexitaet" / "out"
DB = ROOT / "db" / "haushalt.sqlite"
ORD1 = GA / "0_einleitung" / "1_problemstellung"
ORD2 = GA / "0_einleitung" / "2_zielsetzung"
VON = "gesamtanalyse/werkzeuge/erzeuge_einleitung_12.py"

# Eigenkapital Ende 2025 und Haushaltsreste 2025 wie T10 V4 / T19 (HH2027_T1 S. 22 und S. 92)
EK_2025, RESTE_2025 = 168.4965, 5.6574

FEHLER = []


def pruefe(name, ok, detail=""):
    if not ok:
        FEHLER.append(f"{name}: {detail}")


def nah(a, b, tol=0.06):
    return a is not None and abs(a - b) <= tol


def lies(pfad, trenn=";"):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=trenn))


# ------------------------------------------------------------------ Grunddaten
def schere():
    """Zuschussbedarf TH 01–09 und Deckungsmittel TH 10 (Zeile 18 der Teilergebnispläne), Ist 2020–2025, Plan 2026–2030."""
    bedarf, deckung, belege = {}, {}, {}
    for z in lies(T19 / "t19_bloecke.csv"):
        if z["zeile"] != "18":
            continue
        j, v = int(z["jahr"]), float(z["betrag_mio"])
        if z["teilhaushalt"] == "10":
            deckung[j] = v
        else:
            bedarf[j] = bedarf.get(j, 0.0) - v
        belege.setdefault(j, set()).add(z["beleg"].split(" S.")[0])
    return bedarf, deckung, {j: sorted(b) for j, b in belege.items()}


def szenarien():
    out = {}
    for z in lies(T19 / "t19_szenarien.csv"):
        out.setdefault(z["szenario"], {})[int(z["jahr"])] = float(z["ergebnis"])
    return out


BLOECKE = [("personal", "Personal", -1), ("jugend_ohne_personal", "Jugendhilfe (Teilhaushalt 07)", 1),
           ("soziales_ohne_personal", "Soziales (Teilhaushalt 06)", 1), ("uebrige_ohne_personal", "übrige Bereiche", 1),
           ("kreisumlage", "Kreisumlage", 1), ("zins_kassenkredit", "Kassenkreditzins", -1)]


def zerlegung(jahr):
    """Korrigiert (B1-a) minus Plan (B0) je Block, Wirkung auf das Ergebnis (− = schlechter); Quelle T19 t19_szenarien.csv."""
    z = {(r["szenario"], int(r["jahr"])): r for r in lies(T19 / "t19_szenarien.csv")}
    a, b = z[("B0", jahr)], z[("B1-a", jahr)]
    return {name: vz * (float(b[k]) - float(a[k])) for k, name, vz in BLOECKE}


def ek_pfad(erg):
    ek, out = EK_2025 - RESTE_2025, {2025: EK_2025 - RESTE_2025}
    for j in range(2026, 2033):
        ek += erg[j]
        out[j] = ek
    return out


def ja_ergebnisse():
    out = {}
    for z in lies(ROOT / "data" / "ja" / "ja_eckwerte.csv"):
        if (z["rechenwerk"], z["abschnitt"], z["position"]) == ("Ergebnisrechnung", "Ordentliches Ergebnis", "Ergebnis") \
                and z["spalte"].startswith("Ergebnis"):
            out[int(z["ja_jahr"])] = (float(z["betrag_eur"]) / 1e6, z["dokument_id"], z["seite"])
    return out


def db_hh2027():
    con = sqlite3.connect(DB)
    erg = dict(con.execute("select jahr, betrag_eur/1e6 from wert where planjahr=2027 and planstand='Vorlage' "
                           "and ebene='gesamt' and plan='Ergebnisplan' and zeile_nr=18").fetchall())
    vorlage = con.execute("select text from seite where dokument_id='HH2027_VORLAGE' and seite=2").fetchone()[0]
    hebe = [int(x) for x in re.findall(r"(\d+) v\. H\. der", vorlage)]
    anl3 = con.execute("select text from seite where dokument_id='HH2027_ANL3' and seite=3").fetchone()[0]
    gewst = [int(x.replace(".", "")) / 1e6 for x in re.search(r"SKZ Gewerbesteuer ([\d.]+) ([\d.]+) ([\d.]+)", anl3).groups()]
    grundl = int(re.search(r"\n([\d.]+) [\d.]+ ([\d.]+) [\d.]+\nEntwicklung", anl3).group(2).replace(".", "")) / 1e6
    return erg, hebe, gewst, grundl


# ------------------------------------------------------------------ Teil 1
def g1(bedarf, deckung):
    jahre = list(range(2020, 2031))
    ist = lambda d: {j: (d.get(j) if j <= 2025 else None) for j in jahre}
    plan = lambda d: {j: (d.get(j) if j >= 2025 else None) for j in jahre}
    svg = g.Svg("Seit 2026 decken die allgemeinen Mittel den Bedarf der Fachbereiche nicht mehr",
                "Linien 2020–2030: Zuschussbedarf der Teilhaushalte 01–09 und Deckungsmittel Teilhaushalt 10, "
                "Ist bis 2025, Plan ab 2026; 2022 fehlt (nur Kurzfassung).", 760, 400)
    x, y = g.linien(svg, [
        dict(name="Bedarf Fachbereiche", werte=ist(bedarf), farbe=g.SCHLECHT),
        dict(name="", werte=plan(bedarf), farbe=g.SCHLECHT, strich=g.STRICH_PLAN, hohl=True),
        dict(name="Deckungsmittel", werte=ist(deckung), farbe=g.GUT),
        dict(name="", werte=plan(deckung), farbe=g.GUT, strich=g.STRICH_PLAN, hohl=True),
    ], jahre, vmin=100, vmax=260, schritt=40, oben=40, unten=320, links=70, rechts=690)
    for j, d, farbe, dy in [(2025, bedarf, g.SCHLECHT, 18), (2030, bedarf, g.SCHLECHT, -10),
                            (2025, deckung, g.GUT, -10), (2030, deckung, g.GUT, 18), (2020, bedarf, g.SCHLECHT, 18),
                            (2020, deckung, g.GUT, -10)]:
        svg.text(x(j) + (8 if j == 2020 else 0), y(d[j]) + dy, g.de(d[j]), 11.5, farbe, "start" if j == 2020 else "middle", 600)
    svg.linie(x(2025.5), 40, x(2025.5), 320, g.RASTER, 1, "2 3")
    svg.text(x(2025.5) + 4, 52, "Plan", 11, g.GEDAEMPFT)
    svg.text(x(2025.5) - 4, 52, "Ist", 11, g.GEDAEMPFT, "end")
    g.legende(svg, 70, 350, [("Zuschussbedarf Teilhaushalte 01–09", g.SCHLECHT, "linie"),
                             ("Deckungsmittel Teilhaushalt 10", g.GUT, "linie"), ("Plan", g.IST, "linie_plan")])
    svg.quelle("Quelle: Teilergebnispläne Zeile 18, Ist aus dem Plan zwei Jahre später, Plan HH 2027.",
               "Deckungsmittel 2022 nicht erfasst (Plan 2024 nur Kurzfassung ohne Teilhaushalt 10).")
    return svg


def g2(ek_plan, ek_korr, ek_pfad_ziel):
    jahre = list(range(2025, 2033))
    svg = g.Svg("Ohne Gegensteuern ist das Eigenkapital 2029 oder 2030 aufgezehrt",
                "Linien Eigenkapital Ende 2025–2032: Plan HH 2027 (ab 2031 fortgeschrieben), korrigiert nach Ist-Trend, "
                "Orientierungspfad bis 2032; Nulllinie = Überschuldung.", 760, 400)
    x, y = g.linien(svg, [
        dict(name="Orientierungspfad", werte=ek_pfad_ziel, farbe=g.GUT, strich=g.STRICH_PLAN, beschriftung="letzter"),
        dict(name="Plan", werte=ek_plan, farbe=g.IST, strich=g.STRICH_PLAN, hohl=True, beschriftung="letzter"),
        dict(name="korrigiert", werte=ek_korr, farbe=g.SCHLECHT, strich=g.STRICH_PLAN, beschriftung="letzter"),
    ], jahre, vmin=-360, vmax=200, schritt=80, oben=40, unten=320, links=70, rechts=640)
    svg.linie(70, y(0), 640, y(0), g.TEXT, 1.5)
    svg.text(76, y(0) + 15, "Überschuldung unter 0", 11, g.TEXT)
    svg.text(x(2025), y(ek_plan[2025]) - 10, g.de(ek_plan[2025]), 11.5, g.TEXT, "middle", 600)
    g.legende(svg, 70, 352, [("Orientierungspfad (Fehlbetrag bis 2032 auf 0)", g.GUT, "linie_plan"),
                             ("Plan HH 2027", g.IST, "linie_plan"), ("korrigiert (Kosten wie 2020–2025)", g.SCHLECHT, "linie_plan")])
    svg.quelle("Quelle: Eigenkapital Ende 2025 HH2027_T1 S. 22 abzüglich Haushaltsreste S. 92; Ergebnisse Plan S. 120,",
               "ab 2031 und korrigiert Modell T19 [M].")
    return svg


def g_real(plan, korr):
    jahre = list(range(2026, 2033))
    svg = g.Svg("Die realistische Rechnung liegt ab 2028 jedes Jahr deutlich unter dem Plan",
                "Linien Jahresergebnis 2026–2032: Plan HH 2027 (2031/2032 fortgeschrieben) und korrigierte Planung "
                "(Kosten wie 2020–2025, bekannte Leunaer Effekte).", 760, 400)
    x, y = g.linien(svg, [
        dict(name="Plan", werte={j: plan[j] for j in jahre}, farbe=g.IST, strich=g.STRICH_PLAN, hohl=True, beschriftung="letzter"),
        dict(name="korrigiert", werte={j: korr[j] for j in jahre}, farbe=g.SCHLECHT, beschriftung="letzter"),
    ], jahre, vmin=-140, vmax=0, schritt=20, oben=30, unten=320, links=70, rechts=640)
    svg.linie(70, y(0), 640, y(0), g.TEXT, 1.2)
    for j, dx, anker in ((2028, 14, "start"), (2032, -14, "end")):
        svg.linie(x(j) + dx, y(plan[j]), x(j) + dx, y(korr[j]), g.SCHLECHT, 1.2, "2 2")
        svg.text(x(j) + dx + (4 if dx > 0 else -4), (y(plan[j]) + y(korr[j])) / 2 + 4, g.de(korr[j] - plan[j]),
                 11.5, g.SCHLECHT, anker, 600)
    g.legende(svg, 70, 355, [("Plan HH 2027 (ab 2031 fortgeschrieben)", g.IST, "linie_plan"),
                             ("korrigiert (Kosten wie 2020–2025, Leuna)", g.SCHLECHT, "linie")])
    return svg


def g3(luecke_2030, einwaende):
    svg = g.Svg("Keiner der üblichen Einwände schließt mehr als einen kleinen Teil der Lücke",
                "Balken: Lücke 2030 nach korrigierter Planung gegenüber dem Betrag, den jeder Einwand höchstens erklärt.",
                760, 24 + 30 * (len(einwaende) + 1) + 60)
    zeilen = [dict(label="Lücke 2030 (korrigiert)", wert=luecke_2030, farbe=g.SCHLECHT)]
    zeilen += [dict(label=e["label"], wert=e["wert"], farbe=g.IST) for e in einwaende]
    g.balken_h(svg, zeilen, oben=24, links=250, rechts=70, zeile=30, nk=1, schritt=20)
    svg.quelle("Alle Werte für 2030. Lücke: korrigierte Planung [M]; Konnexität: Obergrenze der Lücke bei übertragenen Aufgaben [M];",
               "Ist besser als Plan: Mittel der Jahre 2019–2025 [R]; Kreisumlage: Wirkung von 10 Hebesatzpunkten [M].")
    return svg


# ------------------------------------------------------------------ Teil 2
def g4(ziele):
    svg = g.Svg("Bei allen drei Zielen ist der Abstand heute groß",
                "Tafel: je Ziel Prüfgröße, Wert heute, Plan und korrigiert 2032, Zielwert 2032.", 760, 250)
    kopf = ["Ziel", "Ausgangswert", "Plan 2032", "korrigiert 2032", "Ziel 2032"]
    xs = [20, 330, 440, 560, 680]
    for xx, k in zip(xs, kopf):
        svg.text(xx, 34, k, 12, g.GEDAEMPFT, "start" if xx == 20 else "middle", 600)
    for i, z in enumerate(ziele):
        yy = 70 + i * 50
        svg.linie(20, yy - 26, 740, yy - 26, g.RASTER)
        svg.text(20, yy, z["name"], 12.5, g.TEXT, w=600)
        svg.text(20, yy + 16, z["pruefgroesse"], 11, g.GEDAEMPFT)
        for xx, k in zip(xs[1:], ["heute", "plan_2032", "korr_2032", "ziel"]):
            v = z[k]
            farbe = g.TEXT if k in ("heute", "ziel") else (g.SCHLECHT if z["schlecht"](v) else g.GUT)
            svg.text(xx, yy + 6, z["fmt"](v), 13, farbe, "middle", 600)
    svg.quelle("Ausgangswert: Ergebnis Plan 2027, Eigenkapital Ende 2025 nach Haushaltsresten, Hebesätze 2027.",
               "Quelle: HH2027_T1 S. 22, 92, 120; HH2027_VORLAGE S. 2; 2032 Fortschreibung und Korrektur Modell T19 [M].")
    return svg


def main():
    bedarf, deckung, belege = schere()
    sz = szenarien()
    ja = ja_ergebnisse()
    erg27, hebe, gewst, grundl = db_hh2027()

    # Gegenproben gegen veröffentlichte Werte (T19 S8, B-01, B-03, T10 V4, HH2027_ANL3 S. 3)
    pruefe("Bedarf 2020", nah(bedarf[2020], 137.7), bedarf[2020])
    pruefe("Bedarf 2025", nah(bedarf[2025], 204.7), bedarf[2025])
    pruefe("Bedarf 2027", nah(bedarf[2027], 236.8), bedarf[2027])
    pruefe("Deckung 2025", nah(deckung[2025], 233.4), deckung[2025])
    pruefe("Plan 2027 = DB", nah(sz["B0"][2027], erg27[2027], 0.01), (sz["B0"][2027], erg27[2027]))
    pruefe("Summe 2027–2030", nah(-sum(erg27[j] for j in range(2027, 2031)), 168.2), "")
    ek_plan, ek_korr = ek_pfad(sz["B0"]), ek_pfad(sz["B1-a"])
    pfad = {j: sz["B0"][2027] * max(0, 2032 - j) / 5 for j in range(2028, 2033)}
    ek_ziel = ek_pfad({**sz["B0"], **pfad})
    pruefe("EK Plan 2029", nah(ek_plan[2029], 4.5), ek_plan[2029])
    pruefe("EK Plan 2030", nah(ek_plan[2030], -43.5), ek_plan[2030])
    pruefe("EK korr 2029", nah(ek_korr[2029], -49.8), ek_korr[2029])
    pruefe("EK korr 2032", nah(ek_korr[2032], -353.5), ek_korr[2032])
    pruefe("EK Pfad 2031", nah(ek_ziel[2031], 19.7), ek_ziel[2031])
    pruefe("Hebesätze", hebe == [39, 41, 41, 41, 41, 45], hebe)
    pruefe("Umlagegrundlagen 2027", nah(grundl, 287.3), grundl)
    pruefe("GewSt 2025/2026", nah(gewst[0], 270.3) and nah(gewst[1], 146.4), gewst)
    pruefe("JA 2020–2024 positiv außer 2023", all((ja[j][0] < 0) == (j == 2023) for j in range(2020, 2025)), ja)

    wachstum = (bedarf[2025] / bedarf[2020]) ** (1 / 5) - 1
    wachstum_d = (deckung[2025] / deckung[2020]) ** (1 / 5) - 1
    punkt_2032 = 3.3   # T19 S5: 1 Hebesatzpunkt 2032 = 3,3 Mio. EUR
    luecke_2030 = -sz["B1-a"][2030]
    k = json.loads((T12 / "konnexitaet.json").read_text(encoding="utf-8"))["summen"]
    konnex_2030 = k["ü"]["2030"]["luecke_nach_akp"] / 1e6
    pruefe("T12 Lücke 2030", nah(konnex_2030, 7.8), konnex_2030)
    pruefe("T12 Kreis trägt 2027", nah(k["alle"]["2027"]["luecke_nach_akp"] / 1e6, 168.1), "")
    einwaende = [
        dict(label="Konnexität übertragene Aufgaben (max.)", wert=round(konnex_2030, 1), beleg="T12: Lücke übertragene Aufgaben 2030 nach Auftragskostenpauschale, Obergrenze [M]"),
        dict(label="Ist besser als Plan (Mittel)", wert=11.7, beleg="T15 L1, B-06 [R]"),
        dict(label="10 Hebesatzpunkte Kreisumlage", wert=30.2, beleg="T19 S5 H3: 5 Punkte 2030 = 15,1, verdoppelt [M]"),
    ]

    d1 = dict(bedarf_th01_09={str(j): round(v, 3) for j, v in sorted(bedarf.items())},
              deckungsmittel_th10={str(j): round(v, 3) for j, v in sorted(deckung.items())},
              ist_bis=2025, belege={str(j): b for j, b in sorted(belege.items())},
              wachstum_bedarf_2020_2025=round(wachstum, 4), wachstum_deckung_2020_2025=round(wachstum_d, 4),
              umlagegrundlage_gewerbesteuer={"2025": round(gewst[0], 1), "2026": round(gewst[1], 1), "2027": round(gewst[2], 1),
                                             "beleg": "HH2027_ANL3 S. 3"})
    g.speichere(ORD1, "1-01", d1, g1(bedarf, deckung), VON)
    d2 = dict(ergebnis_plan={str(j): round(v, 2) for j, v in sz["B0"].items()},
              ergebnis_korrigiert={str(j): round(v, 2) for j, v in sz["B1-a"].items()},
              eigenkapital_plan={str(j): round(v, 1) for j, v in ek_plan.items()},
              eigenkapital_korrigiert={str(j): round(v, 1) for j, v in ek_korr.items()},
              eigenkapital_orientierungspfad={str(j): round(v, 1) for j, v in ek_ziel.items()},
              orientierungspfad={str(j): round(v, 1) for j, v in pfad.items()},
              jahresabschluss_ergebnis={str(j): [round(v, 1), d, s] for j, (v, d, s) in sorted(ja.items())},
              summe_fehlbetraege_2027_2030=round(-sum(erg27[j] for j in range(2027, 2031)), 1),
              kennzeichnung="Plan bis 2030 Fakt (HH2027_T1 S. 120), 2031/2032 und korrigiert Modell T19 [M]")
    g.speichere(ORD1, "1-00", d2, g2(ek_plan, ek_korr, ek_ziel), VON)
    z28, z32 = zerlegung(2028), zerlegung(2032)
    rr = json.loads((GA / "0_einleitung" / "6_grundannahmen" / "daten" / "6-01.json").read_text(encoding="utf-8"))[
        "rueckrechnung_trend_2020_2023_auf_2025"]
    pruefe("Rückrechnung 15,6", nah(-rr["summe_fehler_mio"], 15.6), rr["summe_fehler_mio"])
    pruefe("Zerlegung 2028", nah(sum(z28.values()), sz["B1-a"][2028] - sz["B0"][2028], 0.01), sum(z28.values()))
    pruefe("Zerlegung 2032", nah(sum(z32.values()), sz["B1-a"][2032] - sz["B0"][2032], 0.01), sum(z32.values()))
    pruefe("Differenz 2028", nah(sz["B1-a"][2028] - sz["B0"][2028], -21.9), "")
    pruefe("Differenz 2032", nah(sz["B1-a"][2032] - sz["B0"][2032], -63.5), "")
    g.speichere(ORD1, "1-02", dict(
        ergebnis_plan={str(j): round(sz["B0"][j], 2) for j in range(2026, 2033)},
        ergebnis_korrigiert={str(j): round(sz["B1-a"][j], 2) for j in range(2026, 2033)},
        zerlegung_korrigiert_minus_plan={"2028": {k: round(v, 1) + 0.0 for k, v in z28.items()},
                                         "2032": {k: round(v, 1) + 0.0 for k, v in z32.items()}},
        rueckrechnung_trend_2020_2023_auf_2025={**{k: round(-v["fehler_mio"], 1) for k, v in rr.items() if isinstance(v, dict)},
                                                 "summe": round(-rr["summe_fehler_mio"], 1), "beleg": "Teil 6, 6-01"},
        kennzeichnung="Plan bis 2030 Fakt (HH2027_T1 S. 120), 2031/2032 fortgeschrieben [M]; korrigiert Modell [M], Annahmen Teil 6"),
        g_real(sz["B0"], sz["B1-a"]), VON)
    g.speichere(ORD1, "1-04", dict(luecke_2030_korrigiert=round(luecke_2030, 1), einwaende=einwaende,
                                   punkt_mio_2032=punkt_2032, punkte_fuer_luecke_2032=round(-sz["B1-a"][2032] / punkt_2032, 0)),
                g3(luecke_2030, einwaende), VON)

    mio = lambda v: g.de(v) + " Mio."
    ziele = [
        dict(name="1 Haushalt 2032 ausgeglichen", pruefgroesse="ordentliches Ergebnis im Jahr 2032",
             heute=erg27[2027], plan_2032=sz["B0"][2032], korr_2032=sz["B1-a"][2032], ziel=0.0, fmt=mio, schlecht=lambda v: v < 0),
        dict(name="2 Eigenkapital 2032 nicht negativ", pruefgroesse="Eigenkapital zum 31.12., in keinem Jahr negativ",
             heute=ek_plan[2025], plan_2032=ek_plan[2032], korr_2032=ek_korr[2032], ziel=0.0, fmt=mio, schlecht=lambda v: v < 0),
        dict(name="3 Kreisumlage höchstens +10 Punkte", pruefgroesse="Hebesatzpunkte über 2027 (39/41/45 %)",
             heute=0.0, plan_2032=0.0, korr_2032=round(-sz["B1-a"][2032] / punkt_2032), ziel=10.0,
             fmt=lambda v: g.de(v, 0) + " Punkte", schlecht=lambda v: v > 10),
    ]
    g.speichere(ORD2, "2-00", dict(ziele=[{k: v for k, v in z.items() if k not in ("fmt", "schlecht")} for z in ziele],
                                   hebesaetze_2027={"schluesselzuweisungen": hebe[0], "grundsteuern_steueranteile": hebe[1],
                                                    "gewerbesteuer": hebe[-1], "beleg": "HH2027_VORLAGE S. 2"},
                                   umlagegrundlagen_2027=round(grundl, 1),
                                   hinweis_ziel3="Plan 2032 = 0 Punkte: die Finanzplanung unterstellt gleichbleibende Hebesätze; "
                                                 "korrigiert = Punkte, die die Lücke 2032 allein über die Kreisumlage schließen würden [R]"),
                g4(ziele), VON)

    if FEHLER:
        print("Gegenproben gescheitert:\n  " + "\n  ".join(FEHLER))
        sys.exit(1)
    print(f"Einleitung 1/2: Daten und Grafiken 1-00, 1-01, 1-02, 1-04, 2-00 erzeugt; Bedarf +{wachstum:.1%}/J, "
          f"Deckung +{wachstum_d:.1%}/J, Lücke 2030 korrigiert {luecke_2030:.1f}; alle Gegenproben bestanden.")


if __name__ == "__main__":
    main()
