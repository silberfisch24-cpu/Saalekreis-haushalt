#!/usr/bin/env python3
"""T9 – Vertiefung der Hauptbefunde auf Gesamtebene (HH 2027).

Erzeugt aus db/haushalt.sqlite (nur lesend) drei Analysen und eine Übersicht:
  A1_DEFIZIT_HAUSHALTSAUSGLEICH.md   – Defizit 2027, Rücklage, Haushaltsausgleich, Eigenkapital
  A2_LIQUIDITAET.md                  – Finanzmittelbestand, Treiber, Liquiditäts- und Investitionskredite
  A3_ANSAETZE_VS_IST.md              – Ansätze 2026/2027 gegenüber Ist 2025 (Planungsgenauigkeit)
  README.md                          – Übersicht, Zuordnung zu T8 „Auf einen Blick“, Verweise
  out/pruefungen.txt                 – Abstimmungen und Textbelegprüfung (müssen alle OK sein)
  out/ansaetze_vs_ist.csv            – alle Produkte mit Muster „Plan weit vom Ist“
  out/hauptbefunde_atlas.json        – Kernaussagen für den Haushaltsatlas (Abstimmung mit T2)

Aufruf aus dem Repo-Root:  python3 -I analysen/hauptbefunde/erzeuge_hauptbefunde.py
Zahlen ausschließlich aus der DB (Tabelle wert, Seitentexte seite). Werte, die nur im Fließtext des Vorberichts
stehen, werden als wörtlicher Textbeleg gegen den Seitentext geprüft (TEXTBELEGE).
"""
import csv
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "db" / "haushalt.sqlite"
OUT_DIR = Path(__file__).resolve().parent
OUT = OUT_DIR / "out"
DOK = "HH2027_T1"
PJ, PS = 2027, "Vorlage"
JAHRE = [2025, 2026, 2027, 2028, 2029, 2030]

# Relevanz E-011 (wie T8): ≥ 250 TEUR oder (≥ 50 TEUR und ≥ 5 %)
SCHWELLE_ABS, SCHWELLE_PCT, SCHWELLE_GROSS = 50_000, 0.05, 250_000


def relevant(delta, basis):
    d = abs(delta)
    if d >= SCHWELLE_GROSS:
        return True
    if d >= SCHWELLE_ABS:
        return (not basis) or d / abs(basis) >= SCHWELLE_PCT
    return False


# ------------------------------------------------------------------ Zahlformat (deutsch)
def fz(x, nk=1, vz=False):
    s = f"{abs(x):,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if x < 0 and round(abs(x), nk) != 0:
        return "−" + s
    return ("+" + s) if (vz and round(x, nk) != 0) else s


def mio(eur, vz=False):
    return fz(eur / 1e6, 1, vz)


def teur(eur, vz=False):
    return fz(eur / 1e3, 1, vz)


def proz(x, nk=1):
    return fz(100 * x, nk) + " %"


# ------------------------------------------------------------------ Textbelege (wörtlich, gegen Seitentext geprüft)
# Schlüssel: (dokument_id, seite, wörtlicher Ausschnitt). Zahlen daraus werden nur verwendet, wenn der Ausschnitt passt.
TEXTBELEGE = {
    "ruecklage_stand_2025": (DOK, 92, "Stand 31.12.2025: 36.485,6 TEUR"),
    "ruecklage_zufuehrung_2025": (DOK, 92, "Zuführung Ergebnis 2025: 26.950,2 TEUR"),
    "ruecklage_reste_2025": (DOK, 92, "Haushaltsreste Ergebnishaushalt 2025: -5.657,4 TEUR"),
    "ruecklage_ausgleich_2026": (DOK, 92, "Ausgleich Ergebnisplan 2026: -38.112,3 TEUR"),
    "ruecklage_stand_2026": (DOK, 92, "voraussichtlicher Stand 31.12.2026: 19.666,1 TEUR"),
    "ruecklage_30mio": (DOK, 92, "durch eine voraussichtliche Ergebnisverbesserung von ca. 10,0 Mio. EUR tatsächlich ca. "
                                 "30,0 Mio. EUR bestandsmäßig für den Haushaltsausgleich 2027 zur Verfügung stehen könnten"),
    "fipla_nicht_ausgeglichen": (DOK, 92, "Die mittelfristige Finanzplanung bis zum HHJ 2030 ist in den Erträgen und "
                                          "Aufwendungen nicht ausgeglichen."),
    "konsolidierungsmassnahmen": (DOK, 92, "Durch Konsolidierungsmaßnahmen, einer sparsamen Bewirtschaftung der "
                                           "Haushaltsmittel und der noch vorhandenen ordentlichen Rücklage ist es das Ziel, "
                                           "den Haushalt 2027 im Jahresergebnis auszugleichen."),
    "keine_deckungsreserve": (DOK, 92, "Im HHJ 2027 wird aufgrund des defizitären Haushaltes keine allgemeine "
                                       "Deckungsreserve veranschlagt."),
    "kassenkredite_2028": (DOK, 92, "Ab den HHJ 2028/2029 wird zunehmend die Inanspruchnahme von Kassenkrediten "
                                    "erforderlich sein."),
    "ausgleich_nicht_gesichert": (DOK, 26, "so dass der Haushaltsausgleich im Ergebnisplan 2027 zunächst nicht "
                                           "vollständig gesichert wäre"),
    "vorlage_ruecklage": ("HH2027_VORLAGE", 1, "Der Bestand der Rücklage beträgt gemäß Jahresabschluss 2025 19,6 Mio. EUR."),
    "vorlage_hkm": ("HH2027_VORLAGE", 1, "sowie durch Haushaltskonsolidierungsmaßnahmen ist es die Zielstellung, den "
                                         "Haushalt im Jahresergebnis 2027 auszugleichen."),
    "eigenkapital": (DOK, 22, "Eigenkapital 130.081.370,81 135.548.488,26 134.279.156,45 139.763.098,95 168.496.468,31"),
    "erheblichkeit_5mio": (DOK, 10, "Bis zu einer Erhöhung des Fehlbetrages um 5.000.000,00 EUR gilt der neue Fehlbetrag "
                                    "als nicht erheblich"),
    "liqkredit_hoechstbetrag": (DOK, 9, "Der Höchstbetrag der Liquiditätskredite wird festgesetzt auf 20.000.000,00 EUR"),
    "gebundene_mittel": (DOK, 35, "Der Zahlungsmittelbestand am 31.12.2025 beträgt 109.185,2 TEUR. Davon sind ca. 80 v. H. "
                                  "gebundene Mittel."),
    "liqkredit_ab_2028": (DOK, 35, "ist davon auszugehen, dass der Landkreis ab dem HHJ 2028/2029 Liquiditätskredite in "
                                   "Anspruch nehmen muss"),
    "verschuldung_2030": (DOK, 94, "wird sich die Verschuldung planmäßig im HHJ 2030 bei 69.292,6 TEUR bewegen. Das bedeutet "
                                   "mittelfristig eine Neuverschuldung von 27.184,5 TEUR."),
    "schuldendienst": (DOK, 94, "Das bedeutet, dass der Schuldendienst nicht mehr aus eigenen Mitteln erbracht werden kann "
                                "und zukünftig über Kassenkredite finanziert werden muss."),
    "verbindlichkeiten_inv": (DOK, 768, "Investitionsförderungsmaßnahmen 42.108.092 38.878.092"),
    "verbindlichkeiten_liq": (DOK, 768, "Verbindlichkeiten aus Liquiditätskrediten 0 0"),
    "uebertragung_invest": (DOK, 20, "Ausgabeermächtigungen für investive Maßnahmen wurden in Höhe von 51.286,6 TEUR nach "
                                     "2026 übertragen."),
    "liquiditaet_2025": (DOK, 20, "Die Liquidität war über das gesamte Haushaltsjahr gesichert, Kassenverstärkungskredite "
                                  "wurden nicht benötigt."),
    "plan_2025": (DOK, 19, "Der Ergebnisplan beinhaltete einen Haushaltsüberschuss von 17.166,7 TEUR"),
    "nachtrag_2025": (DOK, 19, "Mit dem Nachtragshaushaltsplan wurde der Haushaltsüberschuss im Ergebnisplan um 5.664,9 "
                               "TEUR auf 11.501,8 TEUR reduziert."),
    "ist_2025_besser": (DOK, 19, "Die Jahresrechnung 2025 weist gegenüber der Planung ein besseres Ergebnis aus. Das "
                                 "bereinigte Jahresergebnis (abzüglich gebundener Mittel) beträgt 21.292,8 TEUR."),
    "plan_2026": (DOK, 20, "mit einem Defizit im Ergebnishaushalt in Höhe von 35.456,1 TEUR vom Kreistag beschlossen"),
    "nachtrag_2026": (DOK, 22, "Mit dem Nachtragshaushalt erhöht sich das Haushaltsdefizit im Ergebnisplan um 2.656,2 TEUR "
                               "auf 38.112,3 TEUR."),
    "personal_tarif": (DOK, 93, "In den Personalaufwendungen ist jährlich eine Erhöhung von ca. 2 v. H. für "
                                "Tarifanpassungen eingeplant."),
    "personal_kompensation": (DOK, 93, "Erfahrungsgemäß ist jedoch davon auszugehen, dass durch die Nichtbesetzung von "
                                       "Stellen, Elternzeiten und Abgängen aus anderen Gründen erforderliche Mittel "
                                       "kompensiert werden können."),
    "personalbudget": (DOK, 37, "Aufwendungen 73.869.425,63 78.752.500 81.280.000"),
    "besetzung": (DOK, 38, "90,11"),
    "hebesaetze_2011": ("HH2027_ANL3", 2, "Seit dem Haushaltsjahr 2011 sind die Hebesätze unverändert."),
    "umlagegrundlagen": ("HH2027_ANL3", 3, "406.851.865 254.209.889 287.326.392 33.116.503"),
    "anl3_defizit": ("HH2027_ANL3", 21, "Bei unveränderten Hebesätzen der Kreisumlage verbleibt im Kreishaushalt 2027 ein "
                                        "Defizit von 35,0 Mio. EUR."),
    "anl3_keine_ruecklagen": ("HH2027_ANL3", 21, "Mittelfristig werden jedoch keine Rücklagen mehr zum Ausgleich der "
                                                 "Haushaltsdefizite zur Verfügung stehen."),
    "bud_0201_it": (DOK, 19, "Budget 02-1 Amt für IT & Kommunikation"),
    "bud_s15_0201": (DOK, 15, "02-1 Personalamt"),
    "bud_s15_0204": (DOK, 15, "02-4 Amt für IT und Kommunikation"),
    "tilgung_s37": (DOK, 37, "Tilgung 3.230,0 3.300,0 3.750,0 4.350,0 4.140,0"),
    "ausgleich_ab_2028": (DOK, 94, "Gemäß vorliegender mittelfristiger Finanzplanung ist der Haushaltsausgleich (mit "
                                   "Inanspruchnahme Rücklage) ab dem HHJ 2028 nicht mehr gegeben."),
    "kredit_2025_text": (DOK, 20, "Im HHJ 2025 erfolgte die Aufnahme von einem Kommunalkredit in Höhe von 2.000,0 TEUR"),
}

# Ergebnisverbesserungen 2025 lt. Vorbericht (S. 19–20); Budgetkennung wie gedruckt, Zuordnung 2027 nach Name
VERBESSERUNGEN_2025 = [
    # (Budget wie gedruckt, Mio. EUR, Seite, Budgets 2027 für die Produktzuordnung)
    ("99-1 Personal", 0.9, 19, []),
    ("02-1 Amt für IT & Kommunikation¹", 0.8, 19, ["02-4"]),
    ("02-5 Stabsstelle Organisation", 1.0, 19, ["02-5"]),
    ("04 Amt f. Bildung und Ausbildungsförderung", 2.2, 19, ["04-1", "04-2"]),
    ("06-1 Sozialamt", 1.5, 19, ["06-1"]),
    ("06-4 SGB II", 1.3, 20, ["06-4"]),
    ("09-1 Amt f. Bauordnung und Denkmalschutz", 0.7, 20, ["09-1"]),
    ("09-2 Bauamt", 3.2, 20, ["09-2"]),
    ("10 zentrale Finanzleistungen", 0.8, 20, ["10"]),
]

ZEILEN_NAME = {1: "Steuern", 2: "Zuwendungen, allg. Umlagen", 3: "sonstige Transfererträge",
               4: "öffentl.-rechtl. Leistungsentgelte", 5: "privatrechtl. Entgelte, Kostenerstattungen",
               6: "sonstige ordentliche Erträge", 7: "Finanzerträge", 10: "Personalaufwendungen",
               11: "Versorgungsaufwendungen", 12: "Sach- und Dienstleistungen", 13: "Transferaufwendungen",
               14: "sonstige ordentliche Aufwendungen", 15: "Zinsen", 16: "Abschreibungen",
               23: "Erträge aus interner Leistungsverrechnung", 24: "Aufwendungen aus interner Leistungsverrechnung"}

PRUEF = []


def pruefe(name, ok, detail=""):
    PRUEF.append((name, bool(ok), detail))


def norm(t):
    t = t.replace("­", "")
    t = re.sub(r"-\n(?=[a-zäöüß])", "", t)      # Silbentrennung am Zeilenende
    t = t.replace("-\n", "-")
    return re.sub(r"\s+", " ", t).strip()


class Daten:
    def __init__(self, con):
        self.c = con
        self._seiten = {}

    def seite(self, dok, s):
        k = (dok, s)
        if k not in self._seiten:
            r = self.c.execute("select text from seite where dokument_id=? and seite=? order by verfahren='pdfplumber' desc",
                               (dok, s)).fetchone()
            self._seiten[k] = norm(r[0]) if r else ""
        return self._seiten[k]

    def g(self, plan, z, j):
        r = self.c.execute("select betrag_eur, seite from wert where planjahr=? and planstand=? and ebene='gesamt' "
                           "and plan=? and zeile_nr=? and jahr=?", (PJ, PS, plan, z, j)).fetchone()
        return r[0]

    def gs(self, plan, z):
        return self.c.execute("select seite from wert where planjahr=? and planstand=? and ebene='gesamt' and plan=? "
                              "and zeile_nr=? limit 1", (PJ, PS, plan, z)).fetchone()[0]

    def e(self, z, j):
        return self.g("Ergebnisplan", z, j)

    def f(self, z, j):
        return self.g("Finanzplan", z, j)


def beleg(D, key):
    dok, s, ausschnitt = TEXTBELEGE[key]
    ok = norm(ausschnitt) in D.seite(dok, s)
    pruefe(f"Textbeleg {key} ({dok} S. {s})", ok, ausschnitt[:70])
    return ok


def S(s, dok=DOK):
    return f"S. {s}" if dok == DOK else f"{dok} S. {s}"


# ================================================================== Berechnungen
def berechne(D):
    R = {}
    c = D.c
    for k in TEXTBELEGE:
        beleg(D, k)

    # --- Ergebnisplan gesamt
    R["erg"] = {j: D.e(22, j) for j in JAHRE}
    R["ertr"] = {j: D.e(9, j) for j in JAHRE}
    R["aufw"] = {j: D.e(17, j) for j in JAHRE}
    pruefe("Ergebnis = Erträge − Aufwendungen (alle Jahre)",
           all(abs(R["ertr"][j] - R["aufw"][j] - R["erg"][j]) < 1 for j in JAHRE))
    R["s_erg"] = D.gs("Ergebnisplan", 22)

    # --- Rücklage (S. 92), Textwerte
    rl = dict(stand25=36_485_600, zuf25=26_950_200, reste25=-5_657_400, ausgl26=-38_112_300, stand26=19_666_100)
    pruefe("Rücklagenrechnung S. 92 geht auf", abs(rl["stand25"] + rl["zuf25"] + rl["reste25"] + rl["ausgl26"]
                                                     - rl["stand26"]) < 1)
    pruefe("Ausgleich 2026 (S. 92) = Jahresergebnis 2026 (S. 120)", abs(rl["ausgl26"] - R["erg"][2026]) < 100)
    pruefe("Zuführung 2025 + Sonderrücklage 1.746,8 = Jahresergebnis 2025",
           abs(rl["zuf25"] + 1_746_800 - R["erg"][2025]) < 200)
    R["rl"] = rl
    R["luecke_ohne"] = -R["erg"][2027] - rl["stand26"]
    R["luecke_mit"] = -R["erg"][2027] - 30_000_000
    R["noetige_verbesserung_2026"] = R["luecke_ohne"]
    R["fehl_28_30"] = sum(R["erg"][j] for j in (2028, 2029, 2030))
    R["fehl_26_30"] = sum(R["erg"][j] for j in (2026, 2027, 2028, 2029, 2030))

    # --- Eigenkapital (S. 22) – einfache Fortschreibung mit den Jahresergebnissen
    ek25 = 168_496_468.31
    R["ek25"] = ek25
    ek = {2025: ek25}
    for j in (2026, 2027, 2028, 2029, 2030):
        ek[j] = ek[j - 1] + R["erg"][j]
    R["ek"] = ek
    R["ek_negativ_ab"] = next((j for j in (2026, 2027, 2028, 2029, 2030) if ek[j] < 0), None)

    # --- Entwurf → Vorlage (Anl. 2)
    r = c.execute("select betrag_alt, betrag_neu, differenz, seite from planaenderung where abschnitt like 'Ergebnisplan%' "
                  "and zeilentyp='Summe' and erlaeuterung='Ergebnisplan'").fetchone()
    R["entwurf"] = dict(alt=r[0], neu=r[1], diff=r[2], seite=r[3])
    pruefe("Anl. 2: Ergebnis neu = Jahresergebnis 2027", abs(r[1] - R["erg"][2027]) < 1)
    r = c.execute("select differenz from planaenderung where abschnitt like 'Ergebnisplan%' and sachkonto='418200'").fetchone()
    R["entwurf_ku"] = r[0]

    # --- Struktur 2027: Teilhaushalte
    th = c.execute("select w.budget_kz, b.bezeichnung, w.betrag_eur, w.seite from wert w left join budget b on "
                   "b.budget_kz=w.budget_kz and b.haushaltsjahr=? and b.art='Fachbudget' where w.planjahr=? and "
                   "w.planstand=? and w.ebene='budget' and w.plan='Ergebnisplan' and w.zeile_nr=25 and w.jahr=? "
                   "order by w.budget_kz", (PJ, PJ, PS, PJ)).fetchall()
    R["th"] = th
    thj = {}
    for kz, j, b in c.execute("select budget_kz, jahr, betrag_eur from wert where planjahr=? and planstand=? and "
                              "ebene='budget' and plan='Ergebnisplan' and zeile_nr=25", (PJ, PS)):
        thj.setdefault(kz, {})[j] = b
    R["thj"] = thj
    for j in JAHRE:
        pruefe(f"Summe Teilhaushalte = Jahresergebnis {j}", abs(sum(v[j] for v in thj.values()) - D.e(22, j)) < 1)
    R["th_bedarf"] = sum(x[2] for x in th if x[0] != "10")
    R["th_deckung"] = sum(x[2] for x in th if x[0] == "10")
    pruefe("Summe Teilhaushalte = Jahresergebnis 2027", abs(R["th_bedarf"] + R["th_deckung"] - R["erg"][2027]) < 1)

    # --- Konten: Wirkung Ist 2025 → 2027 und 2027 → 2030 (+ = entlastet)
    rows = c.execute("select sachkonto, zeile_nr, produkt_nr, jahr, betrag_eur from wert where planjahr=? and "
                     "planstand=? and ebene='konto' and plan='Ergebnisplan' and zeile_nr between 1 and 24",
                     (PJ, PS)).fetchall()
    K = {}
    for sk, z, p, j, b in rows:
        K.setdefault((sk, z, p), {}).setdefault(j, 0.0)
        K[(sk, z, p)][j] += b
    R["K"] = K

    def wirkung(z, a, b):
        return (b - a) if (z <= 8 or z in (19, 23)) else -(b - a)

    def summe(filter_fn, j1, j2):
        s = 0.0
        for (sk, z, p), v in K.items():
            if filter_fn(sk, z, p):
                s += wirkung(z, v.get(j1, 0.0), v.get(j2, 0.0))
        return s

    R["wirk_ges_25_27"] = summe(lambda sk, z, p: True, 2025, 2027)
    pruefe("Kontensumme Wirkung 2025→2027 = Δ Jahresergebnis",
           abs(R["wirk_ges_25_27"] - (R["erg"][2027] - R["erg"][2025])) < 10)
    R["wirk_ku"] = summe(lambda sk, z, p: sk == "418200", 2025, 2027)
    R["wirk_sz"] = summe(lambda sk, z, p: sk == "411101", 2025, 2027)
    R["ku"] = {j: sum(v.get(j, 0) for (sk, z, p), v in K.items() if sk == "418200") for j in JAHRE}
    R["sz"] = {j: sum(v.get(j, 0) for (sk, z, p), v in K.items() if sk == "411101") for j in JAHRE}
    rest = {}
    for z in ZEILEN_NAME:
        rest[z] = summe(lambda sk, zz, p, z=z: zz == z and sk not in ("418200", "411101"), 2025, 2027)
    R["wirk_rest_zeilen"] = rest
    R["wirk_rest"] = sum(rest.values())
    pruefe("Zerlegung 2025→2027 vollständig",
           abs(R["wirk_ku"] + R["wirk_sz"] + R["wirk_rest"] - R["wirk_ges_25_27"]) < 10)
    R["zeilen_27_30"] = {z: summe(lambda sk, zz, p, z=z: zz == z, 2027, 2030) for z in ZEILEN_NAME}
    pruefe("Zerlegung 2027→2030 vollständig",
           abs(sum(R["zeilen_27_30"].values()) - (R["erg"][2030] - R["erg"][2027])) < 10)

    # --- Hebel-Größenordnungen
    R["umlagegrundlagen_2027"] = 287_326_392
    R["hebesatzpunkt"] = R["umlagegrundlagen_2027"] / 100
    R["punkte_fuer_luecke"] = R["luecke_ohne"] / R["hebesatzpunkt"]
    fr = c.execute("select count(*), sum(w.betrag_eur) from aufgabenart a join wert w on w.produkt_nr=a.schluessel "
                   "and w.ebene='produkt' and w.plan='Ergebnisplan' and w.zeile_nr=25 and w.jahr=? and w.planjahr=? "
                   "and w.planstand=? where a.ebene='produkt' and a.kategorie='freiwillig'", (PJ, PJ, PS)).fetchone()
    R["freiwillig_n"], R["freiwillig_eur"] = fr
    gs = c.execute("select count(*), sum(w.betrag_eur) from aufgabenart a join wert w on w.produkt_nr=a.schluessel "
                   "and w.ebene='produkt' and w.plan='Ergebnisplan' and w.zeile_nr=25 and w.jahr=? and w.planjahr=? "
                   "and w.planstand=? where a.ebene='produkt' and a.in_summe_gestaltbar='ja'", (PJ, PJ, PS)).fetchone()
    R["gestaltbar_n"], R["gestaltbar_eur"] = gs

    # --- Finanzplan
    R["fp"] = {z: {j: D.f(z, j) for j in JAHRE} for z in (8, 16, 19, 22, 23, 25, 26, 27, 28, 29, 30, 14)}
    for j in JAHRE:
        ok = abs(R["fp"][16][j] + R["fp"][23][j] + R["fp"][27][j] - R["fp"][28][j]) < 2
        ok2 = abs(R["fp"][29][j] + R["fp"][28][j] - R["fp"][30][j]) < 2
        pruefe(f"Finanzplan {j}: lfd + inv + fin = Änderung; Anfang + Änderung = Ende", ok and ok2)
    J5 = (2026, 2027, 2028, 2029, 2030)
    J4 = (2027, 2028, 2029, 2030)
    sm = lambda z, js: sum(R["fp"][z][j] for j in js)
    R["c26"] = {k: sm(z, J5) for k, z in (("lfd", 16), ("inv", 23), ("fin", 27), ("aend", 28))}
    R["c27"] = {k: sm(z, J4) for k, z in (("lfd", 16), ("inv", 23), ("fin", 27), ("aend", 28), ("inv_ein", 19),
                                           ("inv_aus", 22), ("kredit", 25), ("tilg", 26))}
    pruefe("Bestand Ende 2025 + Änderungen 2026–2030 = Bestand Ende 2030",
           abs(R["fp"][30][2025] + R["c26"]["aend"] - R["fp"][30][2030]) < 5)
    R["fuenftel"] = {j: R["fp"][8][j] / 5 for j in JAHRE}
    R["frei_2025"] = R["fp"][30][2025] * 0.2
    R["s_fp"] = D.gs("Finanzplan", 16)
    R["s_bestand"] = D.gs("Finanzplan", 30)
    R["schulden_inv_2027"] = 38_878_092
    R["schulden_inv_2030"] = 69_292_600
    R["schulden_2030_gesamt"] = R["schulden_inv_2030"] - R["fp"][30][2030]

    # --- A3: Produkte, Ansatz vs. Ist
    prods = c.execute("select p.produkt_nr, p.bezeichnung, p.budget_kz, p.seite_von from produkt p where "
                      "p.haushaltsjahr=?", (PJ,)).fetchall()
    PM = {p[0]: dict(bez=p[1], th=p[2]) for p in prods}
    R["PM"] = PM
    erg = {}
    for pnr, j, b, s in c.execute("select produkt_nr, jahr, betrag_eur, seite from wert where planjahr=? and planstand=? "
                                  "and ebene='produkt' and plan='Ergebnisplan' and zeile_nr=25", (PJ, PS)):
        erg.setdefault(pnr, {"s": s})[j] = b
    EIN_TXT = {"Pflicht_eigen_gebunden": "Pflicht, kein Spielraum", "Pflicht_uebertragen": "Pflicht (übertragen), kein Spielraum",
               "Pflicht_eigen_gestaltbar": "Pflicht im Ob, Umfang gestaltbar", "freiwillig": "freiwillig"}
    ein = {r[0]: EIN_TXT.get(r[1], r[1]) for r in c.execute("select schluessel, kategorie from aufgabenart where ebene='produkt'")}
    bp = {}
    for kz, pnr in c.execute("select budget_kz, produkt_nr from budget_produkt where haushaltsjahr=?", (PJ,)):
        bp.setdefault(pnr, []).append(kz)
    thbez = {r[0]: r[1] for r in c.execute("select budget_kz, bezeichnung from budget where haushaltsjahr=? and "
                                          "art='Fachbudget'", (PJ,))}
    R["thbez"] = thbez
    weit = []
    for pnr, e in erg.items():
        if not all(j in e for j in JAHRE):
            continue
        ist, a26, a27, a28 = e[2025], e[2026], e[2027], e[2028]
        if ist and relevant(a27 - ist, ist) and relevant(a26 - ist, ist) and (a27 - ist > 0) == (a26 - ist > 0) \
                and abs(a27 - ist) >= SCHWELLE_GROSS:
            spitze = relevant(a28 - a27, a27) and (a28 - a27 > 0) != (a27 - ist > 0)
            weit.append(dict(produkt_nr=pnr, bezeichnung=PM.get(pnr, {}).get("bez", ""), teilhaushalt=PM.get(pnr, {}).get("th"),
                             budgets=",".join(sorted(bp.get(pnr, []))), ist_2025=ist, ansatz_2026=a26, ansatz_2027=a27,
                             fipla_2028=a28, abstand_2027=a27 - ist, richtung="ungünstiger" if a27 < ist else "günstiger",
                             verlauf_2028="Spitze 2027" if spitze else "bleibt", einstufung_t5=ein.get(pnr, ""),
                             dokument_id=DOK, seite=e["s"]))
    weit.sort(key=lambda r: r["abstand_2027"])
    R["weit_alle"] = weit
    R["weit_ung"] = [r for r in weit if r["richtung"] == "ungünstiger" and r["produkt_nr"] != "61111"]
    R["weit_gue"] = [r for r in weit if r["richtung"] == "günstiger"]
    R["weit_61111"] = [r for r in weit if r["produkt_nr"] == "61111"]
    R["sum_ung"] = sum(r["abstand_2027"] for r in R["weit_ung"])
    R["sum_gue"] = sum(r["abstand_2027"] for r in R["weit_gue"])
    # Abgleich mit T8 (out/auffaelligkeiten.csv)
    t8 = OUT_DIR.parent / "gesamtbericht" / "out" / "auffaelligkeiten.csv"
    if t8.exists():
        t8set = {r["schluessel"] for r in csv.DictReader(open(t8, encoding="utf-8")) if r["muster"] == "Plan weit vom Ist"}
        pruefe("Produktmenge „Plan weit vom Ist“ identisch mit T8", t8set == {r["produkt_nr"] for r in weit},
               f"T8 {len(t8set)}, T9 {len(weit)}")
    # je Teilhaushalt
    grp = {}
    for r in R["weit_ung"]:
        g = grp.setdefault(r["teilhaushalt"], dict(n=0, ist=0.0, a27=0.0, abst=0.0, spitze=0.0, bleibt=0.0))
        g["n"] += 1
        g["ist"] += r["ist_2025"]
        g["a27"] += r["ansatz_2027"]
        g["abst"] += r["abstand_2027"]
        g["spitze" if r["verlauf_2028"] == "Spitze 2027" else "bleibt"] += r["abstand_2027"]
    R["grp"] = grp
    R["ung_spitze"] = sum(g["spitze"] for g in grp.values())
    R["ung_bleibt"] = sum(g["bleibt"] for g in grp.values())
    pruefe("Gruppen = Summe ungünstig", abs(R["ung_spitze"] + R["ung_bleibt"] - R["sum_ung"]) < 1)
    # nach Planzeile für die ungünstigen Produkte
    setp = {r["produkt_nr"] for r in R["weit_ung"]}
    R["ung_zeilen"] = {z: summe(lambda sk, zz, p, z=z: zz == z and p in setp, 2025, 2027) for z in ZEILEN_NAME}
    pruefe("Planzeilen der 26 Produkte = Summe Abstand", abs(sum(R["ung_zeilen"].values()) - R["sum_ung"]) < 10)
    # Budgets mit Verbesserung 2025 ↔ Produkte weit über Ist
    vb = []
    for name, m, s, kzs in VERBESSERUNGEN_2025:
        treffer = [r["produkt_nr"] for r in R["weit_ung"] if set(r["budgets"].split(",")) & set(kzs)]
        vb.append((name, m, s, kzs, treffer))
    R["vb"] = vb
    R["vb_summe"] = sum(m for _, m, _, _ in VERBESSERUNGEN_2025)
    # Planverlauf 2025/2026 (Vorbericht)
    R["plan25"], R["nachtrag25"], R["bereinigt25"] = 17_166_700, 11_501_800, 21_292_800
    R["plan26"], R["nachtrag26"] = -35_456_100, -38_112_300
    pruefe("Nachtrag 2025: 17.166,7 − 5.664,9 = 11.501,8", abs(R["plan25"] - 5_664_900 - R["nachtrag25"]) < 1)
    pruefe("Nachtrag 2026: −35.456,1 − 2.656,2 = −38.112,3", abs(R["plan26"] - 2_656_200 - R["nachtrag26"]) < 1)
    pruefe("Nachtrag 2026 = Ansatz 2026 im Plan 2027", abs(R["nachtrag26"] - R["erg"][2026]) < 100)
    # Personalbudget 99-1 (S. 37)
    R["pb_ist25"], R["pb_26"], R["pb_27"] = 73_869_425.63, 78_752_500, 81_280_000
    R["pers"] = {j: D.e(10, j) for j in JAHRE}
    # Tilgung 2027: Kredittilgung (S. 37) + Ausleihungen an EFA (Anl. 2, Konto 795530)
    R["tilg_kredit_27"] = 3_300_000
    r = c.execute("select betrag_neu, seite from planaenderung where abschnitt='Finanzierungstätigkeit' and "
                  "sachkonto='795530'").fetchone()
    R["tilg_efa_27"], R["tilg_efa_s"] = r
    pruefe("Tilgung 2027 = Kredittilgung S. 37 + Ausleihungen EFA Anl. 2",
           abs(R["tilg_kredit_27"] + R["tilg_efa_27"] - D.f(26, 2027)) < 1)
    R["vk"] = K.get(("502100", 10, "11141"), {})
    R["pi"] = plan_ist_vorjahre(R)
    R["vj"] = vorjahre_bilanz(R)
    R["gen"] = genehmigung_2026()
    return R


# ------------------------------------------------------------------ B3/B4 (Nachtschicht): Belege aus Vorjahresplänen und JA
EXT = {"HH2027_T1": ("db", DB),
       "HH2025_T1": ("db", ROOT / "db" / "haushalt_2025.sqlite"),
       "HH2026_T1": ("db", ROOT / "db" / "haushalt_2026.sqlite"),
       "REG_2023_JA_Jahresabschluss": ("pdf", ROOT / "raw" / "pdf" / "2023_JA_Jahresabschluss.pdf"),
       "REG_2024_JA_Jahresabschluss": ("pdf", ROOT / "raw" / "pdf" / "2024_JA_Jahresabschluss.pdf"),
       "LVwA_GEN_HH2026": ("pdf", ROOT / "raw" / "pdf" / "2026_Genehmigung_LVwA-Verfuegung.pdf")}
GEN = "LVwA_GEN_HH2026"   # Genehmigungsverfügung des Landesverwaltungsamts zum HH 2026 (raw/pdf/2026_Genehmigung_LVwA-Verfuegung.pdf)
_EXT_CACHE = {}


def ext_text(dok, s):
    if (dok, s) not in _EXT_CACHE:
        art, pfad = EXT[dok]
        if art == "db":
            con = sqlite3.connect(f"file:{pfad}?mode=ro", uri=True)
            r = con.execute("select text from seite where dokument_id=? and seite=? order by verfahren='pdfplumber' desc",
                            (dok, s)).fetchone()
            con.close()
            t = r[0] if r else ""
        else:
            import pdfplumber
            with pdfplumber.open(pfad) as p:
                t = p.pages[s - 1].extract_text() or ""
        _EXT_CACHE[(dok, s)] = norm(t)
    return _EXT_CACHE[(dok, s)]


def zahl_de(t):
    return float(t.replace(".", "").replace(",", "."))


def ext_wert(name, dok, s, rx, gruppen=(1,)):
    """Wert(e) per Regex auf der angegebenen Seite; Fundstelle wird geprüft. Gibt Liste der Zahlen zurück."""
    m = re.search(rx, ext_text(dok, s))
    pruefe(f"Vorjahresbeleg {name} ({dok} S. {s})", m, rx[:70])
    if not m:
        return [None] * len(gruppen)
    return [zahl_de(m.group(g)) for g in gruppen] if gruppen else []


def vorjahre_bilanz(R):
    V = {}
    J23, J24 = "REG_2023_JA_Jahresabschluss", "REG_2024_JA_Jahresabschluss"
    rx_frei = r"Sicherung des Haushaltsausgleichs künftiger Jahre ([\d.,]+) ([\d.,]+)"
    V["frei22"], V["frei23"] = ext_wert("Rücklage frei 2022/2023", J23, 23, rx_frei, (1, 2))
    v23b, V["frei24"] = ext_wert("Rücklage frei 2023/2024", J24, 26, rx_frei, (1, 2))
    pruefe("Rücklage frei 31.12.2023: JA 2023 = JA 2024 (Vorjahresspalte)", abs(V["frei23"] - v23b) < 1)
    V["bilanz24"], = ext_wert("Rücklage Bilanz 2024 und frei verfügbarer Teil", J24, 26,
                              r"sehr hohen Bestand von ([\d.,]+) EUR aus\. Davon stehen allerdings nur [\d.,]+ EUR zum Haushaltsausgleich")
    V["s"] = {"J23": 23, "J24": 26}
    # Erwartungen früherer Pläne (Vorbericht „Voraussichtlicher Stand der ordentlichen Rücklage“)
    V["hh25_stand23"], V["hh25_erw25"] = [x * 1000 for x in ext_wert(
        "HH 2025 Rücklage", "HH2025_T1", 83,
        r"Stand 31\.12\.2023: ([\d.,]+) TEUR .*?voraussichtlicher Stand 31\.12\.2025: ([\d.,]+) TEUR", (1, 2))]
    V["hh26_stand24"], V["hh26_zuf24"], V["hh26_erw25"] = [x * 1000 for x in ext_wert(
        "HH 2026 Rücklage", "HH2026_T1", 88,
        r"Stand 31\.12\.2024: ([\d.,]+) TEUR Zuführung Ergebnis 2024: ([\d.,]+) TEUR .*?voraussichtlicher Stand 31\.12\.2025: "
        r"([\d.,]+) TEUR", (1, 2, 3))]
    for dok, s in (("HH2025_T1", 83), ("HH2026_T1", 88)):
        ext_wert(f"„im HHJ 2026 vollständig aufgebraucht“ {dok}", dok, s,
                 r"Die Rücklagemittel werden gemäß der vorliegenden Planung im HHJ 2026 vollständig aufge-? ?braucht", ())
    pruefe("Rücklage 31.12.2023: HH 2025 = JA", abs(V["hh25_stand23"] - V["frei23"]) < 100)
    pruefe("Rücklage 31.12.2024: HH 2026 = JA 2024", abs(V["hh26_stand24"] - V["frei24"]) < 100)
    pruefe("HH 2027 „Stand 31.12.2025“ = Stand 31.12.2024 + Zuführung Ergebnis 2024 (HH 2026 S. 88)",
           abs(V["hh26_stand24"] + V["hh26_zuf24"] - R["rl"]["stand25"]) < 100)
    # Finanzmittelbestand Ist (Jahresabschlüsse, HH 2027) und Prognosen für Ende 2025
    V["fmb22"], = ext_wert("FMB Anfang 2023", J23, 85, r"Anfang des Haushaltsjahres 2023 beläuft sich auf ([\d.,]+) EUR")
    V["fmb23"], = ext_wert("FMB Ende 2023", J23, 86, r"Finanzmittelbestand am Ende des Jahres ([\d.,]+) EUR")
    V["fmb24"], = ext_wert("FMB Ende 2024", J24, 92, r"Finanzmittelbestand am Ende des Jahres ([\d.,]+) EUR")
    V["fmb25"] = R["fp"][30][2025]
    p25 = ext_wert("FMB-Prognose HH 2025", "HH2025_T1", 30, r"Finanzmittelbestand ([-\d.,]+) ([-\d.,]+) ([-\d.,]+) ([-\d.,]+)",
                   (1, 2, 3, 4))
    V["hh25_fmb"] = {2023: p25[0] * 1000, 2024: p25[1] * 1000, 2025: p25[2] * 1000, 2026: p25[3] * 1000}
    p26 = ext_wert("FMB-Prognose HH 2026", "HH2026_T1", 31, r"2026 Finanzmittelbestand ([-\d.,]+) ([-\d.,]+) ([-\d.,]+)",
                   (1, 2, 3))
    V["hh26_fmb"] = {2024: p26[0] * 1000, 2025: p26[1] * 1000, 2026: p26[2] * 1000}
    ew = ext_wert("Einwohner 2021–2027 (Verschuldungstabelle)", "HH2027_T1", 36,
                  r"Einwohner ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) EUR/EW", tuple(range(1, 8)))
    V["ew"] = dict(zip(range(2021, 2028), ew))
    return V


def genehmigung_2026():
    """Belege aus der Genehmigungsverfügung HH 2026 (Auftrag Koordinator/Christian 05.12.2026)."""
    G = {}
    G["fehl_mifi"], = ext_wert("LVwA: Fehlbeträge Ergebnisplanung 2027–2029", GEN, 2,
                               r"insgesamt auf rund ([\d,]+) Mio\. EUR belaufen")
    ext_wert("LVwA: Pflicht § 100 Abs. 3 spätestens 2028", GEN, 3,
             r"spätestens im Haushaltsjahr 2028 verpflichtend ist, gemäß § 100 Abs\. 3 KVG LSA ein "
             r"Haushaltskonsolidierungskonzept aufzustellen", ())
    ext_wert("LVwA: Personalbedarfsermittlung, Haushaltssperre", GEN, 3,
             r"Befürwortet wird daher die für das Haushaltsjahr vorgesehene Personalbedarfsermittlung\. Zudem wird auch die "
             r"Prüfung der Ausbringung einer Haushaltssperre durch den Landrat angeregt", ())
    ext_wert("LVwA: Grenze § 110 Abs. 3 im Jahr 2029", GEN, 3,
             r"im Haushaltsjahr 2029 nicht mehr in der Lage sein, innerhalb des mittelfristigen Finanzplanungszeitraumes "
             r"seinen bestehenden Zahlungsverpflichtungen ohne Überschreitung des Genehmigungsgrenze", ())
    ext_wert("LVwA: Pflicht § 100 Abs. 5 schon 2026", GEN, 4,
             r"Haushaltsjahr 2026 gemäß § 100 Abs\. 5 KVG LSA die Pflicht zur Erstellung eines Haushaltskonsolidierungskonzeptes", ())
    ext_wert("LVwA: Erwartung Konzept mit HH 2027", GEN, 4,
             r"Es wird jedoch erwartet, dass der Landkreis spätestens mit dem Beschluss über die Haushaltssatzung für das Jahr "
             r"2027 ein entsprechendes Konzept beschließt", ())
    ext_wert("LVwA: Absehen von Anordnung (§ 147)", GEN, 4,
             r"sehe ich von einer Anordnung im Rahmen meines Ermessens ab", ())
    ext_wert("LVwA: Ermessensgrund bessere Jahresabschlüsse", GEN, 3,
             r"Jahresabschlüsse bisher durchgehend bessere Ergebnisse aufzeigten, als in der Haushaltsplanung prognostiziert", ())
    return G


# ------------------------------------------------------------------ B5 (Nachtschicht): Plan-Ist je Produkt 2024/2025
VORJAHR_DB = {2025: (ROOT / "db" / "haushalt_2025.sqlite", "HH2025_T1"),
              2026: (ROOT / "db" / "haushalt_2026.sqlite", "HH2026_T1"),
              2027: (DB, DOK)}


def _produkt_z25(planjahr, jahr, art):
    pfad, dok = VORJAHR_DB[planjahr]
    con = sqlite3.connect(f"file:{pfad}?mode=ro", uri=True)
    rows = con.execute("select produkt_nr, betrag_eur, seite from wert where dokument_id=? and ebene='produkt' and "
                       "plan='Ergebnisplan' and zeile_nr=25 and jahr=? and art=?", (dok, jahr, art)).fetchall()
    ges = con.execute("select betrag_eur, seite from wert where dokument_id=? and ebene='gesamt' and plan='Ergebnisplan' "
                      "and zeile_nr=22 and jahr=? and art=?", (dok, jahr, art)).fetchone()
    con.close()
    return {p: (b, s) for p, b, s in rows}, ges, dok


def plan_ist_vorjahre(R):
    """Ansatz und Ist je Produkt (Ergebnisplan Z. 25) für 2024 und 2025 aus den Vergleichsspalten der Folgepläne.
    2024: Ansatz laut HH 2025 (Beschluss), Ist laut HH 2026 (Beschluss). 2025: Ansatz laut HH 2026 (Stand 1. Nachtrag 2025,
    Gesamtergebnis 11.501,8 TEUR), Ist laut HH 2027 (Vorlage)."""
    P = {}
    quellen = {2024: ((2025, "Ansatz"), (2026, "Ergebnis")), 2025: ((2026, "Ansatz"), (2027, "Ergebnis"))}
    for j, ((pa, aa), (pi, ai)) in quellen.items():
        A, ga, da = _produkt_z25(pa, j, aa)
        I, gi, di = _produkt_z25(pi, j, ai)
        gem = sorted(set(A) & set(I))
        rows = []
        for p in gem:
            a, i = A[p][0], I[p][0]
            d = i - a
            rows.append(dict(jahr=j, produkt_nr=p, bezeichnung=R["PM"].get(p, {}).get("bez", ""), ansatz=a, ist=i,
                             abweichung=d, relevant=relevant(d, a), dok_ansatz=da, seite_ansatz=A[p][1], dok_ist=di,
                             seite_ist=I[p][1]))
        bes = [r for r in rows if r["relevant"] and r["abweichung"] > 0]
        sch = [r for r in rows if r["relevant"] and r["abweichung"] < 0]
        P[j] = dict(rows=rows, n=len(gem), nur_a=sorted(set(A) - set(I)), nur_i=sorted(set(I) - set(A)),
                    summe=sum(r["abweichung"] for r in rows), bes=bes, sch=sch,
                    sum_bes=sum(r["abweichung"] for r in bes), sum_sch=sum(r["abweichung"] for r in sch),
                    ges_a=ga, ges_i=gi, dok_a=da, dok_i=di)
        pruefe(f"Plan-Ist {j}: Produkte je Quelle abgeglichen", len(gem) >= 145, f"{len(gem)} gemeinsam")
        pruefe(f"Plan-Ist {j}: Gesamtergebnis Ansatz/Ist vorhanden", ga and gi)
    P[2025]["ansatz_nt_ok"] = abs(P[2025]["ges_a"][0] - R["nachtrag25"]) < 1
    pruefe("Ansatz 2025 im HH 2026 = Nachtrag 2025 (11.501,8 TEUR)", P[2025]["ansatz_nt_ok"])
    pruefe("Ist 2025 im HH 2027 = Ergebnisrechnung 2025", abs(P[2025]["ges_i"][0] - R["erg"][2025]) < 1)
    b24 = {r["produkt_nr"] for r in P[2024]["bes"]}
    b25 = {r["produkt_nr"] for r in P[2025]["bes"]}
    s24 = {r["produkt_nr"] for r in P[2024]["sch"]}
    s25 = {r["produkt_nr"] for r in P[2025]["sch"]}
    P["beide_bes"], P["beide_sch"] = sorted(b24 & b25), sorted(s24 & s25)
    weit = {r["produkt_nr"]: r for r in R["weit_ung"]}
    P["weit_bes2"] = [p for p in weit if p in b24 and p in b25]
    P["weit_sch"] = [p for p in weit if p in s24 or p in s25]
    P["weit_bes1"] = [p for p in weit if p not in P["weit_sch"] and (p in b24) != (p in b25)]
    P["weit_rest"] = [p for p in weit if p not in P["weit_bes2"] + P["weit_sch"] + P["weit_bes1"]]
    pruefe("Plan-Ist: 26 Produkte vollständig und überschneidungsfrei eingeteilt",
           len(P["weit_bes2"]) + len(P["weit_sch"]) + len(P["weit_bes1"]) + len(P["weit_rest"]) == len(weit)
           and not set(P["weit_bes2"]) & set(P["weit_sch"]))
    P["weit_sum_bes2"] = sum(weit[p]["abstand_2027"] for p in P["weit_bes2"])
    P["weit_sum_bes1"] = sum(weit[p]["abstand_2027"] for p in P["weit_bes1"])
    return P


# ================================================================== Texte
KOPF = ("> **Thread T9** · erzeugt mit `python3 -I analysen/hauptbefunde/erzeuge_hauptbefunde.py` aus `db/haushalt.sqlite` "
        "(SHA-256 {sha}…). HH 2027, Planstand **Vorlage** (BV 062/2026, Kreistag 09.12.2026). Vorjahre (E-007, Nachtschicht "
        "03.12.2026): Vergleichsspalten aus HH 2025 (`HH2025_T1`, Beschluss) und HH 2026 (`HH2026_T1`, Beschluss), "
        "Jahresabschlüsse 2023/2024 (`REG_2023_JA_…`, `REG_2024_JA_…`).\n>\n"
        "> **Belege:** „S.“ = PDF-Seite in `HH2027_T1` (Haushaltsplan Teil I); andere Dokumente mit Kennung. "
        "**Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[E]** = Einstufung T5 · "
        "**[KI]** = Einschätzung der KI, keine Feststellung und keine politische Bewertung. Rechtsnormen nach "
        "`docs/06_RECHTSGRUNDLAGEN.md` (Abschnitt in Klammern).")


def faktencheck(L, punkte):
    """Abschnitt Faktencheck (Vorgabe Christian 03.12.2026): Aussage der Verwaltung wörtlich mit Seite (Textbeleg geprüft),
    Zahlen aus dem Plan, Bewertung bestätigt / teilweise / widersprüchlich / nicht belegt."""
    L.append("## Faktencheck\n")
    L.append("Aussagen der Verwaltung, wörtlich und gegen den Seitentext geprüft, neben den Planzahlen.\n")
    for i, (key, zahlen, stufe, begr) in enumerate(punkte, 1):
        dok, s, ausschnitt = TEXTBELEGE[key]
        L.append(f"**FC-{i}** · {S(s, dok)} · **{stufe}**\n")
        L.append(f"- *Aussage der Verwaltung:* „{ausschnitt}“ ({S(s, dok)}).")
        L.append(f"- *Zahlen:* {zahlen}")
        L.append(f"- *Bewertung:* **{stufe}**. {begr}\n")


def konsolidierungskonzept_text(R):
    fp = R["fp"]
    L = ["### Konsolidierungskonzept: Was die Kommunalaufsicht erwartet\n"]
    L.append("**Worum es geht.** Das Landesverwaltungsamt (LVwA) hat den Haushalt 2026 genehmigt und dabei festgehalten, was "
             "es vom Kreis beim Haushalt 2027 erwartet. Belege: Genehmigungsverfügung HH 2026, Az. 206.4.1, Januar 2026 "
             "(`LVwA_GEN_HH2026`, Datei `raw/pdf/2026_Genehmigung_LVwA-Verfuegung.pdf`), PDF-Seite.\n")
    L.append("**Kernaussage.** Das LVwA erwartet, dass der Kreis **spätestens mit dem Beschluss über den Haushalt 2027 ein "
             "Haushaltskonsolidierungskonzept beschließt** (LVwA S. 4). Die Pflicht dazu sieht es schon für 2026, weil der Kreis nach "
             "dem Finanzplan 2026 im Jahr 2029 die Genehmigungsgrenze für Liquiditätskredite überschreiten würde (§ 100 Abs. 5 "
             "KVG LSA, LVwA S. 3–4). Die Vorlage zum Haushalt 2027 enthält kein Konzept.\n")
    L.append("**Fakten**")
    L.append(f"- Die mittelfristige Ergebnisplanung 2027–2029 des Plans 2026 weist Fehlbeträge von rund {fz(R['gen']['fehl_mifi'])} "
             "Mio. EUR aus, die die Rücklagen nicht mehr decken (LVwA S. 2).")
    L.append("- Nach § 100 Abs. 3 KVG LSA (Ausgleich nicht erreicht) ist ein Konzept „spätestens im Haushaltsjahr 2028“ "
             "verpflichtend; nach § 100 Abs. 5 (Zahlungsfähigkeit nur über der Grenze des § 110 Abs. 3) besteht die Pflicht "
             "„bereits für das Haushaltsjahr 2026“ (LVwA S. 3–4).")
    L.append("- Das LVwA hat auf eine Beanstandung (§ 146) und eine Anordnung (§ 147 KVG LSA) im Ermessen verzichtet. Gründe: "
             "Ausgleich 2026 über Rücklagen, noch erheblicher Bestand an liquiden Mitteln, und die Jahresabschlüsse fielen "
             "„bisher durchgehend“ besser aus als geplant (LVwA S. 3–4; vgl. [A5](A5_TREFFSICHERHEIT.md)).")
    L.append("- Es befürwortet die geplante Personalbedarfsermittlung und regt an, eine Haushaltssperre durch den Landrat zu "
             "prüfen (LVwA S. 3).")
    L.append("- Die Unterlagen zum Haushalt 2027 enthalten den Begriff „Haushaltskonsolidierungskonzept“ nicht (Volltextsuche); "
             "Vorlage und Vorbericht nennen Konsolidierungsmaßnahmen als Ziel, ohne Maßnahme und Betrag (HH2027_VORLAGE S. 1; "
             "S. 92). Nach Kenntnis der Fraktion (05.12.2026) gibt es kein Konzept.\n")
    L.append("**Einordnung [R/E]**")
    L.append(f"- Nach dem neuen Finanzplan 2027 bleibt der Bedarf an Liquiditätskrediten bis 2030 knapp unter der Grenze des "
             f"§ 110 Abs. 3 (2030 Abstand {mio(R['fuenftel'][2030] + fp[30][2030])} Mio. EUR, [A2](A2_LIQUIDITAET.md)) [R]. Nach dem neuen "
             "Plan wäre der Auslöser des § 100 Abs. 5 also knapp nicht erreicht. Der Auslöser des § 100 Abs. 3 (Ausgleich nicht "
             "erreicht) besteht dagegen schon 2027, weil das Defizit die Rücklage übersteigt (Abschnitt 1) [E]. An der Erwartung "
             "des LVwA ändert das nichts.")
    L.append("- Beschließt der Kreistag den Haushalt 2027 ohne Konzept, erfüllt er die ausdrücklich formulierte Erwartung der "
             "Kommunalaufsicht nicht. Das LVwA hat die Möglichkeit einer Anordnung nach § 147 KVG LSA selbst benannt (LVwA S. 4) [E].\n")
    L.append("**Bewertung [KI]:** Ohne Konzept werden Auflagen oder eine Anordnung bei der Genehmigung 2027 wahrscheinlicher; die "
             "Gründe für die bisherige Nachsicht (hohe Liquidität, bessere Abschlüsse) tragen nur noch begrenzt, weil die Rücklage "
             "2027 nicht reicht. Für den Kreistag ist die Frage, wann und mit welchem Inhalt das Konzept kommt, die wichtigste "
             "offene Frage zu diesem Haushalt.\n")
    return L


def ruecklage_vorjahre_text(R):
    vj, rl = R["vj"], R["rl"]
    J23, J24 = "REG_2023_JA_Jahresabschluss", "REG_2024_JA_Jahresabschluss"
    L = ["**Rücklage über die Zeit** (frei verfügbarer Teil der Rücklage aus Überschüssen, „Sicherung des Haushaltsausgleichs "
         "künftiger Jahre“):\n"]
    L.append("| TEUR | Ist laut Jahresabschluss | Erwartung früherer Pläne | Belege |")
    L.append("|---|---:|---|---|")
    L.append(f"| 31.12.2022 | {teur(vj['frei22'])} | – | {J23} S. 23 |")
    L.append(f"| 31.12.2023 | {teur(vj['frei23'])} | – | {J23} S. 23; gleich in {J24} S. 26 und HH2025_T1 S. 83 |")
    L.append(f"| 31.12.2024 | {teur(vj['frei24'])} | – | {J24} S. 26; gleich in HH2026_T1 S. 88 |")
    L.append(f"| nach Zuführung Ergebnis 2024 | {teur(rl['stand25'])} | – | HH2027_T1 S. 92 („Stand 31.12.2025“) = "
             f"{teur(vj['hh26_stand24'])} + {teur(vj['hh26_zuf24'])} (HH2026_T1 S. 88) [R] |")
    L.append(f"| 31.12.2025 (voraussichtlich) | – | HH 2025: {teur(vj['hh25_erw25'])} · HH 2026: {teur(vj['hh26_erw25'])} | "
             "HH2025_T1 S. 83; HH2026_T1 S. 88 |")
    L.append(f"| 31.12.2026 (voraussichtlich) | – | HH 2025 und HH 2026: „vollständig aufgebraucht“ · HH 2027: "
             f"{teur(rl['stand26'])} | HH2025_T1 S. 83; HH2026_T1 S. 88; S. 92 |")
    L.append("")
    L.append(f"- **Kernbefund:** Der frei verfügbare Teil der Rücklage lag von Ende 2022 bis Ende 2024 stabil bei rund 31 bis "
             f"33 Mio. EUR. Die Pläne 2025 und 2026 erwarteten, dass er 2026 aufgebraucht ist; tatsächlich erwartet der Plan 2027 "
             f"zum 31.12.2026 noch {mio(rl['stand26'])} Mio. EUR. [KI] Hauptgrund dürften die Jahresergebnisse sein, die besser "
             "ausfielen als geplant (A5).")
    L.append(f"- **Bilanzwert und verfügbarer Teil:** In der Bilanz steht die Rücklage aus Überschüssen Ende 2024 mit "
             f"{teur(vj['bilanz24'])} TEUR. Davon stehen laut Jahresabschluss nur {teur(vj['frei24'])} TEUR für den "
             f"Haushaltsausgleich zur Verfügung; der Rest ist Gegenposten zur Finanzierung von Anlagevermögen ({J24} S. 26). "
             "Für den Ausgleich zählt nur der verfügbare Teil.")
    L.append("- **Gleiche Stichtage, verschiedene Bezeichnungen:** Der Plan 2027 nennt als „Stand 31.12.2025“ "
             f"{teur(rl['stand25'])} TEUR (S. 92). Das ist der Stand Ende 2024 zuzüglich der Zuführung aus dem Ergebnis 2024, also "
             "noch ohne das Ergebnis 2025 [R]. Die Zuführung aus 2025 folgt in der nächsten Zeile der Rechnung auf S. 92.\n")
    return L


def a1(R, sha):
    rl = R["rl"]
    e = R["erg"]
    L = []
    L.append("# A1 – Defizit 2027 und Haushaltsausgleich\n")
    L.append(KOPF.format(sha=sha) + "\n")
    L.append("## Kernaussage\n")
    L.append(f"Der Haushalt 2027 ist **nach Plan nicht ausgeglichen**. Dem Defizit von **{mio(-e[2027])} Mio. EUR** steht eine "
             f"Rücklage von voraussichtlich **{mio(rl['stand26'])} Mio. EUR** gegenüber; es fehlen **{mio(R['luecke_ohne'])} Mio. EUR** "
             f"[R], mit der von der Verwaltung erhofften Verbesserung 2026 noch rund {mio(R['luecke_mit'])} Mio. EUR [R] (S. 92). "
             f"Ab 2028 gibt es keine Rücklage mehr: Die Fehlbeträge 2028–2030 von zusammen {mio(-R['fehl_28_30'])} Mio. EUR [R] "
             f"sind ungedeckt und zehren das Eigenkapital nach einfacher Fortschreibung bis {R['ek_negativ_ab']} auf [R]. "
             "Ein Haushaltskonsolidierungskonzept enthält die Vorlage nicht, obwohl die Kommunalaufsicht es spätestens mit dem "
             "Beschluss über diesen Haushalt erwartet (Genehmigung HH 2026, LVwA S. 4; Abschnitt 3).\n")

    L.append("## 1 Zahlen\n")
    L.append("| Mio. EUR | 2025 Ist | 2026 | **2027** | 2028 | 2029 | 2030 | Beleg |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---|")
    L.append("| Ordentliche Erträge | " + " | ".join(("**%s**" if j == 2027 else "%s") % mio(R["ertr"][j]) for j in JAHRE)
             + f" | S. {R['s_erg']} |")
    L.append("| Ordentliche Aufwendungen | " + " | ".join(("**%s**" if j == 2027 else "%s") % mio(R["aufw"][j]) for j in JAHRE)
             + f" | S. {R['s_erg']} |")
    L.append("| **Jahresergebnis** | " + " | ".join(("**%s**" if j == 2027 else "%s") % mio(e[j]) for j in JAHRE)
             + f" | S. {R['s_erg']} |")
    L.append("")
    L.append("**Rücklage aus Überschüssen** (S. 92):\n")
    L.append("| TEUR | Betrag |")
    L.append("|---|---:|")
    L.append(f"| Stand 31.12.2025 | {teur(rl['stand25'])} |")
    L.append(f"| + Zuführung Ergebnis 2025 | {teur(rl['zuf25'], True)} |")
    L.append(f"| − Haushaltsreste Ergebnishaushalt 2025 | {teur(rl['reste25'])} |")
    L.append(f"| − Ausgleich Ergebnisplan 2026 | {teur(rl['ausgl26'])} |")
    L.append(f"| **= voraussichtlicher Stand 31.12.2026** | **{teur(rl['stand26'])}** |")
    L.append(f"| Defizit 2027 (S. {R['s_erg']}) | {teur(e[2027])} |")
    L.append(f"| **Ungedeckt** [R] | **{teur(-R['luecke_ohne'])}** |")
    L.append(f"| Ungedeckt, wenn 2026 wie erhofft ca. 10 Mio. EUR besser abschließt (ca. 30 Mio. EUR Rücklage) [R] | "
             f"{teur(-R['luecke_mit'])} |")
    L.append("")
    L.append(f"- Die Verwaltung: Der Ausgleich „wäre … zunächst nicht vollständig gesichert“ (S. 26). Ziel sei, den Haushalt "
             "„durch Konsolidierungsmaßnahmen, einer sparsamen Bewirtschaftung der Haushaltsmittel und der noch vorhandenen "
             "ordentlichen Rücklage“ im Jahresergebnis auszugleichen (S. 92). Beträge für die Konsolidierungsmaßnahmen nennt "
             "der Plan nicht.")
    L.append(f"- 2027 ist keine allgemeine Deckungsreserve veranschlagt (S. 92).")
    L.append("- Für die Folgejahre schreibt die Verwaltung: Der Haushaltsausgleich (mit Inanspruchnahme Rücklage) ist „ab dem "
             "HHJ 2028 nicht mehr gegeben“ (S. 94).")
    L.append(f"- Vom Entwurf zur Vorlage stieg das Defizit von {teur(-R['entwurf']['alt'])} auf {teur(-R['entwurf']['neu'])} TEUR "
             f"({teur(R['entwurf']['diff'], True)} TEUR), vor allem durch die Kreisumlage ({teur(R['entwurf_ku'], True)} TEUR nach "
             f"den vorläufigen Steuerkraftzahlen) (HH2027_ANL2 S. {R['entwurf']['seite']}).")
    ew = R["vj"]["ew"]
    L.append(f"- **Je Einwohner** [R]: Das Defizit 2027 entspricht {fz(-e[2027] / ew[2027], 0)} EUR je Einwohner "
             f"({fz(ew[2027], 0)} Einwohner laut Plan, S. 36); der Überschuss 2025 lag bei {fz(e[2025] / ew[2025], 0)} EUR je "
             "Einwohner. Reihe 2019–2027 mit Zuschussbedarf und Kreisumlage je Einwohner: [A5](A5_TREFFSICHERHEIT.md), Abschnitt 4.")
    L.append("")
    L += ruecklage_vorjahre_text(R)

    L.append("## 2 Treiber\n")
    L.append(f"**Wer das Defizit trägt (2027):** Die Teilhaushalte 01–09 brauchen zusammen {mio(-R['th_bedarf'])} Mio. EUR "
             f"Zuschuss; die allgemeinen Deckungsmittel (Teilhaushalt 10: Kreisumlage, Schlüsselzuweisungen u. a.) bringen "
             f"{mio(R['th_deckung'])} Mio. EUR [R]. Größte Zuschussbedarfe:")
    top = sorted([x for x in R["th"] if x[0] != "10"], key=lambda x: x[2])[:3]
    L.append(", ".join(f"{x[0]} {R['thbez'].get(x[0], '')} {mio(-x[2])} Mio. EUR (S. {x[3]})" for x in top) + ".\n")
    thj = R["thj"]
    L.append(f"**Vom Überschuss 2025 zum Defizit 2027** (Jahresergebnis von {mio(e[2025])} auf {mio(e[2027])} Mio. EUR, "
             f"{mio(e[2027] - e[2025], True)} Mio. EUR) nach Teilhaushalten [R]:\n")
    L.append("| Teilhaushalt, Mio. EUR (Ergebnis Z. 25) | Ist 2025 | 2027 | Δ 2025 zu 2027 | 2030 | Δ 2027 zu 2030 | Beleg |")
    L.append("|---|---:|---:|---:|---:|---:|---|")
    ths = {x[0]: x[3] for x in R["th"]}
    for kz in sorted(thj, key=lambda k: thj[k][2027] - thj[k][2025]):
        v = thj[kz]
        L.append(f"| {kz} {R['thbez'].get(kz, '')[:45]} | {mio(v[2025])} | {mio(v[2027])} | {mio(v[2027] - v[2025], True)} | "
                 f"{mio(v[2030])} | {mio(v[2030] - v[2027], True)} | S. {ths.get(kz)} |")
    L.append(f"| **Jahresergebnis** | **{mio(e[2025])}** | **{mio(e[2027])}** | **{mio(e[2027] - e[2025], True)}** | "
             f"**{mio(e[2030])}** | **{mio(e[2030] - e[2027], True)}** | S. {R['s_erg']} |")
    L.append("\nΔ: + = Verbesserung für den Kreishaushalt.\n")
    d10 = thj["10"][2027] - thj["10"][2025]
    rest = (e[2027] - e[2025]) - d10
    L.append(f"- **Rund die Hälfte ({mio(d10, True)} Mio. EUR) entsteht bei den allgemeinen Deckungsmitteln** (Teilhaushalt 10): "
             f"Die Kreisumlage fällt von {mio(R['ku'][2025])} auf {mio(R['ku'][2027])} Mio. EUR ({mio(R['wirk_ku'], True)}), "
             f"die Schlüsselzuweisungen des Landes steigen von {mio(R['sz'][2025])} auf {mio(R['sz'][2027])} Mio. EUR "
             f"({mio(R['wirk_sz'], True)}) (S. 765) [R]. Die Verwaltung führt die Schwankung auf die Steuerentwicklung der Stadt Leuna zurück (HH2027_ANL3 S. 4; Vertiefung T7).")
    L.append(f"- **Die andere Hälfte ({mio(rest, True)} Mio. EUR) ist höherer Zuschussbedarf der Fachbereiche** [R], vor allem "
             "Jugend, Interner Service (dort u. a. IT und Personalmanagement), Schulen und Soziales.\n")
    z = R["zeilen_27_30"]
    L.append(f"**Nach 2027 wächst das Defizit weiter** auf {mio(e[2030])} Mio. EUR (2030). Die Aufwendungen steigen von 2027 bis 2030 um "
             f"{mio(R['aufw'][2030] - R['aufw'][2027], True)}, die Erträge um {mio(R['ertr'][2030] - R['ertr'][2027], True)} Mio. "
             f"EUR (S. {R['s_erg']}). Größte Treiber nach Planzeilen [R]: Transferaufwendungen {mio(z[13], True)}, Abschreibungen "
             f"{mio(z[16], True)} (Folge der Investitionen, A2), Personal {mio(z[10], True)} Mio. EUR Ergebniswirkung; "
             f"nach Teilhaushalten vor allem Jugend ({mio(thj['07'][2030] - thj['07'][2027], True)} Mio. EUR).\n")

    L.append("## 3 Rechtsrahmen (kurz)\n")
    L.append(f"- **Ausgleich** (§ 98 Abs. 3 Nr. 1 KVG LSA, 06 A.1): Der Ergebnishaushalt gilt als ausgeglichen, wenn ein "
             f"Fehlbetrag durch Rücklagen aus Überschüssen gedeckt werden kann. Nach Plan ist das 2027 nicht der Fall "
             f"({mio(rl['stand26'])} < {mio(-e[2027])} Mio. EUR) [R], ab 2028 ohne Rücklage ebenfalls nicht. Zum Finanzhaushalt "
             "(§ 98 Abs. 3 Nr. 2) siehe A2.")
    L.append("- **Konsolidierungskonzept** (§ 100 Abs. 3 KVG LSA, 06 A.4): Wird der Ausgleich nicht erreicht, ist ein "
             "Haushaltskonsolidierungskonzept aufzustellen; Ausgleich spätestens im fünften Jahr nach dem mittelfristigen "
             "Planungszeitraum, Maßnahmen grundsätzlich verbindlich (Abs. 6). Ein Konzept ist auch bei Überschuldung aufzustellen (Abs. 4).")
    L.append("- **Unterlagen:** Der Begriff „Haushaltskonsolidierungskonzept“ kommt in keinem erfassten Dokument der BV 062/2026 "
             "vor (Volltextsuche `seite`). Die Vorlage nennt „Haushaltskonsolidierungsmaßnahmen“ als Ziel, ohne Beträge "
             "(HH2027_VORLAGE S. 1).")
    L.append("- **Nachtragsgrenze:** Erst wenn sich der Fehlbetrag um mehr als 5,0 Mio. EUR erhöht, gilt das als erheblich "
             "und erfordert eine Nachtragssatzung (§ 6 Nr. 3 der Satzung, S. 10; § 103 Abs. 2 Nr. 1 KVG LSA, 06 A.6).\n")
    L += konsolidierungskonzept_text(R)

    L.append("## 4 Was fehlt – Größenordnungen\n")
    L.append("Rechengrößen zur Einordnung, keine Empfehlung:\n")
    L.append(f"- **Lücke 2027:** {mio(R['luecke_ohne'])} Mio. EUR ohne, rund {mio(R['luecke_mit'])} Mio. EUR mit der erhofften "
             f"Verbesserung 2026 [R]. Anders gesagt: 2026 müsste um mindestens {mio(R['noetige_verbesserung_2026'])} Mio. EUR "
             f"besser abschließen als geplant, damit die Rücklage 2027 reicht [R].")
    L.append(f"- **Lücke 2028–2030:** {mio(-R['fehl_28_30'])} Mio. EUR, im Mittel {mio(-R['fehl_28_30'] / 3)} Mio. EUR je Jahr [R].")
    L.append(f"- **Kreisumlage:** Ein Hebesatzpunkt auf alle Umlagegrundlagen 2027 ({mio(R['umlagegrundlagen_2027'])} Mio. EUR, "
             f"HH2027_ANL3 S. 3) entspricht rund {mio(R['hebesatzpunkt'])} Mio. EUR [R]; die Lücke 2027 entspräche etwa "
             f"{fz(R['punkte_fuer_luecke'])} Punkten [R]. Rückwirkungen über den Finanzausgleich sind dabei nicht berücksichtigt "
             f"(dazu T7). Die Hebesätze sind seit 2011 unverändert (HH2027_ANL3 S. 2); eine Erhöhung ist nur zulässig, wenn "
             "die anderen Möglichkeiten zum Ausgleich angemessen ausgeschöpft sind (§ 99 Abs. 3 KVG LSA, 06 A.2).")
    L.append(f"- **Freiwillige Leistungen:** Die {R['freiwillig_n']} als freiwillig eingestuften Produkte brauchen 2027 zusammen "
             f"{mio(-R['freiwillig_eur'])} Mio. EUR Zuschuss [E, R]. Alle {R['gestaltbar_n']} Produkte mit gestaltbarem Anteil "
             f"(freiwillig oder Umfang gestaltbar) zusammen {mio(-R['gestaltbar_eur'])} Mio. EUR [E, R] – das ist der Zuschuss "
             "dieser Produkte, nicht der einsparbare Betrag (Vertiefung T5).")
    ek = R["ek"]
    L.append(f"- **Eigenkapital:** {mio(R['ek25'])} Mio. EUR Ende 2025 (S. 22). Mit den geplanten Jahresergebnissen fortgeschrieben "
             f"[R]: 2027 {mio(ek[2027])}, 2028 {mio(ek[2028])}, 2029 {mio(ek[2029])}, 2030 **{mio(ek[2030])} Mio. EUR**. "
             f"Die Fehlbeträge 2026–2030 ({mio(-R['fehl_26_30'])} Mio. EUR) übersteigen das Eigenkapital. Das ist eine einfache "
             "Fortschreibung ohne andere Eigenkapitalbewegungen; eine Bilanzplanung enthält der Plan nicht. Überschuldung ist "
             "unzulässig (§ 98 Abs. 5 KVG LSA, 06 A.1).\n")

    faktencheck(L, [
        ("konsolidierungsmassnahmen",
         f"Defizit 2027 {teur(-e[2027])} TEUR (S. {R['s_erg']}), Rücklage voraussichtlich {teur(rl['stand26'])} TEUR zum "
         f"31.12.2026 (S. 92), ungedeckt {teur(R['luecke_ohne'])} TEUR [R]. Beträge für Konsolidierungsmaßnahmen nennt der Plan nicht.",
         "nicht belegt", "Das Ziel ist genannt, aber nicht mit Maßnahmen und Beträgen hinterlegt."),
        ("ruecklage_30mio",
         f"Rücklage {teur(rl['stand26'])} TEUR plus erhoffte Verbesserung ca. 10.000,0 TEUR ergibt rund 30 Mio. EUR [R]; "
         f"gegenüber dem Defizit von {teur(-e[2027])} TEUR fehlen dann noch rund {teur(R['luecke_mit'])} TEUR [R].",
         "teilweise", "Die Rechnung stimmt, die Verbesserung 2026 ist aber eine Erwartung, und auch mit ihr bleibt eine Lücke."),
        ("ausgleich_ab_2028",
         f"Fehlbeträge 2028–2030 zusammen {teur(-(e[2028] + e[2029] + e[2030]))} TEUR (S. {R['s_erg']}) [R]; nach Plan ist die "
         "Rücklage mit dem Ausgleich 2027 aufgebraucht.",
         "bestätigt", "Für 2028 ff. deckt keine Rücklage die Fehlbeträge; für 2027 siehe FC-2."),
    ])
    vj = R["vj"]
    L.append("**FC-4** · HH2025_T1 S. 83 und HH2026_T1 S. 88 (Vorjahrespläne) · **nicht eingetreten**\n")
    L.append("- *Aussage der Verwaltung:* „Die Rücklagemittel werden gemäß der vorliegenden Planung im HHJ 2026 vollständig "
             "aufgebraucht.“ (gleichlautend HH2025_T1 S. 83 und HH2026_T1 S. 88).")
    L.append(f"- *Zahlen:* Erwarteter Stand 31.12.2025 laut HH 2025 {teur(vj['hh25_erw25'])} TEUR, laut HH 2026 "
             f"{teur(vj['hh26_erw25'])} TEUR; der Plan 2027 erwartet zum 31.12.2026 noch {teur(rl['stand26'])} TEUR (S. 92).")
    L.append("- *Bewertung:* **nicht eingetreten.** Zwei Pläne in Folge erwarteten das Ende der Rücklage 2026; sie bleibt nach "
             "heutiger Erwartung, weil die Jahre 2024 und 2025 deutlich besser abschlossen als geplant (A5). Dieselbe Aussage "
             "trifft der Plan 2027 jetzt für 2027/2028.\n")

    L.append("## 5 Einschätzung [KI]\n")
    L.append(f"1. **2027 ist knapp, ab 2028 strukturell.** Der Ausgleich 2027 hängt an einem besseren Abschluss 2026. Dass das "
             f"möglich ist, zeigt 2025: Das Ist lag {mio(e[2025] - R['nachtrag25'], True)} Mio. EUR über dem Nachtragsplan (S. 19, "
             "A3). Danach ist die Rücklage aber verbraucht, und jedes Jahr fehlen 40 bis 48 Mio. EUR.")
    L.append("2. **Die Lücke ist zu groß für Einzelmaßnahmen.** Selbst der vollständige Verzicht auf alle freiwilligen Leistungen "
             "deckte nicht einmal die Lücke 2027. Nennenswert wirken nur Kreisumlage, Finanzausgleich des Landes und die "
             "Standards in den großen Pflichtbereichen (Jugend, Soziales, Schule). Die Verwaltung selbst verweist auf eine "
             "„auskömmliche Finanzausstattung durch das Land“ (S. 92).")
    L.append("3. **Ohne Konsolidierungskonzept fehlt der Weg zum Ausgleich.** Die Kommunalaufsicht sieht die Pflicht schon für "
             "2026 und erwartet das Konzept spätestens mit dem Beschluss 2027 (LVwA_GEN_HH2026 S. 3–4, Abschnitt 3). Das "
             "bestätigt die frühere Einstufung von Thread R (Pflicht 2027, spätestens 2028) und geht darüber hinaus.")
    L.append("4. **Unklar in den Unterlagen:** die aktuelle Prognose für das Ergebnis 2026, Inhalt und Betrag der "
             "„Konsolidierungsmaßnahmen“ (S. 92) sowie die Rücklagenangabe der Vorlage („gemäß Jahresabschluss 2025 19,6 Mio. "
             f"EUR“, HH2027_VORLAGE S. 1) gegenüber {teur(rl['stand25'])} TEUR zum 31.12.2025 und {teur(rl['stand26'])} TEUR "
             "voraussichtlich zum 31.12.2026 (S. 92).\n")

    L.append("## Verknüpfungen\n")
    L.append("- Liquidität und Kredite: [A2](A2_LIQUIDITAET.md) · Planungsgenauigkeit: [A3](A3_ANSAETZE_VS_IST.md)")
    L.append("- Kreisumlage, FAG, Leuna: `analysen/leuna_kreisumlage/` (T7) · Jugendhilfe: `analysen/jugendhilfe/` (T3) · "
             "Personal: `analysen/personal/` (T4) · gestaltbare Leistungen: `analysen/aufgabenart/` (T5)")
    L.append("- Gesamtbericht: `analysen/gesamtbericht/BERICHT_HH2027.md` (T8), „Auf einen Blick“ Nr. 1, 2 und 4")
    return "\n".join(L) + "\n"


def a2(R, sha):
    fp = R["fp"]
    L = []
    L.append("# A2 – Liquidität: Finanzmittelbestand ab 2028 negativ\n")
    L.append(KOPF.format(sha=sha) + "\n")
    c26, c27 = R["c26"], R["c27"]
    anteil = c26["lfd"] / c26["aend"]
    L.append("## Kernaussage\n")
    L.append(f"Das Geld geht in der **laufenden Verwaltung** verloren, nicht bei den Investitionen. Von {mio(fp[30][2025])} Mio. EUR "
             f"Ende 2025 fällt der Finanzmittelbestand bis 2030 auf **{mio(fp[30][2030])} Mio. EUR** (S. {R['s_bestand']}). "
             f"Von diesem Rückgang um {mio(-c26['aend'])} Mio. EUR stammen {mio(-c26['lfd'])} Mio. EUR ({proz(anteil, 0)}) aus "
             f"Defiziten der laufenden Verwaltungstätigkeit [R]. Ab 2028 braucht der Kreis **Liquiditätskredite, um laufende "
             f"Ausgaben zu bezahlen**. Die frei verfügbare Liquidität ist kleiner als der Bestand: 2025 waren rund 80 % gebunden (S. 35).\n")

    L.append(f"## 1 Zahlen (Finanzplan S. {R['s_fp']}, Bestand S. {R['s_bestand']})\n")
    L.append("| Mio. EUR | 2025 Ist | 2026 | **2027** | 2028 | 2029 | 2030 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for z, name in ((16, "Saldo laufende Verwaltungstätigkeit"), (23, "Saldo Investitionstätigkeit"),
                    (25, "Kreditaufnahme"), (26, "Tilgung"), (28, "Änderung Finanzmittelbestand"),
                    (30, "**Finanzmittelbestand Jahresende**")):
        L.append(f"| Z. {z} {name} | " + " | ".join(("**%s**" if j == 2027 else "%s") % mio(fp[z][j]) for j in JAHRE) + " |")
    L.append("")

    vj = R["vj"]
    L.append("**Entwicklung bis 2025 und frühere Prognosen** (Mio. EUR, Bestand zum Jahresende):\n")
    L.append("| | 2022 | 2023 | 2024 | 2025 |")
    L.append("|---|---:|---:|---:|---:|")
    L.append(f"| Ist | {mio(vj['fmb22'])} | {mio(vj['fmb23'])} | {mio(vj['fmb24'])} | {mio(vj['fmb25'])} |")
    L.append(f"| Prognose HH 2025 (Beschluss) | – | {mio(vj['hh25_fmb'][2023])} | {mio(vj['hh25_fmb'][2024])} | "
             f"{mio(vj['hh25_fmb'][2025])} |")
    L.append(f"| Prognose HH 2026 (Beschluss) | – | – | {mio(vj['hh26_fmb'][2024])} | {mio(vj['hh26_fmb'][2025])} |")
    L.append("")
    L.append("Belege: Ist 2022 REG_2023_JA_Jahresabschluss S. 85 (Anfangsbestand 2023), Ist 2023 ebd. S. 86, Ist 2024 "
             f"REG_2024_JA_Jahresabschluss S. 92, Ist 2025 S. {R['s_bestand']}; Prognosen HH2025_T1 S. 30, HH2026_T1 S. 31. Die "
             "Spalten der Vorjahre in den Plänen sind teils vorläufig.\n")
    L.append(f"- Der Bestand hat sich von Ende 2022 bis Ende 2025 mehr als verdoppelt ({mio(vj['fmb22'])} auf "
             f"{mio(vj['fmb25'])} Mio. EUR). Für Ende 2025 erwarteten die Pläne 2025 und 2026 {mio(vj['hh25_fmb'][2025])} und "
             f"{mio(vj['hh26_fmb'][2025])} Mio. EUR; das Ist lag {mio(vj['fmb25'] - vj['hh26_fmb'][2025])} Mio. EUR über der "
             "jüngeren Prognose [R]. Die Prognosen der Pläne 2022 bis 2027 im Vergleich: [A5](A5_TREFFSICHERHEIT.md), Abschnitt 2.")
    L.append(f"- **Zwei Quellen, zwei Werte:** Für Ende 2023 nennt der Plan 2025 {mio(vj['hh25_fmb'][2023])} Mio. EUR, der "
             f"Jahresabschluss {mio(vj['fmb23'])} Mio. EUR. Die Abweichung erklären die Unterlagen nicht (Frage an die Kämmerei, A5).")
    L.append("- [KI] Dass die Prognosen bisher zu pessimistisch waren, liegt vor allem an nicht abgeflossenen Investitionsmitteln "
             "(A4) und besseren Jahresergebnissen (A5). Beides verschiebt Auszahlungen in spätere Jahre; der gebundene Teil des "
             "Bestands (rund 80 % Ende 2025) wird noch fällig. Der Rückgang ab 2026 ist deshalb wahrscheinlich, sein Tempo aber "
             "unsicher.\n")

    L.append("## 2 Treiber\n")
    L.append(f"**Zerlegung 2026–2030** [R]: Der Bestand sinkt von {mio(fp[30][2025])} auf {mio(fp[30][2030])} Mio. EUR, also um {mio(c26['aend'], True)} Mio. EUR:\n")
    L.append("| Mio. EUR, Summe 2026–2030 | Betrag | Anteil |")
    L.append("|---|---:|---:|")
    for k, n in (("lfd", "laufende Verwaltungstätigkeit"), ("inv", "Investitionstätigkeit"),
                 ("fin", "Finanzierungstätigkeit (Kredite − Tilgung)")):
        L.append(f"| {n} | {mio(c26[k], True)} | " + (proz(c26[k] / c26['aend'], 0) if c26[k] < 0 else "entlastet") + " |")
    L.append(f"| **Änderung Finanzmittelbestand** | **{mio(c26['aend'], True)}** | 100 % |")
    L.append("")
    eigen = c27["inv"] + c27["fin"]
    L.append(f"- **Investitionen 2027–2030:** Auszahlungen {mio(c27['inv_aus'])}, Einzahlungen (v. a. Fördermittel) "
             f"{mio(c27['inv_ein'])}, Kreditaufnahme {mio(c27['kredit'])}, Tilgung {mio(c27['tilg'])} Mio. EUR (S. {R['s_fp']}). "
             f"Netto belasten Investitionen und Kredite zusammen den Bestand nur um {mio(-eigen)} Mio. EUR [R].")
    L.append(f"- **Laufende Verwaltung 2027–2030:** {mio(c27['lfd'], True)} Mio. EUR [R]. Der Saldo folgt dem Defizit im "
             f"Ergebnisplan (A1); er ist weniger negativ als das Jahresergebnis, weil Abschreibungen nicht zahlungswirksam sind.")
    L.append(f"- **Folgekosten:** Zinsauszahlungen steigen von {mio(fp[14][2026])} Mio. EUR (2026) auf {mio(fp[14][2030])} Mio. EUR (2030) "
             f"(Z. 14, S. {R['s_fp']}); Abschreibungen steigen von 2027 bis 2030 um {mio(R['zeilen_27_30'][16] * -1)} Mio. EUR (A1).\n")

    L.append("## 3 Kredite und Grenzen\n")
    L.append("| Mio. EUR | 2027 | 2028 | 2029 | 2030 |")
    L.append("|---|---:|---:|---:|---:|")
    L.append("| Bedarf Liquiditätskredit zum Jahresende (= negativer Bestand) [R] | " +
             " | ".join(mio(max(0.0, -fp[30][j])) for j in (2027, 2028, 2029, 2030)) + " |")
    L.append("| Genehmigungsgrenze: ein Fünftel der lfd. Einzahlungen (§ 110 Abs. 3) [R] | " +
             " | ".join(mio(R['fuenftel'][j]) for j in (2027, 2028, 2029, 2030)) + " |")
    L.append("| Abstand zur Grenze [R] | " +
             " | ".join(mio(R['fuenftel'][j] - max(0.0, -fp[30][j])) for j in (2027, 2028, 2029, 2030)) + " |")
    L.append("")
    L.append(f"- **Satzung 2027:** Höchstbetrag der Liquiditätskredite 20,0 Mio. EUR (§ 4, S. 9). Zu Beginn 2027 bestehen keine "
             "Liquiditätskredite (S. 768). Nach Plan wird 2027 noch keiner gebraucht. 2028 läge der Bedarf zum Jahresende "
             f"mit {mio(-fp[30][2028])} Mio. EUR unter diesem Betrag, 2029 mit {mio(-fp[30][2029])} Mio. EUR bei rund dem Doppelten [R]. "
             "Der Höchstbetrag wird jährlich in der Satzung festgesetzt.")
    L.append(f"- **Grenze § 110 Abs. 3 KVG LSA** (06 A.7): Bis 2030 bleibt der Bedarf zum Jahresende unter einem Fünftel der "
             f"laufenden Einzahlungen; 2030 beträgt der Abstand nur noch {mio(R['fuenftel'][2030] + fp[30][2030])} Mio. EUR [R]. "
             "Wird die Zahlungsfähigkeit nur durch Überschreiten dieser Grenze gesichert, ist ein Konsolidierungskonzept "
             "aufzustellen (§ 100 Abs. 5, 06 A.4).")
    L.append(f"- **Investitionskredite:** {mio(R['schulden_inv_2027'])} Mio. EUR zu Beginn 2027 (S. 768), planmäßig "
             f"{mio(R['schulden_inv_2030'])} Mio. EUR 2030 (S. 94). Mit dem Fehlbestand 2030 zusammen rund "
             f"{mio(R['schulden_2030_gesamt'])} Mio. EUR Kredite [R].")
    L.append(f"- **Ausgleich Finanzhaushalt** (§ 98 Abs. 3 Satz 2 Nr. 2 KVG LSA, in Kraft erst ab 01.01.2028, 06 A.1 und 5.1): "
             "Der Saldo der laufenden Verwaltungstätigkeit soll mindestens die planmäßige Tilgung von Investitionskrediten decken; "
             "die Regel gilt als erfüllt, wenn der Fehlbetrag durch Liquiditätsreserven gedeckt werden kann. **Für 2027 ist sie "
             "noch keine Ausgleichsvoraussetzung.** Rein rechnerisch 2027: Saldo "
             f"{mio(fp[16][2027])} Mio. EUR gegen {teur(R['tilg_kredit_27'])} TEUR Tilgung von Investitionskrediten (S. 37; "
             f"Z. 26 mit {teur(fp[26][2027])} TEUR enthält zusätzlich {teur(R['tilg_efa_27'])} TEUR Ausleihungen an die EFA, "
             f"HH2027_ANL2 S. {R['tilg_efa_s']}) [R]. **Ab 2028 gilt die Regel und ist nach Plan verfehlt:** Der Saldo bleibt "
             f"negativ ({mio(fp[16][2028])} Mio. EUR), und der Finanzmittelbestand ist ab Ende 2028 negativ, Liquiditätsreserven "
             "zur Deckung fehlen (S. 121/122; Einstufung R, 06 5.1).")
    L.append("- Die Verwaltung: Ab 2028/2029 seien Liquiditätskredite nötig (S. 35, S. 92); der Schuldendienst könne „nicht mehr aus "
             "eigenen Mitteln erbracht werden“ und müsse „über Kassenkredite finanziert werden“ (S. 94).\n")

    L.append("## 4 Was der Plan nicht zeigt\n")
    L.append(f"- **Gebundene Mittel:** Vom Zahlungsmittelbestand 31.12.2025 ({teur(fp[30][2025])} TEUR) sind „ca. 80 v. H. gebundene "
             f"Mittel“ (S. 35). Frei verfügbar waren damit rund {mio(R['frei_2025'])} Mio. EUR [R].")
    L.append("- **Übertragene Ermächtigungen:** Aus 2025 wurden investive Ermächtigungen von 51.286,6 TEUR nach 2026 übertragen "
             "(S. 20), dazu Haushaltsreste im Ergebnishaushalt von 5.657,4 TEUR (S. 92). Die Spalte 2026 des Finanzplans enthält "
             "Ansätze; ob die Übertragungen in der Bestandsentwicklung (S. 122) berücksichtigt sind, geht aus dem Plan nicht hervor.")
    L.append("- **Unterjährig:** Die Tabelle zeigt Jahresendstände. Der Liquiditätsbedarf im Jahresverlauf kann höher sein.")
    L.append(f"- **Spalte 2025:** Kreditaufnahme {mio(fp[25][2025])} und Tilgung {mio(fp[26][2025])} Mio. EUR (S. {R['s_fp']}) enthalten "
             "laut Zeilentext auch sonstige Ein- und Auszahlungen aus Finanzierungstätigkeit; aufgenommen wurde 2025 laut "
             "Vorbericht ein Kommunalkredit von 2.000,0 TEUR (S. 20). Die Spalte 2025 ist deshalb für Kredite nicht vergleichbar.\n")

    faktencheck(L, [
        ("liquiditaet_2025",
         f"Zahlungsmittelbestand 31.12.2025 {teur(fp[30][2025])} TEUR (S. 35, S. 122); Verbindlichkeiten aus "
         "Liquiditätskrediten 0 EUR (S. 768).",
         "bestätigt", "Für 2025 decken die Zahlen die Aussage."),
        ("kassenkredite_2028",
         f"Finanzmittelbestand Ende 2027 {teur(fp[30][2027])} TEUR, Ende 2028 {teur(fp[30][2028])} TEUR, Ende 2030 "
         f"{teur(fp[30][2030])} TEUR (S. 122).",
         "bestätigt", "Der Bestand wird 2028 negativ. Weil rund 80 % des Bestands gebunden sind (S. 35), kann der Bedarf an "
         "Kassenkrediten nach Einschätzung der KI schon früher entstehen [KI]."),
        ("schuldendienst",
         f"Saldo der laufenden Verwaltungstätigkeit 2027 {teur(fp[16][2027])} TEUR, Tilgung {teur(fp[26][2027])} TEUR "
         f"(S. {R['s_fp']}) [R].",
         "bestätigt", "Schon 2027 deckt der laufende Saldo die Tilgung nicht."),
    ])

    L.append("## 5 Einschätzung [KI]\n")
    L.append("1. **Kassenkredite werden zur Dauerfinanzierung.** Nach Plan überbrücken sie ab 2028 keine kurzfristigen Engpässe, "
             "sondern decken wachsende laufende Defizite. Der Bestand an Liquiditätskrediten steigt jedes Jahr.")
    L.append("2. **Das Problem ist die laufende Rechnung, nicht das Investitionsprogramm.** Investitionen kürzen würde den "
             "Liquiditätsverlust kaum ändern, weil sie weitgehend über Fördermittel und Investitionskredite finanziert sind; "
             "es würde allerdings Abschreibungen und Zinsen in den Folgejahren senken.")
    L.append("3. **Der Engpass kann früher kommen als 2028.** Bei rund 80 % gebundenen Mitteln und übertragenen Ermächtigungen "
             "ist der frei verfügbare Teil des Bestands 2026/2027 deutlich kleiner als die Tabelle zeigt. Belastbar ist das "
             "nur mit der unterjährigen Liquiditätsplanung der Verwaltung.\n")

    L.append("## Verknüpfungen\n")
    L.append("- Ursache der laufenden Defizite: [A1](A1_DEFIZIT_HAUSHALTSAUSGLEICH.md) · Planungsgenauigkeit: [A3](A3_ANSAETZE_VS_IST.md)")
    L.append("- Gesamtbericht T8, „Auf einen Blick“ Nr. 3 und 6; Rechtsgrundlagen `docs/06_RECHTSGRUNDLAGEN.md` A.1, A.4, A.7")
    return "\n".join(L) + "\n"


def plan_ist_text(R):
    pi, PM = R["pi"], R["PM"]
    L = ["## 2 Plan und Ist je Produkt 2024 und 2025\n"]
    L.append("Ansatz und Ist je Produkt (Ergebnis Z. 25 einschließlich interner Leistungsverrechnung) aus den Vergleichsspalten "
             "der Folgepläne: **2024** Ansatz laut HH 2025 (`HH2025_T1`, Satzung 2024), Ist laut HH 2026 (`HH2026_T1`); **2025** "
             "Ansatz laut HH 2026 (Stand nach 1. Nachtrag 2025, Gesamtergebnis "
             f"{teur(pi[2025]['ges_a'][0], True)} TEUR, `HH2026_T1` S. {pi[2025]['ges_a'][1]}), Ist laut HH 2027 (S. "
             f"{pi[2025]['ges_i'][1]}). Relevanz nach E-011 wie in Abschnitt 3. Positiv = besser als geplant.\n")
    L.append("| Jahr | Produkte verglichen | Summe Ist − Ansatz | relevant besser | Summe | relevant schlechter | Summe |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for j in (2024, 2025):
        p = pi[j]
        L.append(f"| {j} | {p['n']} | {mio(p['summe'], True)} | {len(p['bes'])} | {mio(p['sum_bes'], True)} | {len(p['sch'])} | "
                 f"{mio(p['sum_sch'], True)} |")
    L.append("\nMio. EUR [R]. Gesamtergebnis zum Vergleich: 2024 Ansatz "
             f"{teur(pi[2024]['ges_a'][0], True)} TEUR (`HH2025_T1` S. {pi[2024]['ges_a'][1]}), Ist "
             f"{teur(pi[2024]['ges_i'][0], True)} TEUR (`HH2026_T1` S. {pi[2024]['ges_i'][1]}); 2025 Ansatz "
             f"{teur(pi[2025]['ges_a'][0], True)} TEUR, Ist {teur(pi[2025]['ges_i'][0], True)} TEUR. Nur in einer Quelle "
             "(Produktschnitt geändert, nicht verglichen): " +
             "; ".join(f"{j} Ansatz {', '.join(pi[j]['nur_a']) or '–'}, Ist {', '.join(pi[j]['nur_i']) or '–'}" for j in (2024, 2025))
             + ".\n")
    L.append(f"**Kernbefund.** In beiden Jahren schließen deutlich mehr Produkte besser als schlechter ab, und die Verbesserungen "
             f"sind etwa doppelt bis viermal so groß wie die Verschlechterungen [R]. **{len(pi['beide_bes'])} Produkte** waren 2024 "
             f"und 2025 relevant besser als geplant, **{len(pi['beide_sch'])}** in beiden Jahren schlechter.\n")
    rows = {(r["jahr"], r["produkt_nr"]): r for j in (2024, 2025) for r in pi[j]["rows"]}

    def zeile(p):
        a, b = rows[(2024, p)], rows[(2025, p)]
        return (f"| {p} {PM.get(p, {}).get('bez', a['bezeichnung'])[:44]} | {mio(a['abweichung'], True)} | "
                f"{mio(b['abweichung'], True)} | S. {a['seite_ansatz']} / S. {a['seite_ist']} / S. {b['seite_ist']} |")
    top = sorted(pi["beide_bes"], key=lambda p: -(rows[(2024, p)]["abweichung"] + rows[(2025, p)]["abweichung"]))
    L.append("**In beiden Jahren besser als geplant, die zehn größten:**\n")
    L.append("| Produkt | 2024 Ist − Ansatz | 2025 Ist − Ansatz | Belege (HH2025_T1 / HH2026_T1 / HH2027_T1) |")
    L.append("|---|---:|---:|---|")
    L += [zeile(p) for p in top[:10]]
    L.append("\n**In beiden Jahren schlechter als geplant:**\n")
    L.append("| Produkt | 2024 Ist − Ansatz | 2025 Ist − Ansatz | Belege (HH2025_T1 / HH2026_T1 / HH2027_T1) |")
    L.append("|---|---:|---:|---|")
    L += [zeile(p) for p in sorted(pi["beide_sch"], key=lambda p: rows[(2024, p)]["abweichung"] + rows[(2025, p)]["abweichung"])]
    L.append(f"\nMio. EUR. Alle Produkte: `out/plan_ist_produkte.csv`.\n")
    L.append("**Treiber.** Die Verbesserungen verteilen sich über alle Bereiche, von IT und Immobilien über Schulen und "
             "Bauaufsicht bis zu Sozial- und Jugendhilfeleistungen (31211, 31311, 36311, 36321). Die Verschlechterungen in beiden "
             "Jahren liegen dagegen fast nur bei Leistungen, die von Fallzahlen und Entgelten abhängen: Hilfen zur Erziehung "
             "(36331), Hilfen bei Krankheit (31331), Eingliederungshilfe (36343), junge Volljährige und Inobhutnahme "
             "(36341, 36342); bei den Schulen geht es um Beträge unter 0,3 Mio. EUR je Jahr. Das deckt sich mit T3 (Jugendhilfe).\n")
    L.append(f"**Verbindung zu Abschnitt 3.** Von den {len(R['weit_ung'])} Produkten mit Ansatz 2027 weit über dem Ist 2025 waren "
             f"{len(pi['weit_bes2'])} in beiden Vorjahren besser als geplant (Abstand 2027 zusammen {mio(pi['weit_sum_bes2'], True)} "
             f"Mio. EUR), {len(pi['weit_bes1'])} in einem der beiden Jahre und sonst unauffällig "
             f"({mio(pi['weit_sum_bes1'], True)} Mio. EUR), {len(pi['weit_sch'])} in mindestens einem Jahr schlechter "
             f"({', '.join(pi['weit_sch'])})" + (f" und {len(pi['weit_rest'])} in keinem Jahr relevant abweichend"
                                                 if pi["weit_rest"] else "") + " [R]. In beiden Jahren "
             "besser: " + ", ".join(pi["weit_bes2"]) + ".\n")
    return "\n".join(L)


def a3(R, sha):
    e = R["erg"]
    L = []
    L.append("# A3 – Ansätze 2026/2027 gegenüber dem Ist 2025\n")
    L.append(KOPF.format(sha=sha) + "\n")
    n_ung, n_gue = len(R["weit_ung"]), len(R["weit_gue"])
    pi = R["pi"]
    L.append("## Kernaussage\n")
    L.append(f"Der Kreis schließt **besser ab, als er plant**: 2025 lag das Ist {mio(e[2025] - R['nachtrag25'], True)} Mio. EUR über "
             f"dem Nachtragsplan (S. 19), für 2026 erwartet die Verwaltung rund 10 Mio. EUR Verbesserung (S. 92). Zugleich setzen "
             f"die Ansätze 2026 und 2027 bei **{n_ung} Produkten** deutlich mehr Zuschuss an als 2025 tatsächlich gebraucht wurde, "
             f"zusammen **{mio(-R['sum_ung'])} Mio. EUR** (Ansatz 2027 gegenüber Ist 2025) [R]. Ein Teil davon ist erklärbar "
             f"(Fallzahlen, Tarife, Einmalmaßnahmen 2027). **Der Plan-Ist-Vergleich je Produkt zeigt dasselbe Muster schon in den "
             f"Vorjahren:** 2024 schlossen {len(pi[2024]['bes'])} Produkte relevant besser ab als geplant (zusammen "
             f"{mio(pi[2024]['sum_bes'], True)} Mio. EUR), nur {len(pi[2024]['sch'])} schlechter; 2025 waren es {len(pi[2025]['bes'])} "
             f"besser ({mio(pi[2025]['sum_bes'], True)} Mio. EUR) und {len(pi[2025]['sch'])} schlechter [R]. Von den {n_ung} Produkten "
             f"mit hohem Ansatz 2027 lagen {len(pi['weit_bes2'])} in **beiden** Vorjahren besser als ihr Ansatz; auf sie entfallen "
             f"{mio(-pi['weit_sum_bes2'])} der {mio(-R['sum_ung'])} Mio. EUR [R]. Dort spricht viel für vorsichtige Planung [KI].\n")

    L.append("## 1 Plan und Ist der Vorjahre laut Vorbericht\n")
    L.append("| Jahresergebnis, TEUR | Plan | Nachtrag | Ist / Erwartung | Ist − Nachtrag | Beleg |")
    L.append("|---|---:|---:|---:|---:|---|")
    L.append(f"| 2025 | {teur(R['plan25'], True)} | {teur(R['nachtrag25'], True)} | {teur(e[2025], True)} "
             f"(bereinigt {teur(R['bereinigt25'], True)}) | {teur(e[2025] - R['nachtrag25'], True)} [R] | S. 19, S. {R['s_erg']} |")
    L.append(f"| 2026 | {teur(R['plan26'])} | {teur(R['nachtrag26'])} | Erwartung ca. +10 Mio. EUR besser | – | S. 20, S. 22, S. 92 |")
    L.append("")
    L.append(f"- In beiden Jahren wurde das Ergebnis im Nachtrag **verschlechtert** (2025 um 5.664,9 TEUR, 2026 um 2.656,2 TEUR), "
             "und danach schloss das Jahr besser ab bzw. wird besser erwartet (S. 19, S. 22, S. 92).")
    L.append(f"- „Bereinigt“ heißt laut Verwaltung „abzüglich gebundener Mittel“; auch bereinigt liegt 2025 "
             f"{teur(R['bereinigt25'] - R['nachtrag25'], True)} TEUR über dem Nachtrag [R].")
    L.append(f"- Ergebnisverbesserungen 2025 nennt die Verwaltung in neun Budgets, zusammen {fz(R['vb_summe'])} Mio. EUR [R] "
             "(S. 19–20, Tabelle in Abschnitt 4).")
    L.append("- Die Reihe 2019–2025 mit Satzung, Nachtrag und Ist steht in [A5 Treffsicherheit](A5_TREFFSICHERHEIT.md): Das "
             "bereinigte Ist lag in jedem dieser Jahre über der Satzung.\n")

    L.append(plan_ist_text(R))

    L.append(f"## 3 Produkte mit Ansatz 2027 weit vom Ist 2025\n")
    L.append(f"Regel (wie T8, E-011): Beide Ansätze 2026 und 2027 weichen relevant und in gleicher Richtung vom Ist 2025 ab, Abstand "
             f"≥ 250 TEUR. Ohne Produkt 61111 (Kreisumlage, Schlüsselzuweisungen – Leuna-Effekt, A1 und T7).\n")
    L.append(f"- **Ungünstiger als Ist:** {n_ung} Produkte, Abstand zusammen {mio(R['sum_ung'], True)} Mio. EUR [R].")
    L.append(f"- **Günstiger als Ist:** {n_gue} Produkte, zusammen {mio(R['sum_gue'], True)} Mio. EUR [R]; größte: " +
             ", ".join(f"{r['produkt_nr']} {r['bezeichnung']} {mio(r['abstand_2027'], True)} (S. {r['seite']})"
                       for r in sorted(R["weit_gue"], key=lambda r: -r["abstand_2027"])[:2]) + ".")
    L.append(f"- **Einmal oder dauerhaft:** Von den {mio(-R['sum_ung'])} Mio. EUR liegen {mio(-R['ung_spitze'])} Mio. EUR bei "
             f"Produkten, deren Finanzplanung 2028 wieder relevant günstiger ist (Spitze 2027); {mio(-R['ung_bleibt'])} Mio. EUR "
             "bleiben auf dem höheren Niveau [R].")
    L.append(f"- **Bruttosumme:** Die {mio(-R['sum_ung'])} Mio. EUR sind je Produkt gerechnet. Umschichtungen zwischen Produkten "
             f"sind enthalten. Beispiel 11141 Personalmanagement: Die Beiträge zur Versorgungskasse für Beamte (502100) steigen dort "
             f"von {teur(R['vk'][2025])} (Ist 2025) auf {teur(R['vk'][2027])} TEUR (2027) (S. 315), weil sie dorthin verlagert "
             "wurden (T4, Abschnitt E3). Zum Vergleich insgesamt: Die ordentlichen Aufwendungen liegen 2027 um "
             f"{mio(R['aufw'][2027] - R['aufw'][2025])} Mio. EUR über dem Ist 2025 (S. {R['s_erg']}).\n")
    L.append("| Teilhaushalt | Produkte | Ist 2025 | Ansatz 2027 | Abstand | davon Spitze 2027 |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for th, g in sorted(R["grp"].items(), key=lambda kv: kv[1]["abst"]):
        L.append(f"| {th} {R['thbez'].get(th, '')} | {g['n']} | {mio(g['ist'])} | {mio(g['a27'])} | {mio(g['abst'], True)} | "
                 f"{mio(g['spitze'], True)} |")
    L.append(f"| **Summe** | **{n_ung}** | | | **{mio(R['sum_ung'], True)}** | **{mio(R['ung_spitze'], True)}** |")
    L.append("\nMio. EUR, Ergebnis Z. 25 (negativ = Zuschussbedarf). Abstand = Ansatz 2027 − Ist 2025.\n")
    L.append("**Die zehn größten Abstände:**\n")
    L.append("| Produkt | Ist 2025 | 2026 | 2027 | 2028 | Abstand | Verlauf | Einstufung [E] | Beleg |")
    L.append("|---|---:|---:|---:|---:|---:|---|---|---|")
    for r in R["weit_ung"][:10]:
        L.append(f"| {r['produkt_nr']} {r['bezeichnung'][:42]} | {mio(r['ist_2025'])} | {mio(r['ansatz_2026'])} | "
                 f"{mio(r['ansatz_2027'])} | {mio(r['fipla_2028'])} | {mio(r['abstand_2027'], True)} | {r['verlauf_2028']} | "
                 f"{r['einstufung_t5']} | S. {r['seite']} |")
    L.append("\nAlle Produkte: `out/ansaetze_vs_ist.csv`.\n")
    z = R["ung_zeilen"]
    L.append("**Wo der Abstand entsteht** (Planzeilen dieser Produkte, Ergebniswirkung vom Ist 2025 zum Ansatz 2027) [R]: " +
             ", ".join(f"Z. {k} {ZEILEN_NAME[k]} {mio(v, True)}" for k, v in sorted(z.items(), key=lambda kv: kv[1])
                       if abs(v) >= 1_000_000) + " Mio. EUR.\n")

    L.append("## 4 Abgleich mit den Verbesserungen 2025\n")
    L.append("| Budget mit Verbesserung 2025 (S. 19–20) | Mio. EUR | Produkte dieses Budgets mit Ansatz 2027 weit über Ist 2025 |")
    L.append("|---|---:|---|")
    for name, m, s, kzs, tr in R["vb"]:
        txt = ", ".join(tr) if tr else ("– (Querbudget, Personal in allen Produkten; siehe unten)" if not kzs else "–")
        L.append(f"| {name} | {fz(m)} | {txt} |")
    n_treffer = sum(1 for _, _, _, kzs, tr in R["vb"] if tr)
    L.append(f"\nIn {n_treffer} der neun Budgets, die 2025 besser abschlossen als geplant, liegen auch die neuen Ansätze einzelner "
             "Produkte weit über dem Ist 2025 [R]. ¹ Kennung wie gedruckt; laut S. 15 ist 02-1 das Personalamt und 02-4 das "
             "Amt für IT und Kommunikation. Zuordnung hier nach dem Namen.\n")
    pz = (R["pb_27"] / R["pb_ist25"] - 1)
    L.append(f"**Beispiel Personal** (Querbudget 99-1, S. 37): Aufwand Ist 2025 {teur(R['pb_ist25'])} TEUR, Plan 2027 "
             f"{teur(R['pb_27'])} TEUR, also {proz(pz)} mehr in zwei Jahren [R]. Eingeplant sind laut Vorbericht „ca. 2 v. H.“ "
             "Tarifanpassung je Jahr; zugleich erwartet die Verwaltung, dass Mittel durch Nichtbesetzung von Stellen "
             "„kompensiert werden können“ (S. 93). Die anteilige Besetzung lag am 30.06.2026 bei 90,11 % (S. 38). "
             "Vertiefung: `analysen/personal/` (T4).\n")

    faktencheck(L, [
        ("ist_2025_besser",
         f"Jahresergebnis Ist 2025 {teur(e[2025], True)} TEUR (S. {R['s_erg']}), Nachtragsplan {teur(R['nachtrag25'], True)} "
         f"TEUR (S. 19); auch bereinigt {teur(R['bereinigt25'] - R['nachtrag25'], True)} TEUR über dem Nachtrag [R].",
         "bestätigt", "Das Ist 2025 liegt deutlich über dem Plan."),
        ("personal_tarif",
         f"Personalaufwand Querbudget 99-1: Ist 2025 {teur(R['pb_ist25'])} TEUR, Plan 2027 {teur(R['pb_27'])} TEUR, "
         f"also {proz(R['pb_27'] / R['pb_ist25'] - 1)} in zwei Jahren (S. 37) [R].",
         "teilweise", "Der Anstieg liegt deutlich über zweimal 2 %; die Tarifannahme erklärt ihn nur zum Teil "
         "(weitere Gründe: Stellen und niedriger Ansatz 2026, T4)."),
        ("personal_kompensation",
         f"Anteilige Besetzung 30.06.2026 90,11 % (S. 38). Als pauschale Kürzung steht 2027 eine Personaldeckungsreserve "
         f"von −500.000 EUR im Plan (Konto 61211.501999, S. 767).",
         "nicht belegt", "Wie viel durch Nichtbesetzung kompensiert wird, beziffert der Plan über die Deckungsreserve hinaus nicht."),
    ])

    L.append("## 5 Einschätzung [KI]\n")
    L.append("1. **Die Planung ist eher vorsichtig.** Seit 2019 fällt das Ergebnis jedes Jahr besser aus als die Satzung (A5), "
             f"und je Produkt überwiegen 2024 und 2025 die Verbesserungen deutlich ({len(pi[2024]['bes'])} und "
             f"{len(pi[2025]['bes'])} Produkte besser, {len(pi[2024]['sch'])} und {len(pi[2025]['sch'])} schlechter). Das spricht "
             "dafür, dass das Defizit 2027 im Ergebnis kleiner ausfällt als geplant.")
    L.append("2. **Das löst das Grundproblem nicht.** Auch wenn ein Teil der 41,7 Mio. EUR Puffer ist: Er ist nicht frei "
             "verfügbar, sondern zeigt sich erst im Jahresabschluss. Für die Planung ab 2028 bleibt die Lücke aus A1.")
    L.append("3. **Nicht alles ist Puffer.** Jugendhilfe und Sozialleistungen steigen mit Fallzahlen und Entgelten (T3); "
             "Spitzen bei Schulen 2027 sind geplante Unterhaltungsmaßnahmen. Als Planungsfehler-Kandidaten kommen vor allem "
             "Produkte in Frage, deren Ansatz dauerhaft weit über dem Ist liegt und deren Budget schon 2025 besser abschloss.")
    L.append(f"4. **Vorsichtig geplant oder Bedarf gestiegen:** Bei den {len(pi['weit_bes2'])} Produkten, die 2024 und 2025 besser "
             "als geplant abschlossen und 2027 trotzdem weit über dem Ist planen, ist ein Puffer wahrscheinlich. Bei Produkten, die "
             f"in einem Vorjahr schlechter als geplant abschlossen ({len(pi['weit_sch'])} der {n_ung}), spricht mehr für "
             "gestiegenen Bedarf. Belastbar wird das je Produkt erst mit den Begründungen der Fachämter.\n")

    L.append("## Verknüpfungen\n")
    L.append("- Defizit und Ausgleich: [A1](A1_DEFIZIT_HAUSHALTSAUSGLEICH.md) · Liquidität: [A2](A2_LIQUIDITAET.md)")
    L.append("- Musterprüfung im Gesamtbericht T8, Abschnitt 3 und KI-Einschätzung Nr. 3; Jugendhilfe T3; Personal T4")
    return "\n".join(L) + "\n"


def readme(R, sha):
    L = []
    L.append("# Hauptbefunde HH 2027 – Vertiefung auf Gesamtebene (T9)\n")
    L.append(KOPF.format(sha=sha) + "\n")
    L.append("Analysen zu den Hauptbefunden aus dem Gesamtbericht (T8, „Auf einen Blick“). Jede beginnt mit einer "
             "Kernaussage, dann Zahlen mit Seitenbeleg, Treiber, Rechtsrahmen und getrennt die Einschätzung der KI.\n")
    L.append("| Analyse | Kernaussage |")
    L.append("|---|---|")
    e, rl, fp = R["erg"], R["rl"], R["fp"]
    L.append(f"| [A1 Defizit und Haushaltsausgleich](A1_DEFIZIT_HAUSHALTSAUSGLEICH.md) | Defizit 2027 {mio(-e[2027])} Mio. EUR, "
             f"Rücklage {mio(rl['stand26'])} Mio. EUR: es fehlen {mio(R['luecke_ohne'])} Mio. EUR; ab 2028 keine Rücklage, "
             f"Eigenkapital rechnerisch bis {R['ek_negativ_ab']} aufgezehrt; kein Konsolidierungskonzept. |")
    L.append(f"| [A2 Liquidität](A2_LIQUIDITAET.md) | Bestand sinkt von {mio(fp[30][2025])} Mio. EUR (Ende 2025) auf {mio(fp[30][2030])} Mio. EUR (Ende 2030), "
             f"zu {proz(R['c26']['lfd'] / R['c26']['aend'], 0)} durch laufende Defizite; ab 2028 Kassenkredite für laufende "
             "Ausgaben. |")
    L.append(f"| [A3 Ansätze vs. Ist 2025](A3_ANSAETZE_VS_IST.md) | Ist besser als Plan (2025: "
             f"{mio(e[2025] - R['nachtrag25'], True)} Mio. EUR); {len(R['weit_ung'])} Produkte planen zusammen "
             f"{mio(-R['sum_ung'])} Mio. EUR mehr Zuschuss als das Ist 2025. |")
    L.append("| [A4 Mittelabfluss](A4_MITTELABFLUSS.md) | Seit 2019 fließt höchstens rund die Hälfte der verfügbaren "
             "Investitionsmittel ab, 2025 nur 14 %; Übertrag nach 2026 51,3 Mio. EUR. Eigener Generator "
             "`erzeuge_a4_mittelabfluss.py` mit Zeitreihe 2019–2027. |")
    L.append("| [A5 Treffsicherheit der Planung](A5_TREFFSICHERHEIT.md) | Das bereinigte Ist lag 2019–2025 jedes Jahr über der "
             "Satzung, im Mittel um 9,5 Mio. EUR; die Liquiditätsprognosen lagen noch weiter daneben (Ende 2025: Ist 109,2 Mio. "
             "EUR statt erwarteter 30–38 Mio. EUR). Eigener Generator `erzeuge_a5_treffsicherheit.py`. |")
    L.append("| [Zeitreihen: Prioritäten](Z_ZEITREIHEN_PRIORITAETEN.md) | Vorschlag, wo Vorjahresreihen am meisten bringen: "
             "1 Mittelabfluss, 2 Treffsicherheit der Planung, 3 Personal/Stellenplan. |")
    L.append("")
    L.append("**Zuordnung zu T8 „Auf einen Blick“:** Nr. 1 Defizit und Nr. 2 Rücklage: A1 · Nr. 3 Liquidität und Nr. 6 "
             "Investitionen/Kredite: A2 · Nr. 4 Teilhaushalte: A1 Abschnitt 2, Vertiefung T3 (Jugend), T4 (Personal) · "
             "Nr. 5 Kreisumlage: T7 · Nr. 7 Musterprüfung: A3.\n")
    L.append("**Dateien:** `erzeuge_hauptbefunde.py` (Generator) · `out/pruefungen.txt` (Abstimmungen und Textbelege) · "
             "`out/ansaetze_vs_ist.csv` · `out/hauptbefunde_atlas.json` (Kernaussagen für den Haushaltsatlas).\n")
    L.append("**Grenzen:** Plan 2027 mit Vergleichsspalten, Vergleichsspalten der Pläne 2025 und 2026, Vorberichte 2020–2027 "
             "und Jahresabschlüsse 2023/2024. Plan-Ist je Produkt nur für 2024 und 2025; Jahresabschlüsse vor 2023 liegen nicht im "
             "Repo. Rechnungen [R] sind einfache Rechnungen aus Planzahlen, keine Prognosen.")
    return "\n".join(L) + "\n"


def main():
    if not DB.exists():
        sys.exit(f"DB fehlt: {DB}")
    sha = hashlib.sha256(DB.read_bytes()).hexdigest()
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    D = Daten(con)
    R = berechne(D)
    OUT.mkdir(exist_ok=True)
    s12 = sha[:12]
    texte = {"A1_DEFIZIT_HAUSHALTSAUSGLEICH.md": a1(R, s12), "A2_LIQUIDITAET.md": a2(R, s12),
             "A3_ANSAETZE_VS_IST.md": a3(R, s12), "README.md": readme(R, s12)}
    for name, t in texte.items():
        (OUT_DIR / name).write_text(t, encoding="utf-8")
    with open(OUT / "plan_ist_produkte.csv", "w", newline="", encoding="utf-8") as fh:
        rows = R["pi"][2024]["rows"] + R["pi"][2025]["rows"]
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    with open(OUT / "ansaetze_vs_ist.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(R["weit_alle"][0].keys()))
        w.writeheader()
        for r in R["weit_alle"]:
            w.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    kern = {}
    for name, t in texte.items():
        m = re.search(r"## Kernaussage\n\n(.+?)\n", t)
        if m:
            kern[name] = m.group(1)
    atlas = {"meta": {"thread": "T9", "planjahr": PJ, "planstand": PS, "dokument_id": DOK, "db_sha256": sha,
                      "kennzeichnung": "[R] Rechnung · [E] Einstufung T5 · [KI] Einschätzung der KI"},
             "gesamt": {"hauptbefunde": [
                 {"id": n.split("_")[0], "titel": t.splitlines()[0].lstrip("# ").strip(), "datei":
                  f"analysen/hauptbefunde/{n}", "kernaussage": kern.get(n, "")}
                 for n, t in texte.items() if n != "README.md"]}}
    (OUT / "hauptbefunde_atlas.json").write_text(json.dumps(atlas, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = all(p[1] for p in PRUEF)
    with open(OUT / "pruefungen.txt", "w", encoding="utf-8") as fh:
        fh.write(f"T9 Prüfungen – DB SHA-256 {sha}\n")
        for n, o, d in PRUEF:
            fh.write(f"{'OK  ' if o else 'FEHL'} {n}{(' – ' + d) if d and not o else ''}\n")
        fh.write(f"\nErgebnis: {'alle OK' if ok else 'FEHLER'} ({sum(p[1] for p in PRUEF)}/{len(PRUEF)})\n")
    print(f"Prüfungen: {sum(p[1] for p in PRUEF)}/{len(PRUEF)} OK")
    for n, o, d in PRUEF:
        if not o:
            print("FEHL", n, d)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
