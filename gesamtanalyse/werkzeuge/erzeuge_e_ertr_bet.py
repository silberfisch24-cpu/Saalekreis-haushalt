#!/usr/bin/env python3
"""Daten und Grafiken für die Querschnittskapitel E-ERTR „Eigene Gebühren“ und E-BET „Übrige Beteiligungen“ (T50).

E-ERTR: Kosten, Gebühren und Kostendeckung der Aufgaben, deren Gebühren der Kreis selbst regelt, dazu eine Spanne
2032 als Befund (kein Ziel, nicht im Modell). E-BET: Produkt 57311, Gewinnanteile und Wirtschaftspläne der
Gesellschaften ohne Klinikum und Nahverkehrsgesellschaft. Quelle: Datenbanken der Haushalte 2020–2027.
Gegenproben: Exit 1 bei Abweichung.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_e_ertr_bet.py
Schreibt: gesamtanalyse/E_querschnitt/{daten,grafiken}/
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402  gemeinsame SVG-Bausteine

ROOT = Path(__file__).resolve().parents[2]
ZIEL = ROOT / "gesamtanalyse" / "E_querschnitt"
SKRIPT = "gesamtanalyse/werkzeuge/erzeuge_e_ertr_bet.py"
T19 = ROOT / "analysen" / "szenarien" / "out" / "t19_kassenkredit.json"
PREIS = 1.035                       # Preissteigerung im Jahr, DOKUPRAXIS B5 [A]
PLAN = range(2026, 2031)
FEHLER = []


def pruefe(name, ist, soll, tol=0.5):
    if abs(ist - soll) > tol:
        FEHLER.append(f"{name}: {ist} statt {soll}")


# Ist je Jahr aus dem Plan zwei Jahre später, Ansatz 2026 bis Finanzplanung 2030 aus dem Haushalt 2027.
# 2019 und 2020 sind vorläufig (Entwürfe 2021 und 2022).
DBS = {2018: "haushalt_2020", 2019: "haushalt_2021", 2020: "haushalt_2022", 2021: "haushalt_2023", 2022: "haushalt_2024",
       2023: "haushalt_2025", 2024: "haushalt_2026", 2025: "haushalt"}


def abfrage(db, sql, werte):
    with sqlite3.connect(ROOT / "db" / f"{db}.sqlite") as c:
        return c.execute(sql, werte).fetchall()


def zeilen(produkt):
    """{jahr: {zeile_nr: EUR}} und {jahr: Fundstelle} für ein Produkt."""
    sql = ("select jahr, zeile_nr, betrag_eur, dokument_id, seite from wert where ebene='produkt' and plan='Ergebnisplan' "
           "and produkt_nr=? and jahr between ? and ? and art {}")
    treffer = []
    for jahr, db in DBS.items():
        treffer += abfrage(db, sql.format("='Ergebnis'"), (produkt, jahr, jahr))
    treffer += abfrage("haushalt", sql.format("!='Ergebnis'"), (produkt, PLAN[0], PLAN[-1]))
    werte, beleg = {}, {}
    for jahr, nr, eur, dok, s in treffer:
        werte.setdefault(jahr, {})[nr] = eur
        if nr in (4, 5, 17, 24, 25):
            beleg.setdefault(jahr, set()).add((dok, s))
    for jahr in [*DBS, *PLAN]:
        z = werte.get(jahr, {})
        if not {4, 17, 24, 25} <= z.keys():
            FEHLER.append(f"{produkt} {jahr}: Zeilen fehlen")
    return werte, {j: "; ".join(f"{d} S. {s}" for d, s in sorted(b)) for j, b in sorted(beleg.items())}


# ------------------------------------------------------------------ 1 Eigene Gebühren
GEBUEHREN = {   # Produkt: (Name, Zeilen, in denen das Entgelt gebucht ist)
    "12232": ("Schlachttier- und Fleischuntersuchung", (4,)),
    "55411": ("Naturschutz", (4,)),
    "55511": ("Forstaufsicht", (4,)),
    "11122": ("Rechnungsprüfung für Gemeinden und Verbände", (4, 5)),   # Entgelt seit 2021 in Zeile 5
}
reihe = {}
for nr, (name, ertragszeilen) in GEBUEHREN.items():
    w, beleg = zeilen(nr)
    reihe[nr] = dict(name=name, beleg=beleg, jahre={})
    for j in sorted(w):
        kosten = round(w[j][17] + w[j][24], 2)
        entgelt = round(sum(w[j].get(z, 0.0) for z in ertragszeilen), 2)
        reihe[nr]["jahre"][str(j)] = dict(kosten=kosten, entgelt=entgelt, zuschuss=-w[j][25],
                                          deckung_prozent=round(100 * entgelt / kosten, 1))
pruefe("Naturschutz Zuschuss 2025", reihe["55411"]["jahre"]["2025"]["zuschuss"], 717210.64)
pruefe("Fleischuntersuchung Kosten 2025", reihe["12232"]["jahre"]["2025"]["kosten"], 93143.59 + 12646.73)

summe = {j: {k: round(sum(reihe[nr]["jahre"][j][k] for nr in reihe), 2) for k in ("kosten", "entgelt", "zuschuss")}
         for j in reihe["12232"]["jahre"]}

# Spanne 2032 gegen gleichbleibende Gebühren, Preisstand 2032. Befund, kein Ziel.
basis = {nr: reihe[nr]["jahre"]["2025"]["entgelt"] for nr in reihe}
frei = sum(v for nr, v in basis.items() if nr != "12232")    # Fleischuntersuchung: kostendeckend, nicht verdoppelbar
ENTGELT = sum(basis.values())
mit_kosten = {str(j): round(ENTGELT * (PREIS ** (j - 2027) - 1), 2) for j in range(2028, 2033)}
nachgeholt = ENTGELT * (PREIS ** 7 - 1)
verdoppelt = nachgeholt + frei * PREIS ** 7
defizit = -json.loads(T19.read_text(encoding="utf-8"))["faelle"]["Realszenario ohne Maßnahmen"]["ergebnis"]["2032"]
spanne = dict(unveraendert=0.0, ab_2028_mit_den_kosten=mit_kosten, seit_2025_mit_den_kosten_2032=round(nachgeholt, 2),
              rechengrenze_uebrige_verdoppelt_2032=round(verdoppelt, 2),
              anteil_rechengrenze_am_fehlbetrag_2032_prozent=round(verdoppelt / 1e6 / defizit * 100, 2))

IST = range(2018, 2026)
deckung = {nr: {j: reihe[nr]["jahre"][str(j)]["deckung_prozent"] for j in IST} for nr in reihe}
svg = g.Svg("Nur die Fleischuntersuchung deckt ihre Kosten annähernd, die übrigen eigenen Gebühren decken 5 bis 16 %",
            "Linien Kostendeckung in Prozent, Ist 2018–2025", h=230)
g.linien(svg, [
    dict(name="Fleisch", werte=deckung["12232"], farbe=g.GUT, beschriftung="letzter"),
    dict(name="Prüfung", werte=deckung["11122"], farbe=g.IST, beschriftung="letzter"),
    dict(name="Naturschutz", werte=deckung["55411"], farbe=g.SCHLECHT, beschriftung="letzter")],
    list(IST), vmin=0, vmax=120, schritt=20, oben=28, unten=195, rechts=600, einheit="%", nk=0)
svg.quelle("Quelle: Haushalte 2020–2027, Produkte 12232, 11122, 55411")

g.speichere(ZIEL, "E-ERTR", dict(
    einheit="EUR", hinweis="Befund mit Spanne, kein Ziel; im Modell bleiben diese Gebühren konstant. 2019 und 2020 vorläufig.",
    produkte=reihe, summe=summe, spanne_mehrertrag=spanne,
    fehlbetrag_2032_realszenario_mio=defizit), svg, SKRIPT)

# ------------------------------------------------------------------ 2 Übrige Beteiligungen
w, beleg = zeilen("57311")
sql = ("select jahr, sachkonto, betrag_eur from wert where ebene='konto' and plan='Ergebnisplan' and produkt_nr='57311' "
       "and jahr between ? and ? and sachkonto in ('465100','531506') and art {}")
konten = [r for j, db in DBS.items() for r in abfrage(db, sql.format("='Ergebnis'"), (j, j))]
konten += abfrage("haushalt", sql.format("!='Ergebnis'"), (PLAN[0], PLAN[-1]))
gewinn = {str(j): 0.0 for j in [*DBS, *PLAN]}
klinikum = dict(gewinn)
for j, konto, eur in konten:
    (gewinn if konto == "465100" else klinikum)[str(j)] += eur
produkt = {str(j): dict(kosten=w[j][17] + w[j][24], personal=w[j].get(10, 0.0), zuschuss=-w[j][25],
                        gewinnanteile=gewinn[str(j)], zuschuss_klinikum=klinikum[str(j)]) for j in sorted(w)}
pruefe("57311 Zuschuss 2025", produkt["2025"]["zuschuss"], 1924908.48)
pruefe("57311 Gewinnanteile 2025", gewinn["2025"], 126262.5)
pruefe("57311 Zuschuss Klinikum 2025", klinikum["2025"], 2e6)

start = (produkt["2027"]["zuschuss"] - produkt["2027"]["personal"]) / 1e6
pfad = {str(j): round(start * PREIS ** (j - 2027), 6) for j in range(2027, 2033)}

# Ist-Trend ohne Personal (DOKUPRAXIS B0): ohne einmalige Zahlungen bleibt nur der jährlich gleiche Gewinnanteil der
# Entsorgungsgesellschaft; der Pfad folgt dem Plan, der ihn mit 0 ansetzt, und liegt deshalb über dem Trend.
EINMAL = [  # Jahr, EUR (− = Ertrag), Beleg, Text
    (2020, 500000.0, "HH2022_E S. 285", "Zuschuss Klinikum"),
    (2024, 196400.0, "Jahresabschluss 2024 S. 59", "Gutachten zum Klinikum"),
    (2024, -139000.0, "Jahresabschluss 2024 S. 59", "Erlös aus der aufgelösten Arbeitsförderungsgesellschaft"),
    (2025, 2e6, "HH2027_T1 S. 301", "Zuschuss Klinikum (eigenes Kapitel)")]
bereinigt = {j: (produkt[str(j)]["zuschuss"] - produkt[str(j)]["personal"] - sum(e[1] for e in EINMAL if e[0] == j)) / 1e6
             for j in range(2020, 2026)}
pruefe("57311 bereinigter Zuschuss 2020 gleich 2025, TEUR", round(bereinigt[2020] * 1e3), round(bereinigt[2025] * 1e3))
trend_2032 = round(bereinigt[2025], 6)
abstand = round(pfad["2032"] - trend_2032, 6)
abweichung = dict(
    trend_2032=trend_2032,
    trend_rechnung="Ist 2025 ohne Personal und ohne Einmaleffekte; 2020 und 2025 gleich hoch, Wachstum 0 %. − = Überschuss",
    einmaleffekte=[dict(jahr=j, mio=round(b / 1e6, 6), typ="einmalig", beleg=q, text=t) for j, b, q, t in EINMAL],
    posten=[dict(art="fortschreibung", real_mio=abstand, best_mio=abstand, beleg="HH2027_T1 S. 301",
                 text="Plan setzt den Gewinnanteil der Entsorgungsgesellschaft mit 0 an; bis 2025 ging er jedes Jahr ein")])

WP = "HH2027_T2WP"


def seite(s):
    r = abfrage("haushalt", "select text from seite where dokument_id=? and seite=?", (WP, s))
    return re.sub(r"\s+", " ", r[0][0]) if r else ""


def zahlen(s, muster, jahre):
    m = re.search(muster + r"((?: -?[\d.]+(?![\d,])){%d})" % len(jahre), seite(s))
    if not m:
        FEHLER.append(f"{WP} S. {s}: „{muster}“ nicht gefunden")
        return {str(j): float("nan") for j in jahre}
    return {str(j): float(z.replace(".", "")) for j, z in zip(jahre, m.group(1).split())}


J = range(2025, 2032)
keg = {name: zahlen(s, muster, J) for name, s, muster in (
    ("bilanzsumme", 199, "Summe Aktiva"), ("eigenkapital", 199, "A. Eigenkapital"),
    ("sonderposten_foerdermittel", 199, "B. Sonderposten"),
    ("bankkredite", 199, "Verbindlichkeiten gegenüber Kreditinstituten"),
    ("grundstuecke_zum_verkauf", 199, r"\(Chemiepark, Alte Mensa\)"),
    ("zinsen", 200, "17. Zinsen und ähnliche Aufwendungen"), ("ergebnis", 200, "VII. Jahresgewinn/-verlust"),
    ("foerderung_personal_und_sachkosten", 201, r"\(BAFA STARK\)"),
    ("laufendes_geschaeft_saldo", 201, "1.3. Über-/ Unterdeckung laufendes Geschäft"))}
m = re.search(r"von TEUR ([\d.]+) \(Vj: ([\d.]+)\) in Anspruch genommen", seite(190))
if m:
    keg["bankkredite"] = {"2024": float(m.group(2).replace(".", "")), **keg["bankkredite"]}
    pruefe("KEG Bankkredite 2025: Lagebericht = Wirtschaftsplan", float(m.group(1).replace(".", "")), keg["bankkredite"]["2025"])
else:
    FEHLER.append("KEG Bankkredite im Lagebericht nicht gefunden")
unterdeckung = -sum(keg["laufendes_geschaeft_saldo"][str(j)] for j in range(2026, 2032))

egs = zahlen(249, "Jahresüberschuss/-fehlbetrag", J)
for j in J:
    ertrag, aufwand = (zahlen(249, f"{k} insgesamt", J)[str(j)] for k in ("Erlöse", "Aufwendungen"))
    pruefe(f"EGS {j}: Erlöse minus Aufwendungen", ertrag - aufwand, egs[str(j)], 1.5)
flugplatz = zahlen(224, "VI. Jahresüberschuss/-fehlbetrag", J)

svg = g.Svg("Die Bankkredite der Kreisentwicklungsgesellschaft sollen von 13 auf 43 Mio. EUR steigen",
            "Säulen Bankkredite Ende des Jahres, Ist 2024 und 2025, erwartet 2026, Plan 2027–2031", h=205)
hoehe = [(j, v / 1000) for j, v in keg["bankkredite"].items()]
y = g.achse_y(svg, 0, 50, 10, 28, 165, 70, 740)
breite = (740 - 70) / len(hoehe)
for i, (j, v) in enumerate(hoehe):       # Schulden: ungünstig, deshalb orange statt nach Vorzeichen gefärbt
    x, b = 70 + i * breite + breite * 0.18, breite * 0.64
    ist = int(j) <= 2025
    svg.rect(x, y(v), b, y(0) - y(v), g.SCHLECHT if ist else g.SCHLECHT_HELL, None if ist else g.SCHLECHT, None if ist else "4 3")
    svg.text(x + b / 2, y(v) - 5, g.de(v, 1), 11, g.TEXT, "middle")
    svg.text(x + b / 2, 183, j, 11.5, g.TEXT, "middle")
svg.quelle("Quelle: Wirtschaftsplan 2027 S. 190, 199 · gestrichelt: erwartet 2026, Plan ab 2027")

g.speichere(ZIEL, "E-BET", dict(
    einheit="EUR, Wirtschaftspläne der Kreisentwicklungsgesellschaft und des Flugplatzes in TEUR, Pfad in Mio. EUR",
    beleg=dict(produkt_57311=beleg, kreisentwicklung=f"{WP} S. 190, 199–201", entsorgung=f"{WP} S. 249", flugplatz=f"{WP} S. 224"),
    produkt_57311=produkt, kreisentwicklungsgesellschaft=keg, kreisentwicklung_unterdeckung_2026_2031=unterdeckung,
    entsorgungsgesellschaft_ergebnis=egs, flugplatz_ergebnis=flugplatz,
    pfad_zuschussbedarf={"57311": dict(personal_2027=round(produkt["2027"]["personal"] / 1e6, 6), personal_beleg="HH2027_T1 S. 301",
                                       ohne_personal=dict(real=pfad, best=pfad), abweichung_trend=abweichung)}), svg, SKRIPT)

if FEHLER:
    print("FEHLER:\n  " + "\n  ".join(FEHLER))
    sys.exit(1)
print("E-ERTR, E-BET geschrieben, Gegenproben ohne Abweichung")
