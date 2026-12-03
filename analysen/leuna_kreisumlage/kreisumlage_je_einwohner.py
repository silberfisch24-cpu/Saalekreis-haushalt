"""Kreisumlage je Einwohner 2019-2027 je Gemeinde mit Plausibilitätsprüfung (Thread T7, Vorgabe Christian 03.12.2026, D6).

Einwohner: Tabelle „Gemeinden / Verbandsgemeinden im Landkreis Saalekreis“ im Vorbericht des jeweiligen Haushalts
(Seite 7 der Textfassung bzw. die PDF-Seite mit dieser Tabelle). Anlage 3 und ihre Anhänge enthalten keine einheitliche
Einwohnertabelle je Gemeinde (nur verstreute Einzelangaben der Gemeinden mit verschiedenen Stichtagen).
Regel: Kreisumlage des Jahres t / Einwohner laut Haushalt des Jahres t; für 2019 der Haushalt 2020.

Aufruf aus dem Repo-Root (nach zeitreihe_kreisumlage.py):
    python3 -I analysen/leuna_kreisumlage/kreisumlage_je_einwohner.py
Ausgabe: analysen/leuna_kreisumlage/kreisumlage_je_einwohner.csv, kreisumlage_je_einwohner.json
"""
import csv
import json
import re
import statistics
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

# Name in der Kreisumlage-Reihe -> Suchtext in der Einwohnertabelle
NAMEN = {
    "Bad Dürrenberg": "Bad Dürrenberg", "Bad Lauchstädt": "Bad Lauchstädt", "Barnstädt": "Barnstädt",
    "Braunsbedra": "Braunsbedra", "Farnstädt": "Farnstädt", "Kabelsketal": "Kabelsketal", "Landsberg": "Landsberg",
    "Leuna": "Leuna", "Wettin-Löbejün": "Wettin-Löbejün", "Merseburg": "Merseburg",
    "Mücheln (Geiseltal)": "Mücheln (Geiseltal)", "Nemsdorf-Göhrendorf": "Nemsdorf-Göhrendorf",
    "Obhausen": "Obhausen", "Petersberg": "Petersberg", "Querfurt": "Querfurt", "Salzatal": "Salzatal",
    "Schkopau": "Schkopau", "Schraplau": "Schraplau, Stadt", "Steigra": "Steigra", "Teutschenthal": "Teutschenthal",
}

# Haushalt -> (dokument_id, Seite, Datei, Art)
QUELLEN_EW = {
    2020: ("REG_2020_HH_Plan_Textfassung", "Teil I 7", "raw/text/2020_HH-Plan_Textfassung.txt", "txt"),
    2021: ("REG_2021_Entwurf_HH_Plan_Textfassung", "7", "raw/text/2021_Entwurf_HH-Plan_Textfassung.txt", "txt"),
    2022: ("raw/text/2022_plan.txt (Teilextrakt)", "7", "raw/text/2022_plan.txt", "txt"),
    2023: ("raw/text/2023_plan.txt (Teilextrakt)", "7", "raw/text/2023_plan.txt", "txt"),
    2024: ("REG_2024_Beschluss_HH_Plan_Kurzfassung", None, "raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf", "pdf"),
    2025: ("REG_2025_Beschluss_HH_Plan_Teil_I", None, "raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf", "pdf"),
    2026: ("REG_2026_Beschluss_HH_Plan_Teil_I", None, "raw/pdf/2026_Beschluss_HH-Plan_Teil-I.pdf", "pdf"),
    2027: ("HH2027_T1", None, "raw/pdf/2027_Vorlage_HH-Plan_Teil-I.pdf", "pdf"),
}
JAHR_ZU_HH = {2019: 2020, 2020: 2020, 2021: 2021, 2022: 2022, 2023: 2023, 2024: 2024, 2025: 2025, 2026: 2026, 2027: 2027}


def tabelle_text(text):
    """Einwohner je Gemeinde, Kreissumme und Stichtag aus dem Text der Tabelle."""
    ew = {}
    for k, such in NAMEN.items():
        m = re.search(re.escape(such) + r"\s+([\d.]+)\s+[\d,]+\s+[\d,]+", text)
        ew[k] = int(m.group(1).replace(".", ""))
    summe = int(re.search(r"Saalekreis\s+([\d.]{7})\s+[\d.,]+\s+[\d,]+", text).group(1).replace(".", ""))
    stichtag = re.search(r"Einwohner zum (\d\d\.\d\d\.\d{4})", text).group(1)
    return ew, summe, stichtag


def lies_ew(hh):
    dok, seite, datei, art = QUELLEN_EW[hh]
    if art == "txt":
        t = (ROOT / datei).read_text(encoding="utf-8")
        k = t.index("Körperschaft Mitgliedsgemeinden Einwohner")
        return (*tabelle_text(t[k:k + 3000]), dok, seite)
    with pdfplumber.open(ROOT / datei) as p:
        for i in range(2, 15):
            t = p.pages[i].extract_text() or ""
            if "Mitgliedsgemeinden" in t and "Leuna" in t:
                return (*tabelle_text(t), dok, str(i + 1))
    raise ValueError(hh)


def main():
    ku = {}
    with open(OUT / "zeitreihe_kreisumlage_gemeinden.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ku[(int(r["jahr"]), r["gemeinde"])] = float(r["kreisumlage_eur"])
    ew_hh, pruef = {}, []
    for hh in QUELLEN_EW:
        ew, summe, stichtag, dok, seite = lies_ew(hh)
        # Kreissumme = 20 Gemeinden (die Tabelle führt den Verband zusätzlich als Zwischensumme)
        delta = sum(ew.values()) - summe
        pruef.append(f"HH {hh}: Einwohner zum {stichtag}, Summe 20 Gemeinden {sum(ew.values()):,} / Saalekreis {summe:,} / Δ {delta}")
        ew_hh[hh] = (ew, summe, stichtag, dok, seite)

    zeilen, je_jahr = [], {}
    for jahr in range(2019, 2028):
        ew, summe, stichtag, dok, seite = ew_hh[JAHR_ZU_HH[jahr]]
        werte = {}
        for g in NAMEN:
            werte[g] = ku[(jahr, g)] / ew[g]
            zeilen.append([jahr, g, round(ku[(jahr, g)]), ew[g], stichtag, dok, seite, round(werte[g], 2)])
        ohne_leuna = [werte[g] for g in NAMEN if g != "Leuna"]
        ku_ges = sum(ku[(jahr, g)] for g in NAMEN)
        je_jahr[jahr] = {
            "kreis_je_ew": round(ku_ges / sum(ew.values()), 2),
            "uebrige19_je_ew": round((ku_ges - ku[(jahr, "Leuna")]) / (sum(ew.values()) - ew["Leuna"]), 2),
            "leuna_je_ew": round(werte["Leuna"], 2),
            "median_19": round(statistics.median(ohne_leuna), 2),
            "min_19": min((round(v, 2), g) for g, v in werte.items() if g != "Leuna"),
            "max_19": max((round(v, 2), g) for g, v in werte.items() if g != "Leuna"),
            "leuna_faktor_median": round(werte["Leuna"] / statistics.median(ohne_leuna), 1),
            "einwohner_stichtag": stichtag,
        }

    # Plausibilität: (a) Niveau > 2 x Median der übrigen 19 im Jahr; (b) Veränderung zum Vorjahr je Einwohner > ±25 %
    w = {(r[0], r[1]): r[7] for r in zeilen}
    auffaellig = []
    for jahr in range(2019, 2028):
        med = je_jahr[jahr]["median_19"]
        for g in NAMEN:
            if w[(jahr, g)] > 2 * med:
                auffaellig.append({"jahr": jahr, "gemeinde": g, "regel": "Niveau > 2 x Median", "je_ew": w[(jahr, g)], "median": med})
            if jahr > 2019:
                v = w[(jahr, g)] / w[(jahr - 1, g)] - 1
                if abs(v) > 0.25:
                    auffaellig.append({"jahr": jahr, "gemeinde": g, "regel": "Vorjahr > ±25 %", "je_ew": w[(jahr, g)],
                                       "vorjahr": w[(jahr - 1, g)], "veraenderung_pct": round(100 * v, 1)})

    with open(OUT / "kreisumlage_je_einwohner.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["jahr", "gemeinde", "kreisumlage_eur", "einwohner", "einwohner_stichtag", "einwohner_dokument_id",
                     "einwohner_seite", "kreisumlage_je_einwohner_eur"])
        wr.writerows(zeilen)
    (OUT / "kreisumlage_je_einwohner.json").write_text(
        json.dumps({"je_jahr": je_jahr, "auffaellig": auffaellig, "pruefungen": pruef}, ensure_ascii=False, indent=1),
        encoding="utf-8")

    print(*pruef, sep="\n")
    print("Jahr  Kreis/EW  übrige19/EW  Leuna/EW  Median19  Faktor  Min19 / Max19")
    for j, r in je_jahr.items():
        print(j, r["kreis_je_ew"], r["uebrige19_je_ew"], r["leuna_je_ew"], r["median_19"], r["leuna_faktor_median"],
              r["min_19"], r["max_19"], r["einwohner_stichtag"])
    print("Auffällig:")
    for a in auffaellig:
        print(" ", a)


if __name__ == "__main__":
    main()
