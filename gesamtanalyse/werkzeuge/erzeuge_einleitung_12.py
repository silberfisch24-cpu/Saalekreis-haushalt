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


REAL = "B0-real"   # Realszenario nach Methode B0 (Entscheidung 24.12.2026): T19 t19_realszenario_b0.csv


def t19_zeilen():
    """Plan fortgeschrieben (B0) und B1-a aus t19_szenarien.csv, Realszenario B0-real aus t19_realszenario_b0.csv."""
    return list(lies(T19 / "t19_szenarien.csv")) + list(lies(T19 / "t19_realszenario_b0.csv"))


def szenarien():
    out = {}
    for z in t19_zeilen():
        out.setdefault(z["szenario"], {})[int(z["jahr"])] = float(z["ergebnis"])
    return out


BLOECKE = [("personal", "Personal", -1), ("jugend_ohne_personal", "Jugendhilfe (Teilhaushalt 07)", 1),
           ("soziales_ohne_personal", "Soziales (Teilhaushalt 06)", 1), ("uebrige_ohne_personal", "übrige Bereiche", 1),
           ("kreisumlage", "Kreisumlage", 1), ("zins_kassenkredit", "Kassenkreditzins", -1)]


def zerlegung(jahr):
    """Korrigiert (B1-a) minus Plan (B0) je Block, Wirkung auf das Ergebnis (− = schlechter); Quelle T19 t19_szenarien.csv."""
    z = {(r["szenario"], int(r["jahr"])): r for r in t19_zeilen()}
    a, b = z[("B0", jahr)], z[(REAL, jahr)]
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
def zuschuss_szenario(szenario):
    """Zuschussbedarf TH 01–09 einschl. Personal je Jahr aus T19 (Personal − Jugend − Soziales − Übrige, ohne Personal)."""
    out = {}
    for r in t19_zeilen():
        if r["szenario"] == szenario:
            out[int(r["jahr"])] = float(r["personal"]) - float(r["jugend_ohne_personal"]) \
                - float(r["soziales_ohne_personal"]) - float(r["uebrige_ohne_personal"])
    return out


def deckung_szenario(szenario):
    return {int(r["jahr"]): float(r["deckungsmittel_th10"]) for r in t19_zeilen() if r["szenario"] == szenario}


def g1(bedarf, deckung, plan_z, korr_z, korr_d):
    """Schere: Bedarf Ist 2020–2025, Plan bis 2032 (ab 2031 fortgeschrieben), korrigierte Planung; Deckungsmittel Ist + korrigiert."""
    jahre = list(range(2020, 2033))
    ist_z = {j: bedarf[j] for j in range(2020, 2026)}
    ist_d = {j: deckung.get(j) for j in range(2020, 2026)}
    svg = g.Svg("Die Kosten laufen den Deckungsmitteln davon, der Plan schreibt zu flach fort",
                "Linien 2020–2032: Zuschussbedarf der Teilhaushalte 01–09 (Ist, Plan HH 2027, Realszenario) und "
                "Deckungsmittel Teilhaushalt 10; Deckungsmittel 2022 nicht erfasst.", h=440)
    reihen = [
        dict(name="Realszenario", werte={2025: bedarf[2025], 2026: plan_z[2026], **{j: korr_z[j] for j in range(2027, 2033)}},
             farbe=g.SCHLECHT, strich=g.STRICH_PLAN, hohl=True, beschriftung="letzter"),
        dict(name="Bedarf laut Plan", werte={2025: bedarf[2025], **{j: plan_z[j] for j in range(2026, 2033)}},
             farbe=g.IST, strich=g.STRICH_PLAN, hohl=True, beschriftung="letzter"),
        dict(name="Bedarf Ist", werte=ist_z, farbe=g.TEXT),
        dict(name="Deckungsmittel", werte={**ist_d, **{j: korr_d[j] for j in range(2026, 2033)}}, farbe=g.GUT, beschriftung="letzter"),
    ]
    x, y = g.linien(svg, reihen, jahre, vmin=100, vmax=350, schritt=50, rechts=610, nk=0)
    w_ist = (bedarf[2025] / bedarf[2020]) ** 0.2 - 1
    w_plan = (plan_z[2030] / plan_z[2027]) ** (1 / 3) - 1
    svg.text(x(2022.5), y(bedarf[2023]) - 26, f"+{g.de(w_ist * 100)} % je Jahr", 12, g.TEXT, "middle", 600)
    svg.text(x(2029), y(plan_z[2029]) + 22, f"Plan: +{g.de(w_plan * 100)} % je Jahr", 12, g.IST, "middle", 600)
    svg.linie(x(2032) + 4, y(korr_z[2032]), x(2032) + 4, y(korr_d[2032]), g.SCHLECHT, 1.5)
    luecke = korr_z[2032] - korr_d[2032]  # Bedarf minus Deckungsmittel; Zinsen Kassenkredit kommen im Fehlbetrag hinzu
    svg.text(x(2032) + 10, y((korr_z[2032] + plan_z[2032]) / 2) + 4, f"Lücke {luecke:.0f} vor Zinsen", 12, g.SCHLECHT, "start", 600)
    g.legende(svg, 70, 418, [("Ist", g.TEXT, "linie"), ("Plan", g.IST, "linie_plan"),
                             ("Realszenario (ohne Maßnahmen)", g.SCHLECHT, "linie_plan"), ("Deckungsmittel", g.GUT, "linie")])
    svg.quelle("Teilergebnispläne Zeile 18 (in der Summe der Teilhaushalte gleich Zeile 25); Plan HH 2027, ab 2031 fortgeschrieben;",
               "Realszenario, Modellrechnung [M].")
    return svg


# Kosten des Abwartens (Abschnitt 1.2), eine Zählweise (Regel #466, 23.12.2026): Werte aus der Datendatei der Szenarien
# (T19, analysen/szenarien/out/t19_zielpfad.json, Block eine_zaehlweise). Je Beginn: Wachstum des Zuschussbedarfs TH 01–09,
# nötig für den Ausgleich 2032, mit allen Maßnahmen und gestufter Kreisumlage (%), Ergebnis 2032 und Eigenkapital Ende 2032
# bei 3,5 % mit allen Maßnahmen und Kreisumlage (Mio. EUR) [M]. Fehlbeträge bis zum Beginn rechnet dieses Skript aus B1-a nach.
EZ = json.loads((ROOT / "analysen" / "szenarien" / "out" / "t19_zielpfad.json").read_text(encoding="utf-8"))["eine_zaehlweise"]
# Lesefassung ohne interne Vermerke (Regel-/PR-Nummern): Bezugstext der Szenarien bereinigt
BEZUG = re.sub(r"\s*\(Regel #\d+\)", "", EZ["bezug"]).replace("Methode B0: B1-a ohne die belegten Einmaleffekte, mit den Prüfungskorrekturen; Entscheidung 24.12.2026",
                                                           "ohne die belegten Einmaleffekte, mit den Prüfungskorrekturen")
ABWARTEN = {int(j): (round(b["noetig_ausgleich_2032"] * 100, 1), round(b["bei_3_5"]["ergebnis_2032"], 1), round(b["bei_3_5"]["ek_2032"], 1))
            for j, b in sorted(EZ["beginn"].items())}
GEDAEMPFT = 2.0   # gedämpftes Wachstum: höchstens zulässig mit allen Maßnahmen, alle drei Ziele (Entscheidung 30.12.2026)
BEI_20 = {int(j): b["bei_2_0"] for j, b in sorted(EZ["beginn"].items())}


def g_abwarten():   # Säulen: Eigenkapital Ende 2032 beim gedämpften Wachstum, je Beginn der Konsolidierung
    svg = g.Svg("Je später der Kreis beginnt, desto tiefer sinkt das Eigenkapital",
                "Säulen: Eigenkapital Ende 2032 in Mio. EUR, wenn der Zuschussbedarf TH 01–09 ab dem Beginn höchstens "
                f"{g.de(GEDAEMPFT)} % im Jahr wächst, mit allen Maßnahmen und gestufter Kreisumlage", h=355)
    werte = [(f"Beginn {s}", round(b["ek_jahresende"]["2032"], 1), "Ist") for s, b in BEI_20.items()]
    g.saeulen(svg, werte, vmin=-200, vmax=50, schritt=50, einheit="Mio. EUR", rechts=600, nk=0)
    svg.quelle("Modellrechnung: " + BEZUG + " [M].")
    return svg


def prognose_2025():
    """Finanzplanung im HH 2022 (Vorlauf 3) gegen Ist 2025: Aufwendungen und Erträge (T15 L2)."""
    out = {}
    for r in lies(ROOT / "analysen" / "langfristlinien" / "out" / "l2_prognosefehler.csv"):
        if r["ebene"] == "gesamt" and r["zieljahr"] == "2025" and r["vorlauf"] == "3" and r["zeile"] in ("Ordentliche Aufwendungen", "Ordentliche Erträge"):
            out[r["zeile"]] = dict(plan=float(r["planwert"]), ist=float(r["ist"]), dok_plan=r["dok_plan"], seite_plan=r["seite_plan"],
                                   dok_ist=r["dok_ist"], seite_ist=r["seite_ist"])
    return out


def g2(ek_plan, ek_korr, ek_gedaempft):
    jahre = list(range(2025, 2033))
    svg = g.Svg("Ohne Gegensteuern ist das Eigenkapital 2029 oder 2030 aufgezehrt",
                "Linien Eigenkapital Ende 2025–2032: Plan HH 2027 (ab 2031 fortgeschrieben), Realszenario nach Ist-Trend, "
                "gedämpftes Wachstum 2,0 % ab 2028 mit gestufter Kreisumlage; Nulllinie = Überschuldung.", 760, 400)
    x, y = g.linien(svg, [
        dict(name="2,0 %", werte=ek_gedaempft, farbe=g.GUT, strich=g.STRICH_PLAN, beschriftung="letzter"),
        dict(name="Plan", werte=ek_plan, farbe=g.IST, strich=g.STRICH_PLAN, hohl=True, beschriftung="letzter"),
        dict(name="Realszenario", werte=ek_korr, farbe=g.SCHLECHT, strich=g.STRICH_PLAN, beschriftung="letzter"),
    ], jahre, vmin=-360, vmax=200, schritt=80, oben=40, unten=320, links=70, rechts=640, nk=0)
    svg.linie(70, y(0), 640, y(0), g.TEXT, 1.5)
    svg.text(76, y(0) + 15, "Überschuldung unter 0", 11, g.TEXT)
    svg.text(x(2025), y(ek_plan[2025]) - 10, g.de(ek_plan[2025], 0), 11.5, g.TEXT, "middle", 600)
    g.legende(svg, 70, 352, [("gedämpftes Wachstum 2,0 % ab 2028", g.GUT, "linie_plan"),
                             ("Plan HH 2027", g.IST, "linie_plan"), ("Realszenario (ohne Maßnahmen)", g.SCHLECHT, "linie_plan")])
    svg.quelle("Quelle: Eigenkapital Ende 2025 HH2027_T1 S. 22 abzüglich Haushaltsreste S. 92; Ergebnisse Plan S. 120,",
               "ab 2031 und Realszenario Modellrechnung [M].")
    return svg


# ------------------------------------------------------------------ Teil 2
def g4(ziele):
    svg = g.Svg("Ohne Gegensteuern werden Ausgleich und Eigenkapital weit verfehlt",
                "Tafel: je Ziel Prüfgröße, Wert heute, Plan und Realszenario 2032, Zielwert 2032; "
                "vierte Zeile schwächer: Nebenziel Kassenkredite.", 760, 260)
    kopf = ["Ziel", "Ausgangswert", "Plan 2032", "Realszenario 2032", "Ziel 2032"]
    xs = [20, 330, 440, 560, 680]
    for xx, k in zip(xs, kopf):
        svg.text(xx, 24, k, 12, g.GEDAEMPFT, "start" if xx == 20 else "middle", 600)
    svg.text(xs[3], 38, "ohne Maßnahmen, Umlage unverändert", 9.5, g.GEDAEMPFT, "middle")
    for i, z in enumerate(ziele):
        yy = 70 + i * 50
        neben = z.get("neben", False)  # Nebenziel: schwächer gesetzt (kleiner, gedämpft, ohne Fettung)
        svg.linie(20, yy - 26, 740, yy - 26, g.RASTER)
        svg.text(20, yy, z["name"], 11.5 if neben else 12.5, g.GEDAEMPFT if neben else g.TEXT, w=None if neben else 600)
        svg.text(20, yy + 16, z["pruefgroesse"], 10.5 if neben else 11, g.GEDAEMPFT)
        for xx, k in zip(xs[1:], ["heute", "plan_2032", "korr_2032", "ziel"]):
            v = z[k]
            farbe = g.TEXT if k in ("heute", "ziel") else (g.SCHLECHT if z["schlecht"](v) else g.GUT)
            if neben:
                farbe = g.GEDAEMPFT if k in ("heute", "ziel") else farbe
            t = z["ziel_text"] if (k == "ziel" and "ziel_text" in z) else z["fmt"](v)
            svg.text(xx, yy + 6, t, 12 if neben else 13, farbe, "middle", None if neben else 600)
    svg.quelle("Ausgangswert: Ergebnis Plan 2027, Eigenkapital Ende 2025 nach Haushaltsresten, Hebesätze 2027, Kassenkredit Ende 2027.",
               "Quelle: HH2027_T1 S. 22, 92, 120; HH2027_VORLAGE S. 2; 2032 Fortschreibung und Realszenario, Modellrechnung [M].")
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
    ek_plan, ek_korr = ek_pfad(sz["B0"]), ek_pfad(sz[REAL])
    pfad = {j: sz["B0"][2027] * max(0, 2032 - j) / 5 for j in range(2028, 2033)}
    ek_ziel = ek_pfad({**sz["B0"], **pfad})
    # Eigenkapital beim gedämpften Wachstum 2,0 % ab 2028 (Modelldaten, Block bei_2_0); bis 2027 wie Plan
    ek_daempf = {j: v for j, v in ek_plan.items() if j <= 2027}
    ek_daempf.update({int(j): v for j, v in EZ["beginn"]["2028"]["bei_2_0"]["ek_jahresende"].items()})
    pruefe("EK Plan 2029", nah(ek_plan[2029], 4.5), ek_plan[2029])
    pruefe("EK Plan 2030", nah(ek_plan[2030], -43.5), ek_plan[2030])
    pruefe("EK korr 2029", nah(ek_korr[2029], -29.2), ek_korr[2029])
    pruefe("EK korr 2032", nah(ek_korr[2032], -250.3), ek_korr[2032])
    pruefe("EK Pfad 2031", nah(ek_ziel[2031], 19.7), ek_ziel[2031])
    pruefe("Hebesätze", hebe == [39, 41, 41, 41, 41, 45], hebe)
    pruefe("Umlagegrundlagen 2027", nah(grundl, 287.3), grundl)
    pruefe("GewSt 2025/2026", nah(gewst[0], 270.3) and nah(gewst[1], 146.4), gewst)
    pruefe("JA 2020–2024 positiv außer 2023", all((ja[j][0] < 0) == (j == 2023) for j in range(2020, 2025)), ja)

    wachstum = (bedarf[2025] / bedarf[2020]) ** (1 / 5) - 1
    wachstum_d = (deckung[2025] / deckung[2020]) ** (1 / 5) - 1
    punkt_2032 = 3.26  # T19 / AH-03: 1 Hebesatzpunkt 2032 = 3,26 Mio. EUR
    luecke_2030 = -sz[REAL][2030]
    k = json.loads((T12 / "konnexitaet.json").read_text(encoding="utf-8"))["summen"]
    konnex_2030 = k["ü"]["2030"]["luecke_nach_akp"] / 1e6
    pruefe("T12 Lücke 2030", nah(konnex_2030, 7.8), konnex_2030)
    pruefe("T12 Kreis trägt 2027", nah(k["alle"]["2027"]["luecke_nach_akp"] / 1e6, 168.1), "")
    einwaende = [
        dict(label="Konnexität übertragene Aufgaben (max.)", wert=round(konnex_2030, 1), beleg="T12: Lücke übertragene Aufgaben 2030 nach Auftragskostenpauschale, Obergrenze [M]"),
        dict(label="Ist besser als Plan (Mittel)", wert=11.7, beleg="T15 L1 [R]"),
        dict(label="10 Hebesatzpunkte Kreisumlage", wert=30.2, beleg="Modellrechnung: 5 Punkte 2030 = 15,1, verdoppelt [M]"),
    ]

    d1 = dict(bedarf_th01_09={str(j): round(v, 3) for j, v in sorted(bedarf.items())},
              deckungsmittel_th10={str(j): round(v, 3) for j, v in sorted(deckung.items())},
              ist_bis=2025, belege={str(j): b for j, b in sorted(belege.items())},
              wachstum_bedarf_2020_2025=round(wachstum, 4), wachstum_deckung_2020_2025=round(wachstum_d, 4),
              umlagegrundlage_gewerbesteuer={"2025": round(gewst[0], 1), "2026": round(gewst[1], 1), "2027": round(gewst[2], 1),
                                             "beleg": "HH2027_ANL3 S. 3"})
    plan_z, korr_z, korr_d = zuschuss_szenario("B0"), zuschuss_szenario(REAL), deckung_szenario(REAL)
    pruefe("Plan 2032 Bedarf", nah(plan_z[2032], 268.4), plan_z[2032])
    pruefe("korrigiert 2032 Bedarf", nah(korr_z[2032], 313.4), korr_z[2032])
    pruefe("Deckung 2032", nah(korr_d[2032], 237.0), korr_d[2032])
    w_plan = (plan_z[2030] / plan_z[2027]) ** (1 / 3) - 1
    pruefe("Plan-Wachstum 2027–2030", nah(w_plan * 100, 1.9), w_plan)
    pers = {s: {int(r["jahr"]): float(r["personal"]) for r in t19_zeilen() if r["szenario"] == s} for s in ("B0", REAL)}
    pruefe("Personal Plan 2032", nah(pers["B0"][2032], 90.7), pers["B0"][2032])
    pruefe("Personal Trend 2032", nah(pers[REAL][2032], 109.1), pers[REAL][2032])
    prog = prognose_2025()
    pa, pe = prog["Ordentliche Aufwendungen"], prog["Ordentliche Erträge"]
    pruefe("Prognose Aufwand 2025", nah(pa["plan"], 390.6) and nah(pa["ist"], 470.8), pa)
    pruefe("Prognose Erträge 2025", nah(pe["ist"] - pe["plan"], 126.6), pe)
    d1.update(zuschuss_plan={str(j): round(v, 2) for j, v in sorted(plan_z.items())},
              zuschuss_korrigiert={str(j): round(v, 2) for j, v in sorted(korr_z.items())},
              deckungsmittel_korrigiert={str(j): round(v, 2) for j, v in sorted(korr_d.items())},
              wachstum_plan_2027_2030=round(w_plan, 4),
              personal_2032={"plan": round(pers["B0"][2032], 1), "trend": round(pers[REAL][2032], 1),
                             "beleg": "Plan HH 2027 ab 2031 fortgeschrieben; Trend 5,9 % je Jahr (Modellrechnung)"},
              finanzplanung_hh2022_fuer_2025=prog,
              zerlegung_korrigiert_minus_plan={"2028": {k: round(v, 1) + 0.0 for k, v in zerlegung(2028).items()},
                                               "2032": {k: round(v, 1) + 0.0 for k, v in zerlegung(2032).items()}},
              hinweis_zeile="Zeile 18; in der Summe der Teilhaushalte 01–09 gleich Zeile 25 (interne Leistungsverrechnung gleicht sich aus)")
    g.speichere(ORD1, "1-01", d1, g1(bedarf, deckung, plan_z, korr_z, korr_d), VON)
    fehl = {s: round(sum(sz[REAL][j] for j in range(2028, s)), 1) for s in ABWARTEN}
    pruefe("Fehlbeträge bis Start 2030", nah(fehl[2030], -118.9), fehl)
    z27 = plan_z[2027]
    daempf = dict(pauschal_10_prozent=round(0.10 * z27, 1), zuwachs_je_jahr_bei_ist=round(z27 * wachstum, 1),
                  differenz_2032_gedaempft=round(korr_z[2032] - z27 * (1 + GEDAEMPFT / 100) ** 5, 1))
    pruefe("10 % pauschal", nah(daempf["pauschal_10_prozent"], 23.6), daempf)
    pruefe("Dämpfung 2,0 %", nah(daempf["differenz_2032_gedaempft"], 52.5, 0.1), daempf)
    g.speichere(ORD1, "1-02", dict(
        kosten_des_abwartens={str(s): dict(
            noetig_fuer_ausgleich_2032_prozent=v[0],
            noetig_ek_nie_negativ_prozent=None if EZ["beginn"][str(s)]["noetig_ek_nie_negativ"] is None
            else round(EZ["beginn"][str(s)]["noetig_ek_nie_negativ"] * 100, 1),
            fehlbetraege_bis_start=fehl[s],
            ergebnis_2032_gedaempft=round(BEI_20[s]["ergebnis_2032"], 1),
            eigenkapital_2032_gedaempft=round(BEI_20[s]["ek_jahresende"]["2032"], 1),
            eigenkapital_erstmals_negativ_gedaempft=BEI_20[s]["ek_erstmals_negativ"],
            kassenkredit_2032_gedaempft=round(BEI_20[s]["kassenkredit_2032"], 1)) for s, v in ABWARTEN.items()},
        gedaempftes_wachstum_prozent=GEDAEMPFT, ist_steigerung_prozent=round(wachstum * 100, 1),
        realszenario_wachstum_prozent=round(EZ["realszenario_ohne_massnahmen"]["wachstum"] * 100, 1),
        bezug=BEZUG,
        kassenkredit_gedaempft={str(j): {k: round(v, 1) for k, v in b["kassenkredit_jahresende"].items()} for j, b in BEI_20.items()},
        herkunft="Modellrechnung, gedämpftes Wachstum je Beginnjahr [M]",
        kennzeichnung="[M]"), g_abwarten(), VON)
    d2 = dict(ergebnis_plan={str(j): round(v, 2) for j, v in sz["B0"].items()},
              ergebnis_korrigiert={str(j): round(v, 2) for j, v in sz[REAL].items()},
              eigenkapital_plan={str(j): round(v, 1) for j, v in ek_plan.items()},
              eigenkapital_korrigiert={str(j): round(v, 1) for j, v in ek_korr.items()},
              eigenkapital_gedaempft_2028={str(j): round(v, 1) for j, v in ek_daempf.items()},
              jahresabschluss_ergebnis={str(j): [round(v, 1), d, s] for j, (v, d, s) in sorted(ja.items())},
              summe_fehlbetraege_2027_2030=round(-sum(erg27[j] for j in range(2027, 2031)), 1),
              kennzeichnung="Plan bis 2030 Fakt (HH2027_T1 S. 120), 2031/2032 und korrigiert Modellrechnung [M]")
    g.speichere(ORD1, "1-00", d2, None, VON)
    # Grafik gehört zur Seite „Problem“ (id 1-00b); Daten bleiben in daten/1-00.json
    g2(ek_plan, ek_korr, ek_daempf).schreibe(ORD1 / "grafiken" / "1-00b_1.svg")
    rr = json.loads((GA / "0_einleitung" / "6_grundannahmen" / "daten" / "6-01.json").read_text(encoding="utf-8"))[
        "rueckrechnung_trend_2020_2023_auf_2025"]
    pruefe("Rückrechnung 15,6", nah(-rr["summe_fehler_mio"], 15.6), rr["summe_fehler_mio"])
    pruefe("Differenz 2032", nah(sz[REAL][2032] - sz["B0"][2032], -29.1), "")
    g.speichere(ORD1, "1-03", dict(luecke_2030_korrigiert=round(luecke_2030, 1), einwaende=einwaende,
                                   punkt_mio_2032=punkt_2032, punkte_fuer_luecke_2032=round(-sz[REAL][2032] / punkt_2032, 0),
                                   daempfung=daempf), None, VON)

    mio = lambda v: g.de(v, 0) + " Mio."
    # Nebenziel Kassenkredite (Christian 23.12.2026): Kassenkredit Ende 2032 aus der Vorabrechnung T19 (erzeuge_t19_kassenkredit.py) [M]
    kk = json.loads((ROOT / "analysen" / "szenarien" / "out" / "t19_kassenkredit.json").read_text(encoding="utf-8"))["faelle"]
    # Realszenario nach B0: Jahreswerte aus der Abschlussrechnung T19 (t19_abschluss_d.json, realszenario_b0_jahre)
    b0j = json.loads((ROOT / "analysen" / "szenarien" / "out" / "t19_abschluss_d.json").read_text(encoding="utf-8"))[
        "realszenario_b0_jahre"]["jahre"]
    if abs(b0j["2032"]["ergebnis"] - sz[REAL][2032]) > 0.05:
        FEHLER.append("Jahreswerte B0 und t19_realszenario_b0.csv nicht auf demselben Stand (Ergebnis 2032)")
    ziele = [
        dict(name="1 Haushalt 2032 ausgeglichen", pruefgroesse="ordentliches Ergebnis im Jahr 2032",
             heute=erg27[2027], plan_2032=sz["B0"][2032], korr_2032=sz[REAL][2032], ziel=0.0, fmt=mio, schlecht=lambda v: v < 0),
        dict(name="2 Eigenkapital in keinem Jahr negativ", pruefgroesse="Eigenkapital zum 31.12., in keinem Jahr negativ",
             heute=ek_plan[2025], plan_2032=ek_plan[2032], korr_2032=ek_korr[2032], ziel=0.0, fmt=mio, schlecht=lambda v: v < 0),
        dict(name="3 Kreisumlage höchstens +10 Punkte", pruefgroesse="Hebesatzpunkte über 2027 (39/41/45 %)",
             heute=0.0, plan_2032=0.0, korr_2032=0.0, ziel=10.0,
             fmt=lambda v: g.de(v, 0) + " Punkte", schlecht=lambda v: v > 10),
        dict(name="Nebenziel: Kassenkredite vermeiden", pruefgroesse="Kassenkredit zum 31.12., Höchststand und Ende 2032",
             heute=0.0, plan_2032=kk["Plan HH 2027"]["kassenkredit"]["2032"],
             korr_2032=b0j["2032"]["kk_jahresende"], ziel=0.0, ziel_text="möglichst 0",
             fmt=mio, schlecht=lambda v: v > 0, neben=True),
    ]
    g.speichere(ORD2, "2-00", dict(ziele=[{k: v for k, v in z.items() if k not in ("fmt", "schlecht")} for z in ziele],
                                   hebesaetze_2027={"schluesselzuweisungen": hebe[0], "grundsteuern_steueranteile": hebe[1],
                                                    "gewerbesteuer": hebe[-1], "beleg": "HH2027_VORLAGE S. 2"},
                                   umlagegrundlagen_2027=round(grundl, 1),
                                   hinweis_ziel3="Plan 2032 = 0 Punkte: die Finanzplanung unterstellt gleichbleibende Hebesätze; "
                                                 "Realszenario ebenfalls ohne Erhöhung; allein über die Kreisumlage verlangte der Ausgleich 2032 "
                                                 f"rund {round(-sz[REAL][2032] / punkt_2032):.0f} Punkte [M]"),
                g4(ziele), VON)

    if FEHLER:
        print("Gegenproben gescheitert:\n  " + "\n  ".join(FEHLER))
        sys.exit(1)
    print(f"Einleitung 1/2: Daten und Grafiken 1-00, 1-01, 1-02, 1-03, 2-00 erzeugt; Bedarf +{wachstum:.1%}/J, "
          f"Deckung +{wachstum_d:.1%}/J, Lücke 2030 korrigiert {luecke_2030:.1f}; alle Gegenproben bestanden.")


if __name__ == "__main__":
    main()
