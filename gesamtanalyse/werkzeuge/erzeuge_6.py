#!/usr/bin/env python3
"""T19 – Daten und Grafiken für Teil 6 „Annahmen bis 2032“ der Gesamtanalyse.

Rechnet nichts neu, was das Szenariomodell schon rechnet: lädt analysen/szenarien/erzeuge_t19.py (gemergt, PR #258)
einmal, verändert je Annahme genau einen Wert und rechnet das Modell nach. So entsteht die Empfindlichkeit jeder
Annahme: Wie verschiebt sich das Ergebnis 2032 und das Eigenkapital Ende 2032, wenn die Annahme anders ausfällt?

Bezugsrechnung ist seit 24.12.2026 das Realszenario nach Methode B0 (T19 t19_abschluss_d.json, Tabelle Plan/real aus
t19_realszenario_b0.csv); die Variantenrechnung auf B1-a bleibt Gegenprobe. Früher: B1-a, korrigierte Planung ohne Maßnahmen (Kosten nach Ist-Trend 2020–2025, Einnahmen „wie bisher“).
Teil 6 enthält keine Maßnahmen (Vorgabe T20, 17.12.2026 20:23); Hebelregeln stehen in Teil 5.

Außerdem: daten/6-ZAHLEN.json mit den Modellzahlen für Teil 1 und 2 (B0, B1 a/b/c, Eigenkapitalpfad,
Ausgleichspfad, Kreisumlagepunkte) – Lieferung an T20.AB. Das Zielpaket (Maßnahmen, später Teil C) steht dort nur
als Datensatz und wird in Teil 6 nicht verwendet.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_6.py
Schreibt: gesamtanalyse/0_einleitung/6_grundannahmen/{daten,grafiken}/
Exit 1, wenn eine Gegenprobe gegen die Ausgabe des Szenariomodells scheitert.
"""
import contextlib
import copy
import csv
import io
import runpy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as g  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MODELL = ROOT / "analysen" / "szenarien" / "erzeuge_t19.py"
ZIEL = ROOT / "gesamtanalyse" / "0_einleitung" / "6_grundannahmen"
VON = "gesamtanalyse/werkzeuge/erzeuge_6.py"
J = range(2028, 2033)
PREIS13 = 1.035   # DOKUPRAXIS §13: Preisfaktor je Jahr (Tarif Ist 2020–2025)
FEHLER = []


def pruefe(name, ok, detail=""):
    if not ok:
        FEHLER.append(f"{name}: {detail}")


def r(x, nk=2):
    return None if x is None else round(x, nk)


# ------------------------------------------------------------------ Modell laden (schreibt nur seine eigenen, unveränderten Ausgaben)
with contextlib.redirect_stdout(io.StringIO()):
    _g = runpy.run_path(str(MODELL))
M = _g["b1"].__globals__          # echte Modul-Globals: Änderungen hier wirken in den Modellfunktionen
BEST_B = list(M["BEST"].values())[1]
SICHER = {k: copy.deepcopy(M[k]) for k in ("A", "RATE", "LIN_NSR", "ziel_abbau", "basis_h4", "ZIEL_LUECKE", "ZIEL_LUECKE_BEST")}


def zuruecksetzen():
    for k, v in SICHER.items():
        if isinstance(v, dict):
            M[k].clear()
            M[k].update(copy.deepcopy(v))
        else:
            M[k] = v
    M["_NSR_PLAN"] = False
    M["SZ"] = {s: M["b1"](s) for s in "abc"}


def zielpaket(s, d=0.02, pkt=10, v=BEST_B, extra=None):
    """Ergebnis je Jahr: Best Case v, Zuschussbedarf TH 01–09 höchstens +d/J, Kreisumlage +pkt Punkte ab 2028.
    Gleiche Rechnung wie best_case() im Modell, zusätzlich mit Kreisumlagepunkten und optionaler Mehreinnahme."""
    out, mehr = {}, 0.0
    for j in J:
        zus = M["best_case_zus"](v, d, s, j)
        dck = M["SZ"][s][j]["Z10X"] - M["SZ"][s][j]["P10"] + pkt * M["punkt"](s, j) + (extra or {}).get(j, 0.0)
        e = dck - zus - M["zins_kk"](j, mehr, dck - zus)
        mehr += M["erg_b0"](j) - e
        out[j] = e
    return out


def ek(erg_ab_2028):
    return M["ek_pfad"]({j: (M["erg_b0"](j) if j <= 2027 else erg_ab_2028[j]) for j in range(2026, 2033)})


def kennzahlen(s="a", extra=None):
    """B1 ohne Maßnahmen: Ergebnis 2032, Eigenkapital Ende 2032, erstes Jahr mit negativem Eigenkapital.
    extra = Mehreinnahme je Jahr (direkt, ohne Zinseffekt)."""
    b1 = {j: M["SZ"][s][j]["ERG"] + (extra or {}).get(j, 0.0) for j in J}
    ekb1 = ek(b1)
    return {"erg_2032": b1[2032], "ek_2032": ekb1[2032],
            "ek_negativ_ab": min((j for j in J if ekb1[j] < 0), default=None)}


# ------------------------------------------------------------------ Varianten je Annahme
def v_rate(block, dp):
    def f():
        M["RATE"][block] += dp
    return f


def v_alle(dp):
    def f():
        for b in ("PERS", "NS07", "NS06"):
            M["RATE"][b] += dp
    return f


def v_trend_2021():
    B = M["B"]
    for b in ("PERS", "NS07", "NS06"):
        M["RATE"][b] = M["cagr"](B[2021][b], B[2025][b], 4)
    M["LIN_NSR"] = (B[2025]["NSR"] - B[2021]["NSR"]) / 4


def v_A(schluessel, wert):
    def f():
        M["A"][schluessel] = wert
    return f


def v_nsr_plan():
    M["_NSR_PLAN"] = True


geb_basis = M["basis_geb"]   # Gebühren (Zeile 4) TH 01–09 ohne Abfall und Ausnahmen, Ist 2025 (HH 2027)
GEB_PLUS = {j: geb_basis * (1.02 ** (j - 2027) - 1) for j in J}

# (Annahme-Nr., Bezeichnung, Änderung, Szenario, Mehreinnahme, Paketparameter)
# (Annahme-Nr., Bezeichnung, Änderung, Szenario, Mehreinnahme, Leuna-Abweichung ab 2030)
VARIANTEN = [
    (4, "Personal wächst 1 Prozentpunkt schneller", v_rate("PERS", 0.01), "a", None, None),
    (4, "Personal wächst 1 Prozentpunkt langsamer", v_rate("PERS", -0.01), "a", None, None),
    (4, "Jugendhilfe (TH 07) wächst 1 Prozentpunkt schneller", v_rate("NS07", 0.01), "a", None, None),
    (4, "Jugendhilfe (TH 07) wächst 1 Prozentpunkt langsamer", v_rate("NS07", -0.01), "a", None, None),
    (4, "Soziales (TH 06) wächst 1 Prozentpunkt schneller", v_rate("NS06", 0.01), "a", None, None),
    (4, "alle drei Blöcke 1 Prozentpunkt schneller", v_alle(0.01), "a", None, None),
    (4, "alle drei Blöcke 1 Prozentpunkt langsamer", v_alle(-0.01), "a", None, None),
    (4, "Trendbasis 2021–2025 statt 2020–2025", v_trend_2021, "a", None, None),
    (4, "übrige Bereiche wie Plan statt Trend", v_nsr_plan, "a", None, None),
    (5, "Einnahmen b: Leuna dauerhaft −20 Mio. Gewerbesteuer", None, "b", None, None),
    (5, "Einnahmen c: wie b, übrige Gemeinden −5 %", None, "c", None, None),
    (6, "Kreisumlage Leuna ab 2030 5 Mio. höher", None, "a", None, +5.0),
    (6, "Kreisumlage Leuna ab 2030 5 Mio. niedriger", None, "a", None, -5.0),
    (6, "Kreisumlage Leuna 2028 nach Leunas eigenem Plan", v_A("leuna_ku_2028", SICHER["A"]["leuna_ku_2028_leunaplan"]),
     "a", None, None),
    (7, "Gebühren steigen jährlich um 2 % statt konstant", None, "a", GEB_PLUS, None),
    (11, "Kassenkreditzins 5 % statt 3 %", v_A("zins_kassenkredit", 0.05), "a", None, None),
    (11, "Kassenkreditzins 2 % statt 3 %", v_A("zins_kassenkredit", 0.02), "a", None, None),
]


def rechne_varianten(basis):
    zeilen = []
    for nr, name, aend, s, extra, leuna in VARIANTEN:
        zuruecksetzen()
        if leuna is not None:
            M["A"]["leuna_ku_ab2030_a"] = SICHER["A"]["leuna_ku_ab2030_a"] + leuna
        if aend:
            aend()
        M["SZ"] = {x: M["b1"](x, nsr_plan=M.get("_NSR_PLAN", False)) for x in "abc"}
        k = kennzahlen(s, extra)
        zeilen.append({"annahme": nr, "variante": name, "erg_2032": r(k["erg_2032"]), "ek_2032": r(k["ek_2032"]),
                       "ek_negativ_ab": k["ek_negativ_ab"],
                       "delta_erg_2032": r(k["erg_2032"] - basis["erg_2032"]),
                       "delta_ek_2032": r(k["ek_2032"] - basis["ek_2032"])})
    zuruecksetzen()
    return zeilen


# ------------------------------------------------------------------ Prognosefehler der Trendmethode (Rückrechnung)
def vergleich_plan_real():
    """Plan fortgeschrieben (B0) gegen Realszenario nach Methode B0 (B0-real, Entscheidung 24.12.2026) je Kostenblock,
    2027 und 2032, aus t19_szenarien.csv und t19_realszenario_b0.csv.

    Kosten positiv in Mio. EUR, Zins Kassenkredit separat, Fehlbetrag negativ. Gegenprobe: Abstand der Ergebnisse
    2032 = Summe der Blockabstände (Kosten, Zins) minus Abstand der Deckungsmittel (allgemeine Deckungsmittel TH 10)."""
    out_ = ROOT / "analysen" / "szenarien" / "out"
    zeilen = {(z["szenario"], int(z["jahr"])): z for datei in (out_ / "t19_szenarien.csv", out_ / "t19_realszenario_b0.csv")
              for z in csv.DictReader(datei.open(encoding="utf-8"), delimiter=";")}
    lz = json.loads((out_ / "t19_abschluss_d.json").read_text(encoding="utf-8"))["landeszuweisungen_spruenge"]["trend"]
    bloecke = {"personal": "personal", "jugend": "jugend_ohne_personal", "soziales": "soziales_ohne_personal",
               "uebrige": "uebrige_ohne_personal"}
    def wert(sz, j, spalte):
        v = float(zeilen[(sz, j)][spalte])
        return abs(v) if spalte in bloecke.values() or spalte == "personal" else v
    aus = {}
    for name, spalte in bloecke.items():
        aus[name] = {"plan_2027": r(wert("B0", 2027, spalte), 1), "plan_2032": r(wert("B0", 2032, spalte), 1),
                     "real_2032": r(wert("B0-real", 2032, spalte), 1)}
    aus["zins_kassenkredit"] = {"plan_2027": 0.0, "plan_2032": r(wert("B0", 2032, "zins_kassenkredit"), 1),
                                "real_2032": r(wert("B0-real", 2032, "zins_kassenkredit"), 1)}
    aus["deckungsmittel_th10"] = {"plan_2027": r(wert("B0", 2027, "deckungsmittel_th10"), 1),
                                  "plan_2032": r(wert("B0", 2032, "deckungsmittel_th10"), 1),
                                  "real_2032": r(wert("B0-real", 2032, "deckungsmittel_th10"), 1)}
    aus["darin_kreisumlage"] = {"plan_2027": r(wert("B0", 2027, "kreisumlage"), 1), "plan_2032": r(wert("B0", 2032, "kreisumlage"), 1),
                                "real_2032": r(wert("B0-real", 2032, "kreisumlage"), 1)}
    aus["darin_landeszuweisungen"] = {"plan_2027": r(M["ZUW_PLAN"][2027], 1), "plan_2032": r(M["ZUW_PLAN"][2032], 1),
                                      "real_2032": r(lz["wert_2032"] + 1e-9, 1),
                                      "hinweis": "Auftragskostenpauschale und Ergänzungszuweisungen (61111.413101, 411104–411106; "
                                                 "HH2027_T1 S. 765); real: Plan 2027 + linearer Ist-Trend 2020–2025, "
                                                 "Ist 2020 korrigiert (T19 landeszuweisungen_spruenge) [M]"}
    aus["darin_entlastung_bundesmittel"] = {"plan_2027": 0.0, "plan_2032": 0.0, "real_2032": r(M["inv"](2032), 1),
                                            "hinweis": "freie Bundesmittel 23,9 statt Investitionskredite: Zins und Abschreibung "
                                                       "(T31 V-06, T19 S4d) [M]"}
    aus["fehlbetrag"] = {"plan_2027": r(-wert("B0", 2027, "ergebnis"), 1), "plan_2032": r(-wert("B0", 2032, "ergebnis"), 1),
                         "real_2032": r(-wert("B0-real", 2032, "ergebnis"), 1)}
    kosten = sum(wert("B0-real", 2032, s) - wert("B0", 2032, s) for s in bloecke.values())
    kosten += wert("B0-real", 2032, "zins_kassenkredit") - wert("B0", 2032, "zins_kassenkredit")
    deckung = wert("B0-real", 2032, "deckungsmittel_th10") - wert("B0", 2032, "deckungsmittel_th10")
    abstand = wert("B0", 2032, "ergebnis") - wert("B0-real", 2032, "ergebnis")
    pruefe("Vergleich Plan/Real 2032: Abstand = Kosten − Deckungsmittel", abs(abstand - (kosten - deckung)) < 0.05,
           f"{abstand:.3f} gegen {kosten - deckung:.3f}")
    # ohne Deckungsmittel: Mehrkosten des Realszenarios 2028–2030 (Vergleich mit früheren Planabweichungen, Anhang 3 D)
    aus["mehrkosten_ohne_deckung"] = {j: r(sum(wert("B0-real", j, s) - wert("B0", j, s) for s in bloecke.values())
                                          + wert("B0-real", j, "zins_kassenkredit") - wert("B0", j, "zins_kassenkredit"), 1)
                                      for j in (2028, 2029, 2030)}
    aus["abstand_2032"] = r(abstand, 1)
    aus["quelle"] = "analysen/szenarien/out/t19_szenarien.csv (B0 Plan fortgeschrieben) und t19_realszenario_b0.csv (B0-real Realszenario)"
    return aus


def rueckrechnung():
    """Trend 2020–2023 auf 2025 fortgeschrieben gegen Ist 2025: so groß war der Fehler der Methode zuletzt."""
    B, out = M["B"], {}
    for b, name in (("PERS", "Personal"), ("NS07", "Jugendhilfe TH 07"), ("NS06", "Soziales TH 06")):
        rate = M["cagr"](abs(B[2020][b]), abs(B[2023][b]), 3)
        prog = abs(B[2023][b]) * (1 + rate) ** 2
        ist = abs(B[2025][b])
        out[name] = {"trend_2020_2023_pct": r(rate * 100), "prognose_2025": r(prog), "ist_2025": r(ist),
                     "fehler_mio": r(prog - ist), "wachstum_ist_2023_2025_pct": r(((ist / abs(B[2023][b])) ** 0.5 - 1) * 100)}
    out["summe_fehler_mio"] = r(sum(v["fehler_mio"] for v in out.values()))
    return out


def belege_bloecke():
    """Belege der Ist-Blöcke 2020 und 2025 (Teilergebnispläne, Zeilen 10 und 18)."""
    return sorted({M["BELEG"][k] for k in M["BELEG"] if k[0] in (2020, 2021, 2025)})


# ------------------------------------------------------------------ Modellzahlen für Teil 1 und 2 (an T20.AB)
def modellzahlen():
    jahre = list(range(2025, 2033))
    out = {"einheit": "Mio. EUR", "vorzeichen": "Ergebnis: + Überschuss, − Fehlbetrag",
           "kennzeichnung": "[M] Modell T19 (B0 = Plan HH 2027 mit Finanzplanung, 2031/32 fortgeschrieben; "
                            "B1 = korrigiert nach Ist-Trend 2020–2025); 2025 = Ist vorläufig",
           "b0_ergebnis": {j: r(M["erg_b0"](j)) for j in jahre},
           "b0_eigenkapital": {j: r(v) for j, v in M["ek_pfad"]({j: M["erg_b0"](j) for j in range(2026, 2033)}).items()},
           "ausgleichspfad": {j: r(M["pfad_ziel"](j)) for j in range(2027, 2033)},
           "eigenkapital_ende_2025": M["EK_2025"], "haushaltsreste_2025": M["HH_RESTE_2025"],
           "belege": {"eigenkapital_ende_2025": "HH2027_T1 S. 22", "haushaltsreste_2025": "HH2027_T1 S. 92",
                      "umlagegrundlagen_2027": "HH2027_ANL3 S. 3", "ergebnis_2027_plan": "HH2027_T1 S. 120"},
           "szenarien": {}}
    for s, name in (("a", "Einnahmen wie bisher"), ("b", "Leuna dauerhaft 20 Mio. weniger Gewerbesteuer"),
                    ("c", "wie b, übrige Gemeinden −5 %")):
        b1 = {j: M["SZ"][s][j]["ERG"] for j in jahre}
        ekb1 = ek({j: b1[j] for j in J})
        zp = zielpaket(s)
        ekzp = ek(zp)
        pk = {j: M["punkt"](s, j) for j in J}
        out["szenarien"][s] = {
            "name": name,
            "b1_ergebnis": {j: r(v) for j, v in b1.items()},
            "b1_eigenkapital": {j: r(v) for j, v in ekb1.items()},
            "kreisumlage": {j: r(M["SZ"][s][j]["KU"]) for j in range(2027, 2033)},
            "mio_je_hebesatzpunkt": {j: r(v) for j, v in pk.items()},
            "luecke_zum_ausgleichspfad": {j: r(M["pfad_ziel"](j) - b1[j]) for j in J},
            "punkte_fuer_ausgleichspfad": {j: r(max(0.0, M["pfad_ziel"](j) - b1[j]) / pk[j], 1) for j in J},
            "punkte_fuer_ausgleich": {j: r(max(0.0, -b1[j]) / pk[j], 1) for j in J},
            "zielpaket_ergebnis": {j: r(v) for j, v in zp.items()},
            "zielpaket_eigenkapital": {j: r(v) for j, v in ekzp.items()},
        }
    out["zielpaket"] = {"massnahmen": "Best Case B: Stellen bis 2032 auf Stand 2022 (nur Abgänge), Regenschirm −10 % auf "
                                      "Sach- und Transferbedarf außerhalb echter Pflicht, freiwillige Leistungen −25 % des Rests (Regelwerk B4), "
                                      "Entgelte nach Zieldeckung",
                        "kostendeckel_pct": 2, "kreisumlage_punkte_ab_2028": 10}
    return out


# ------------------------------------------------------------------ Gegenproben gegen die Modellausgabe
def gegenproben():
    with open(ROOT / "analysen" / "szenarien" / "out" / "t19_szenarien.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter=";"))
    n = 0
    for row in rows:
        s = row.get("szenario", "").replace("B1-", "")
        if s in ("a", "b", "c") and row.get("jahr", "").isdigit() and int(row["jahr"]) in J:
            soll = float(row["ergebnis"])
            ist = M["SZ"][s][int(row["jahr"])]["ERG"]
            pruefe(f"B1-{s} {row['jahr']}", abs(soll - ist) < 0.01, f"{ist:.3f} ≠ {soll:.3f}")
            n += 1
    pruefe("Gegenprobe B1 gefunden", n >= 15, f"nur {n} Zeilen")
    # Best Case B unter 2 % ohne Punkte = best_case() des Modells
    bc = M["best_case"](BEST_B, 0.02, "a")
    zp0 = zielpaket("a", pkt=0)
    for j in J:
        pruefe(f"Best Case B {j}", abs(bc[j] - zp0[j]) < 1e-6, f"{zp0[j]:.3f} ≠ {bc[j]:.3f}")


# ------------------------------------------------------------------ Grafik: Empfindlichkeit (Balken nach links/rechts)
def b1_mit_verbesserung(s, verbesserung):
    """B1-s mit einer Verbesserung je Jahr ab 2028; Kassenkreditzins wird exakt mitgerechnet (weniger Mehrfehlbetrag)."""
    out, mehr = {}, 0.0
    for j in J:
        ohne_zins = M["SZ"][s][j]["ERG"] + M["SZ"][s][j]["ZINS"]
        e = ohne_zins + verbesserung.get(j, 0.0) - M["zins_kk"](j, mehr, ohne_zins + verbesserung.get(j, 0.0))
        mehr += M["erg_b0"](j) - e
        out[j] = e
    return out


def abschlussrechnung():
    """Bausteine für den späteren Wasserfall „Lücke 2032 und was sie schließt“ (nach Teil D)."""
    out = {"einheit": "Mio. EUR", "kennzeichnung": "[M]",
           "hinweis": "Lücke = Ergebnis 2032 der korrigierten Planung (Ziel: ≥ 0). Maßnahmen aus Teil D mit ihrer Wirkung 2032 (nominal) einsetzen; "
                      "die Zinsentlastung kommt hinzu (je 1 Mio. Wirkung 2032 siehe unten). "
                      "Preisstand nach DOKUPRAXIS §13: Wirkung 2032 nominal, Pfad davor 1,035^(Jahr−2032).",
           "szenarien": {}}
    for s in "abc":
        eins = b1_mit_verbesserung(s, {j: PREIS13 ** (j - 2032) for j in J})   # 1 Mio. Wirkung 2032, davor mit Preisfaktor (§13)
        zehn = b1_mit_verbesserung(s, {j: 10 * M["punkt"](s, j) for j in J})
        out["szenarien"][s] = {
            "luecke_2032": r(M["SZ"][s][2032]["ERG"]),
            "mio_je_hebesatzpunkt_2032": r(M["punkt"](s, 2032)),
            "kreisumlage_10_punkte_ab_2028_wirkung_2032": r(zehn[2032] - M["SZ"][s][2032]["ERG"]),
            "je_1_mio_wirkung_2032_inkl_zins": r(eins[2032] - M["SZ"][s][2032]["ERG"], 3),
        }
    return out


def grafik_spannen(spannen, titel, beschreibung, pid, n):
    """Je Annahme ein Balken von der ungünstigen (orange) zur günstigen Abweichung (blau) um 0."""
    h = 40 + 40 * len(spannen) + 50
    svg = g.Svg(titel, beschreibung, b=900, h=h)
    links, rechts, oben = 330, 860, 30
    vmax = max(max(abs(z["schlecht"]), abs(z["gut"] or 0)) for z in spannen)
    schritt = g.schritt_fuer(0, vmax)
    grenze = -(-(vmax * 1.2) // schritt) * schritt
    mitte = (links + rechts) / 2
    x = lambda v: mitte + (rechts - links) / 2 * v / grenze
    unten = oben + 40 * len(spannen)
    t = -grenze
    while t <= grenze + 1e-9:
        svg.linie(x(t), oben - 4, x(t), unten, g.RASTER)
        svg.text(x(t), unten + 14, g.de(t, 0, vz=t != 0), 11, g.GEDAEMPFT, "middle")
        t += schritt
    svg.linie(x(0), oben - 6, x(0), unten, g.TEXT, 1.2)
    svg.text(rechts, unten + 30, "Veränderung des Ergebnisses 2032 in Mio. EUR", 11, g.GEDAEMPFT, "end")
    for i, z in enumerate(spannen):
        yy = oben + i * 40
        svg.text(links - 10, yy + 16, z["name"], 12, g.TEXT, "end", 600)
        svg.text(links - 10, yy + 31, z["spanne"], 10.5, g.GEDAEMPFT, "end")
        for v, farbe in ((z["schlecht"], g.SCHLECHT), (z["gut"], g.GUT)):
            if not v:
                continue
            svg.rect(min(x(0), x(v)), yy + 8, abs(x(v) - x(0)), 18, farbe, rx=0)
            svg.text(x(v) + (5 if v > 0 else -5), yy + 21, g.de(v, 1, vz=True), 11.5, g.TEXT,
                     "start" if v > 0 else "end", 600)
    svg.schreibe(ZIEL / "grafiken" / f"{pid}_{n}.svg")


def main():
    zuruecksetzen()
    gegenproben()
    basis = kennzahlen("a")
    zeilen = rechne_varianten(basis)
    zuruecksetzen()
    A = M["A"]
    d = {z["variante"]: z["delta_erg_2032"] for z in zeilen}
    # Seit 24.12.2026 gilt das Realszenario nach Methode B0: dieselben Varianten auf B0 aus T19 (t19_abschluss_d.json,
    # empfindlichkeit_b0); die eigene Rechnung auf B1-a bleibt nur Gegenprobe der Variantenlogik.
    b0 = json.loads((ROOT / "analysen" / "szenarien" / "out" / "t19_abschluss_d.json").read_text(encoding="utf-8"))
    d_b0 = {z["variante"]: z["delta_erg_2032"] for z in b0["empfindlichkeit_b0"]["zeilen"]}
    fehlt = [k for k in d if k not in d_b0 and not k.startswith("Gebühren")]
    pruefe("Varianten B0 vollständig", not [k for k in fehlt if "Kassenkredit" in k or "Blöcke" in k or "Einnahmen" in k
                                            or "Leuna ab 2030" in k or "Jugendhilfe" in k], fehlt)
    d.update(d_b0)
    spannen = [
        {"name": "Kostenwachstum insgesamt", "spanne": "Personal, Jugend, Soziales je ±1 Prozentpunkt",
         "schlecht": d["alle drei Blöcke 1 Prozentpunkt schneller"], "gut": d["alle drei Blöcke 1 Prozentpunkt langsamer"]},
        {"name": "Einnahmeentwicklung", "spanne": "Leuna −20 Mio. Gewerbesteuer, übrige Gemeinden −5 %",
         "schlecht": d["Einnahmen c: wie b, übrige Gemeinden −5 %"], "gut": None},
        {"name": "Kreisumlage aus Leuna ab 2030", "spanne": "5 Mio. EUR weniger / mehr als 23,3 Mio. EUR",
         "schlecht": d["Kreisumlage Leuna ab 2030 5 Mio. niedriger"], "gut": d["Kreisumlage Leuna ab 2030 5 Mio. höher"]},
        {"name": "Jugendhilfe", "spanne": "1 Prozentpunkt mehr / weniger Wachstum",
         "schlecht": d["Jugendhilfe (TH 07) wächst 1 Prozentpunkt schneller"],
         "gut": d["Jugendhilfe (TH 07) wächst 1 Prozentpunkt langsamer"]},
        {"name": "Zins für Kassenkredite", "spanne": "5 % / 2 % statt 3 %",
         "schlecht": d["Kassenkreditzins 5 % statt 3 %"], "gut": d["Kassenkreditzins 2 % statt 3 %"]},
    ]
    grafik_spannen(spannen, "Mehr Kostenwachstum und schwächere Einnahmen verschieben das Ergebnis 2032 am stärksten",
                   "Spanne der Wirkung auf das Ergebnis 2032 je Annahme, ohne Maßnahmen", "6-00", 1)
    rb0 = b0["realszenario_b0_2032"]
    gemeinsam = {"bezug_b1_a": {k: r(v) if isinstance(v, float) else v for k, v in basis.items()},
                 "bezug_b0": {"erg_2032": r(rb0["ergebnis"]), "ek_2032": r(rb0["ek"]), "kk_2032": r(rb0["kk"])},
                 "kennzeichnung": "[M] Realszenario nach Methode B0 ohne Maßnahmen (T19 empfindlichkeit_b0); "
                                  "je Variante genau eine Annahme verändert"}
    g.speichere(ZIEL, "6-00", {**gemeinsam, "fuenf_annahmen": spannen,
                               "ek_negativ_ab_in_allen_varianten": sorted({z["ek_negativ_ab"] for z in zeilen}),
                               "uebrige_bereiche_nach_plan": d["übrige Bereiche wie Plan statt Trend"],
                               "trendbasis_2021_2025": d["Trendbasis 2021–2025 statt 2020–2025"],
                               "einnahmen_b": d["Einnahmen b: Leuna dauerhaft −20 Mio. Gewerbesteuer"]},
                erzeugt_von=VON)
    g.speichere(ZIEL, "6-01", {**gemeinsam,
                               "fuenf_annahmen": spannen,
                               "trend_pct": {k: r(v * 100) for k, v in M["RATE"].items()},
                               "leuna_ku_ab2030": r(A["leuna_ku_ab2030_a"]),
                               "zins_kassenkredit_pct": A["zins_kassenkredit"] * 100,
                               "zins_b1_a_2032": r(M["SZ"]["a"][2032]["ZINS"]),
                               "regeln_realszenario_b0": b0["realszenario_b0_regeln"]["regel_ab_2027"],
                               "einmaleffekte_2032_b0": b0["realszenario_b0_regeln"]["einmaleffekte_2032_je_block"],
                               "zins_b0_2032": r(b0["realszenario_b0_jahre"]["jahre"]["2032"]["zinsen_kk_jahresmittel"]),
                               "einnahmen_b": d["Einnahmen b: Leuna dauerhaft −20 Mio. Gewerbesteuer"],
                               "rueckrechnung_trend_2020_2023_auf_2025": rueckrechnung(),
                               "vergleich_plan_real": vergleich_plan_real()},
                erzeugt_von=VON)   # 6-01.json liest auch erzeuge_einleitung_12.py (Teil 1, 1-02)
    g.speichere(ZIEL, "6-ANHANG", {**gemeinsam,
                               "empfindlichkeit": zeilen,
                               "trend_pct": {k: r(v * 100) for k, v in M["RATE"].items()},
                               "trend_uebrige_mio_je_jahr": r(M["LIN_NSR"]),
                               "trend_2021_2025_pct": {b: r(M["cagr"](M["B"][2021][b], M["B"][2025][b], 4) * 100)
                                                       for b in ("PERS", "NS07", "NS06")},
                               "rueckrechnung_trend_2020_2023_auf_2025": rueckrechnung(),
                               "bloecke_ist": {j: {k: r(v) for k, v in M["B"][j].items()} for j in range(2020, 2026)},
                               "belege_bloecke": belege_bloecke(),
                               "fehlbetrag_2027_plan": r(M["erg_b0"](2027)),
                               "ausgleichspfad": {j: r(M["pfad_ziel"](j)) for j in range(2027, 2033)},
                               "leuna_ku_reihe": {j: r(M["leu"][j][0]) for j in range(2019, 2028)},
                               "leuna_ku_2028": A["leuna_ku_2028"], "leuna_ku_2028_leunaplan": A["leuna_ku_2028_leunaplan"],
                               "leuna_ku_2029": A["leuna_ku_2029"], "leuna_ku_ab2030": r(A["leuna_ku_ab2030_a"]),
                               "leuna_minus_b": r(A["leuna_gewst_minus_b"] * A["ku_je_gewst"]),
                               "uebrige_wachstum_pct": r(A["wachstum_uebrige19"] * 100),
                               "gebuehren_basis_ist2025": r(geb_basis),
                               "stellen": {j: {"stellen": s[0], "besetzt": s[1]} for j, s in M["STELLEN"].items()},
                               "stellen_2027_ueber_2022": r(SICHER["ziel_abbau"], 1),
                               "abgaenge_kumuliert": {2027 + n: r(M["abgaenge_kum"](n), 1) for n in range(1, 6)},
                               "abgaenge_regel": "Altersabgänge HH2027_T1 S. 41 + 2 % sonstige Abgänge [E], ohne Fallsteuerung HzE (Vorgabe 21.12.2026)",
                               "sonstige_abgaenge_je_jahr": r(A["sonstige_abgaenge"] * (M["BES27"] - M["BES_AUSGENOMMEN"]), 1),
                               "besetzt_ohne_fallsteuerung": r(M["BES27"] - M["BES_AUSGENOMMEN"], 1),
                               "zins_b1_a": {j: r(M["SZ"]["a"][j]["ZINS"]) for j in J},
                               "basis_echte_pflicht_ist2025": r(M["basis_pflicht"]),
                               "echte_pflicht_produkte": len(M["ECHTE_PFLICHT"]),
                               "eigenkapital_ende_2025": M["EK_2025"], "haushaltsreste_2025": M["HH_RESTE_2025"],
                               "umlagegrundlagen_2027": r(M["UMLAGEGRUNDLAGEN_2027"]),
                               "mio_je_hebesatzpunkt_b1_a": {j: r(M["punkt"]("a", j)) for j in J},
                               "belege": {"eigenkapital_ende_2025": "HH2027_T1 S. 22",
                                          "haushaltsreste_2025": "HH2027_T1 S. 92",
                                          "umlagegrundlagen_2027": "HH2027_ANL3 S. 3",
                                          "stellen": "HH2025_T1 S. 33; HH2027_T1 S. 38",
                                          "leuna_ku_2028": "Schreiben der Kreisverwaltung vom 07.12.2026",
                                          "leuna_ku_2029": "Haushaltsplanung Stadt Leuna (Steuerjahr 2027)"}},
                erzeugt_von=VON)
    zahlen = modellzahlen()
    zahlen["abschlussrechnung"] = abschlussrechnung()
    g.speichere(ZIEL, "6-ZAHLEN", zahlen, erzeugt_von=VON)
    if FEHLER:
        print("Gegenproben gescheitert:\n  " + "\n  ".join(FEHLER))
        sys.exit(1)
    print(f"Teil 6: {len(zeilen)} Varianten, Bezug B1-a 2032 {basis['erg_2032']:.1f}, EK Ende 2032 {basis['ek_2032']:.1f}")


if __name__ == "__main__":
    main()
