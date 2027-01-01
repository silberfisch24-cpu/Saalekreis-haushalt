#!/usr/bin/env python3
"""Daten und Grafiken für den Abschnitt K „Klinikum“ der Gesamtanalyse (T49).

Liest die Seitentexte der Wirtschaftspläne (HH2027_T2WP, HH2026_T2WP) und des Haushaltsplans 2027 aus den
Datenbanken, dazu den Kassenkreditpfad des Kreises (T19). Rechnet, was der Kreis zusätzlich tragen würde, wenn er
Darlehen, Fehlbeträge oder Investitionen des Klinikums übernimmt. Alle Beträge sind Zusatz zum Haushalt und nicht
Teil des Realszenarios; Darlehensausfall und Verlustausgleich werden nicht addiert.
Gegenproben: Exit 1 bei Abweichung.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_k.py
Schreibt: gesamtanalyse/K_klinikum/{daten,grafiken}/
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402  gemeinsame SVG-Bausteine

ROOT = Path(__file__).resolve().parents[2]
ZIEL = ROOT / "gesamtanalyse" / "K_klinikum"
SKRIPT = "gesamtanalyse/werkzeuge/erzeuge_k.py"
T19 = ROOT / "analysen" / "szenarien" / "out" / "t19_kassenkredit.json"
JAHRE = list(range(2028, 2033))
ZINS = 0.03          # Kassenkreditzins wie Teil C und Szenarienmodell [A]
FEHLER = []


def pruefe(name, ist, soll, tol=0.0006):
    if ist is None or abs(ist - soll) > tol:
        FEHLER.append(f"{name}: {ist} statt {soll}")


def seite(dok, s, db="haushalt.sqlite"):
    with sqlite3.connect(ROOT / "db" / db) as c:
        r = c.execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()
    return re.sub(r"\s+", " ", r[0]) if r else ""


def zahlen(dok, s, muster, n, db="haushalt.sqlite"):
    """Die n Zahlen, die auf das Muster folgen (deutsche Schreibweise)."""
    m = re.search(muster + r"((?: -?[\d.]+(?:,\d+)?){%d})" % n, seite(dok, s, db))
    if not m:
        FEHLER.append(f"{dok} S. {s}: „{muster}“ nicht gefunden")
        return [float("nan")] * n
    return [float(z.replace(".", "").replace(",", ".")) for z in m.group(1).split()]


def mio(liste):
    return [round(v / 1e6, 6) for v in liste]


# ------------------------------------------------------------------ 1 Klinikum laut Wirtschaftsplan 2027
SPALTEN = ["2031", "2030", "2029", "2028", "2027", "2026", "Plan 2026", "2025", "2024", "2023"]
WP = "HH2027_T2WP"
ertrag = dict(zip(SPALTEN, mio(zahlen(WP, 83, "Summe der Erträge", 10))))
aufwand = dict(zip(SPALTEN, mio(zahlen(WP, 83, "Summe der Aufwendungen", 10))))
ergebnis = dict(zip(SPALTEN, mio(zahlen(WP, 83, "Jahresüberschuss/Fehlbetrag", 10))))
for s in SPALTEN:
    pruefe(f"Erfolgsplan {s}: Erträge minus Aufwendungen", ertrag[s] - aufwand[s], ergebnis[s])

VORPLAN = ["2030", "2029", "2028", "2027", "2026", "2025 voraussichtlich", "Plan 2025", "2024", "2023", "2022"]
vorplan = dict(zip(VORPLAN, mio(zahlen("HH2026_T2WP", 66, "Jahresüberschuss/Fehlbetrag", 10, "haushalt_2026.sqlite"))))
pruefe("Plan 2026 in beiden Wirtschaftsplänen", vorplan["2026"], ergebnis["Plan 2026"])

# Drei Fehlbeträge 2027: Übersicht S. 87 = Vorjahresplan; Erläuterungstext S. 78 passt nicht zu seinen eigenen Summen
s87 = zahlen(WP, 87, "Jahresüberschuss/", 6)
s70 = zahlen("HH2026_T2WP", 70, "Jahresüberschuss/", 6, "haushalt_2026.sqlite")
if s87 != s70:
    FEHLER.append("Übersicht S. 87 (2027) weicht von S. 70 (2026) ab")
pruefe("S. 87 Wert 2027 = Vorjahresplan", s87[4] / 1000, vorplan["2027"], 0.0001)
text78 = zahlen(WP, 78, "Jahresfehlbetrag in Höhe von", 1)[0] / 1000
ertrag77 = zahlen(WP, 77, "für das Jahr 2027 wird mit", 1)[0] / 1000
aufwand78 = zahlen(WP, 78, r"5,14%", 1)[0] / 1000
DREI = {"Erfolgsplan S. 83": -ergebnis["2027"], "Übersicht S. 87": -s87[4] / 1000, "Text S. 78": text78,
        "Summen im Text S. 77/78": aufwand78 - ertrag77}

# Bilanz Ende 2025 (S. 47/48)
ek25 = float("nan")
m = re.search(r"IV\. Jahresüberschuss [\d.,]+ \d+ ([\d.]+,\d\d)", seite(WP, 48))
if m:
    ek25 = float(m.group(1).replace(".", "").replace(",", ".")) / 1e6
pruefe("Eigenkapital Klinikum Ende 2025", ek25, 23.596323)
kasse25 = zahlen(WP, 47, "Guthaben bei Kreditinstituten", 1)[0] / 1e6
schuld25 = zahlen(WP, 48, "Verbindlichkeiten gegenüber Gesellschaftern", 1)[0] / 1e6
ergebnis["2032"] = ergebnis["2031"] + (ergebnis["2031"] - ergebnis["2030"])   # Zuwachs des letzten Planjahrs [A]
ek, stand = {"2025": ek25}, ek25
for j in range(2026, 2033):
    stand += ergebnis[str(j)]
    ek[str(j)] = stand

# Investitionsbedarf (S. 79) und Zuschuss des Kreises (S. 84)
invest = zahlen(WP, 79, "Gesamt:", 2)
INVEST = sum(invest) / 1000
pruefe("Investitionsbedarf", INVEST, 31.75)
zuschuss = dict(zip(SPALTEN, mio(zahlen(WP, 84, "Investitionszuschuss Landkreis", 10))))
pruefe("Investitionszuschuss 2025 + 2026", zuschuss["2025"] + zuschuss["2026"], 4.5)

# ------------------------------------------------------------------ 2 Kreis: Rückfluss des Darlehens im Finanzplan
fp25 = zahlen("HH2027_T1", 121, "25 Einzahlungen aus der", 6)           # Ist 2025, 2026, 2027–2030
tilgung = zahlen("HH2027_T1", 766, r"dienst- €", 6)
schuld = zahlen("HH2027_T1", 766, r"Verschuldung €", 6)
rueckfluss = {}
for i, j in ((2, 2027), (3, 2028), (4, 2029), (5, 2030)):
    rueckfluss[str(j)] = round((fp25[i] - (schuld[i] - schuld[i - 1] + tilgung[i])) / 1e6, 4)
sockel = rueckfluss["2028"]
pruefe("Sonstige Einzahlung 2030 = 2028", rueckfluss["2030"], sockel, 0.001)
DARLEHEN = round(rueckfluss["2029"] - sockel, 4)
pruefe("Zusätzliche Einzahlung 2029", DARLEHEN, 10.0, 0.001)

# ------------------------------------------------------------------ 3 Spanne für den Kreis (Zusatz zum Haushalt)
verlust = {j: -ergebnis[str(j)] for j in JAHRE}
inv = {j: (INVEST / 4 if j <= 2031 else 0.0) for j in JAHRE}             # gleichmäßig 2028–2031 [A]
null = {j: 0.0 for j in JAHRE}


def pfad(aufw, nur_kasse):
    """aufw belastet Ergebnis und Kasse, nur_kasse allein die Kasse; 3 % Zins auf den Zusatzstand des Vorjahres."""
    kk = ekw = 0.0
    out = {"ergebnis": {}, "eigenkapital": {}, "kassenkredit": {}}
    for j in JAHRE:
        e = aufw[j] + kk * ZINS
        ekw -= e
        kk += e + nur_kasse[j]
        out["ergebnis"][str(j)] = round(0.0 - e, 4) + 0.0
        out["eigenkapital"][str(j)] = round(ekw, 4)
        out["kassenkredit"][str(j)] = round(kk, 4)
    return out


dar = {j: (DARLEHEN if j == 2029 else 0.0) for j in JAHRE}
FAELLE = {
    "0 Planung geht auf": pfad(null, null),
    "1 Darlehen wird verlängert": pfad(null, dar),
    "2 Kreis gleicht Fehlbeträge aus": pfad(verlust, null),
    "3 dazu Investitionen, Darlehen bleibt": pfad({j: verlust[j] + inv[j] for j in JAHRE}, dar),
}
NEBENRECHNUNG = {"Darlehen fällt aus (statt 1, nicht zusätzlich zu 2 oder 3)": pfad(dar, null)}
kreis = json.loads(T19.read_text(encoding="utf-8"))["faelle"]
BASIS = {n: {k: kreis[n][k] for k in ("ergebnis", "kassenkredit")} for n in ("Plan HH 2027", "Realszenario ohne Maßnahmen")}

# ------------------------------------------------------------------ 4 Grafiken und Daten
svg1 = g.Svg("Ab 2027 plant das Klinikum jedes Jahr Fehlbeträge von 4 bis 5 Mio. EUR",
             "Säulen Jahresergebnis: Ist 2023–2025, erwartet 2026, Plan und Vorschau 2027–2031", h=205)
g.saeulen(svg1, [(str(j), ergebnis[str(j)], "Ist" if j <= 2025 else "Plan") for j in range(2023, 2032)],
          oben=28, unten=155, vmin=-6, vmax=2, schritt=2)
g.legende_ist_plan(svg1, 70, 197, ist="Ist", plan="erwartet 2026, Plan ab 2027")
svg1.quelle("Quelle: HH2027_T2WP S. 83")

svg2 = g.Svg("Je nach Entscheidung braucht der Kreis bis 2032 zusätzlich 0 bis rund 71 Mio. EUR Kassenkredit",
             "Linien zusätzlicher Kassenkredit des Kreises 2028–2032 je Fall", h=215)
g.linien(svg2, [
    dict(name="alles zusammen", werte={j: FAELLE["3 dazu Investitionen, Darlehen bleibt"]["kassenkredit"][str(j)] for j in JAHRE},
         farbe=g.SCHLECHT, beschriftung="letzter", strich=g.STRICH_PLAN),
    dict(name="Fehlbeträge", werte={j: FAELLE["2 Kreis gleicht Fehlbeträge aus"]["kassenkredit"][str(j)] for j in JAHRE},
         farbe=g.SCHLECHT, beschriftung="letzter"),
    dict(name="Darlehen bleibt", werte={j: FAELLE["1 Darlehen wird verlängert"]["kassenkredit"][str(j)] for j in JAHRE},
         farbe=g.IST, beschriftung="letzter"),
    dict(name="Planung geht auf", werte={j: 0.0 for j in JAHRE}, farbe=g.GUT, beschriftung="letzter")],
    JAHRE, vmin=0, schritt=20, oben=28, unten=188, rechts=570)
svg2.quelle("Quelle: eigene Rechnung nach HH2027_T2WP S. 79, 83; HH2027_T1 S. 121, 766")

beleg = {"klinikum": "HH2027_T2WP S. 47, 48, 77, 78, 79, 83, 84, 87; HH2026_T2WP S. 66, 70",
         "kreis": "HH2027_T1 S. 121 (Zeile 25), 766; T19 t19_kassenkredit.json"}
g.speichere(ZIEL, "K-00", dict(
    einheit="Mio. EUR", beleg=beleg, ergebnis_klinikum=ergebnis, ergebnis_vorjahresplan=vorplan,
    fehlbetraege_2027=DREI, eigenkapital_ohne_ausgleich=ek, kasse_ende_2025=kasse25, schuld_beim_kreis_ende_2025=schuld25,
    investitionsbedarf=INVEST, zuschuss_kreis_laut_klinikum=zuschuss), svg1, SKRIPT)
g.speichere(ZIEL, "K-01", dict(
    einheit="Mio. EUR", beleg=beleg, zins=ZINS, sonstige_einzahlungen_finanzplan=rueckfluss, darlehen_2029=DARLEHEN,
    faelle_zusatz=FAELLE, nebenrechnung=NEBENRECHNUNG, basis_kreis=BASIS), svg2, SKRIPT)
# Seit der Verdichtung 01.01.2027 steht die Spanne im Anhang: gleiche Grafik unter dem Anhangnamen
svg2.schreibe(ZIEL / "grafiken" / "AH-K_1.svg")

if FEHLER:
    print("FEHLER:\n  " + "\n  ".join(FEHLER))
    sys.exit(1)
if __name__ == "__main__":
    print("K-00, K-01 geschrieben, Gegenproben ohne Abweichung")
