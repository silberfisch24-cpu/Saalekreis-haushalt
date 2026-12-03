"""Zeitreihe Kreisumlage 2019-2027 je Gemeinde und Umlagegrundlagen (Thread T7, Nachtschicht 03./04.12.2026).

Liest die Kreisumlage-Tabellen je Gemeinde aus den Vorberichten 2021/2023 (Textfassungen) und den
Anlagen 3 (Abwägung Kreisumlage) 2024-2027 (PDF mit Textebene), prüft jede Spalte gegen die gedruckte
Summe und rechnet die festgesetzte Kreisumlage aus den Umlagegrundlagen und den Hebesätzen nach.

Aufruf aus dem Repo-Root:  python3 -I analysen/leuna_kreisumlage/zeitreihe_kreisumlage.py
Ausgabe: analysen/leuna_kreisumlage/zeitreihe_kreisumlage_gemeinden.csv
         analysen/leuna_kreisumlage/zeitreihe_kreisumlage.json
"""
import csv
import json
import re
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

GEMEINDEN = [
    "Bad Dürrenberg", "Bad Lauchstädt", "Barnstädt", "Braunsbedra", "Farnstädt", "Kabelsketal",
    "Landsberg", "Leuna", "Wettin-Löbejün", "Merseburg", "Mücheln (Geiseltal)", "Nemsdorf-Göhrendorf",
    "Obhausen", "Petersberg", "Querfurt", "Salzatal", "Schkopau", "Schraplau", "Steigra", "Teutschenthal",
]
ZAHL = r"-?[\d.]+(?:,\d+)?"


def z(s):
    """Deutsche Zahl -> float."""
    return float(s.replace(".", "").replace(",", "."))


# ---------------------------------------------------------------- Quellen je Spalte
# (Jahr, Art, dokument_id, Seite, Leser, Spaltenindex, gedruckte Summe)
def lies_text_2021():
    """Entwurf HH 2021, Vorbericht S. 26: Festsetzung 2019, Festsetzung 2020, Orientierung 2021, Differenz."""
    t = (ROOT / "raw/text/2021_Entwurf_HH-Plan_Textfassung.txt").read_text(encoding="utf-8").splitlines()
    rows = []
    for line in t[741:792]:
        m = re.match(rf"^(.+?) ({ZAHL}) ({ZAHL}) ({ZAHL}) ({ZAHL})\s*$", line.strip())
        if m and re.search(r"[A-Za-zÄÖÜäöü]", m.group(1)):
            rows.append([z(m.group(i)) for i in range(2, 6)])
    summe = next(l for l in t[741:792] if l.strip().startswith("99.664.136"))
    return rows, [z(x) for x in summe.split()]


def lies_text_2023():
    """HH-Plan 2023 (Teilextrakt), Vorbericht S. 25: Festsetzung 2021, Festsetzung 2022, Planung 2023, Differenz."""
    t = (ROOT / "raw/text/2023_plan.txt").read_text(encoding="utf-8").splitlines()
    line = t[754]  # Zeile 755, Tabelle in einer Zeile
    rows = []
    for m in re.finditer(rf"([A-Za-zÄÖÜäöü][^\d]*?) ({ZAHL}) ({ZAHL}) ({ZAHL}) ({ZAHL})(?= [A-ZÄÖÜ]|$)", line):
        rows.append([z(m.group(i)) for i in range(2, 6)])
    summe = [z(x) for x in t[756].split()]  # Zeile 757
    return rows, summe


def lies_pdf(datei, n_zahlen=3):
    """Anl. 3 S. 3: Tabelle je Gemeinde (Name + 3 Zahlen), Summenzeile mit 'gesamt'/'Kreisumlage'."""
    with pdfplumber.open(ROOT / "raw/pdf" / datei) as p:
        t = p.pages[2].extract_text().splitlines()
    rows, summe = [], None
    for line in t:
        m = re.match(rf"^(.*?)\s?({ZAHL}) ({ZAHL}) ({ZAHL})\s*$", line.strip())
        if not m:
            continue
        name = m.group(1)
        if re.search(r"gesamt|^Kreisumlage", name):
            summe = [z(m.group(i)) for i in range(2, 5)]
        elif re.search(r"[A-Za-zÄÖÜäöü]", name) and not re.search(r"SKZ|Schlüssel|Grundsteuer", name):
            rows.append([z(m.group(i)) for i in range(2, 5)])
    return rows, summe


QUELLEN = [
    # jahr, art, dokument_id, seite, rows/summe-Funktion, spalte
    (2019, "Festsetzung", "REG_2021_Entwurf_HH_Plan_Textfassung", 26, "t2021", 0),
    (2020, "Festsetzung", "REG_2021_Entwurf_HH_Plan_Textfassung", 26, "t2021", 1),
    (2021, "Festsetzung", "raw/text/2023_plan.txt (Teilextrakt)", 25, "t2023", 0),
    (2022, "Festsetzung", "raw/text/2023_plan.txt (Teilextrakt)", 25, "t2023", 1),
    (2023, "Festsetzung", "REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage", 3, "a2024", 0),
    (2024, "Festsetzung", "REG_2025_Beschluss_Anl3_Abwaegung_Kreisumlage", 3, "a2025", 0),
    (2025, "Festsetzung", "REG_2026_Beschluss_Anl3_Abwaegung_Kreisumlage", 3, "a2026", 1),
    (2026, "Festsetzung", "HH2027_ANL3", 3, "a2027", 1),
    (2027, "Planung", "HH2027_ANL3", 3, "a2027", 0),
]

# Umlagegrundlagen (festgesetzte SKZ des Umlagejahres = Steuerkraft t-2, Schlüsselzuweisungen t-1)
# Reihenfolge: GrSt A, GrSt B, GewSt, ESt-Anteil, USt-Anteil, Zuweisung Ausgleich weiterer Steuerausfälle, SZW
GRUNDLAGEN = {
    2019: ((2582561, 19910105, 119654289, 55279204, 11370245, 0, 23772945), "REG_2021_Entwurf_HH_Plan_Textfassung", 25),
    2020: ((2534896, 20024682, 109086796, 58563663, 13148724, 0, 22585931), "raw/text/2022_plan.txt (Teilextrakt)", 28),
    2021: ((2485439, 20296468, 99508573, 61276533, 14625366, 0, 22605801), "raw/text/2023_plan.txt (Teilextrakt)", 24),
    2022: ((2480798, 21169542, 113934606, 60461178, 16333367, 0, 22532798), "REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage", 2),
    2023: ((2492997, 21052918, 89232413, 62073717, 16027415, 3089829, 25061694), "REG_2025_Beschluss_Anl3_Abwaegung_Kreisumlage", 2),
    2024: ((2541937, 21248440, 127192678, 62902714, 14744002, 0, 23141910), "REG_2026_Beschluss_Anl3_Abwaegung_Kreisumlage", 3),
    2025: ((2524009, 21235398, 270303528, 70403714, 14831790, 0, 27553426), "HH2027_ANL3", 3),
    2026: ((2451751, 21692686, 146410515, 72678692, 14619354, 0, -3643109), "HH2027_ANL3", 3),
    2027: ((1663674, 17221443, 155871195, 77920390, 15453271, 0, 19196419), "HH2027_ANL3", 3),
}
# Hebesätze seit 2011 unverändert (REG_2024_Beschluss_Anl3_Abwaegung_Kreisumlage S. 2; HH2027_T1 S. 9).
# Für die „Zuweisung zum Ausgleich weiterer Steuerausfälle“ (nur Umlagejahr 2023) nennt kein Dokument einen Satz;
# 41 v. H. ist eine Annahme von T7, die die Festsetzung 2023 auf 10 EUR genau trifft (45 v. H. wichen um 123.603 EUR ab).
SAETZE = (0.41, 0.41, 0.45, 0.41, 0.41, 0.41, 0.39)


def main():
    leser = {
        "t2021": lies_text_2021(),
        "t2023": lies_text_2023(),
        "a2024": lies_pdf("2024_Beschluss_Anl3_Abwaegung-Kreisumlage.pdf"),
        "a2025": lies_pdf("2025_Beschluss_Anl3_Abwaegung-Kreisumlage.pdf"),
        "a2026": lies_pdf("2026_Beschluss_Anl3_Abwaegung-Kreisumlage.pdf"),
        "a2027": lies_pdf("2027_Vorlage_Anl3_Abwaegung-Kreisumlage.pdf"),
    }
    for k, (rows, summe) in leser.items():
        assert len(rows) == 20, (k, len(rows))
        assert summe is not None, k

    reihe, csvrows, pruef = [], [], []
    for jahr, art, dok, seite, k, sp in QUELLEN:
        rows, summe = leser[k]
        werte = [r[sp] for r in rows]
        s_ber, s_druck = sum(werte), summe[sp]
        pruef.append(f"{jahr} {art}: Summe Gemeinden {s_ber:,.2f} / gedruckt {s_druck:,.2f} / Δ {s_ber - s_druck:,.2f}")
        assert abs(s_ber - s_druck) < 5, (jahr, s_ber, s_druck)
        g, gdok, gseite = GRUNDLAGEN[jahr]
        nach = sum(a * b for a, b in zip(g, SAETZE))
        leuna = werte[GEMEINDEN.index("Leuna")]
        reihe.append({
            "jahr": jahr, "art": art, "kreisumlage_gesamt": round(s_druck), "leuna": round(leuna),
            "uebrige_19": round(s_druck - leuna), "anteil_leuna_pct": round(100 * leuna / s_druck, 1),
            "grundlage_gewst": g[2], "grundlage_szw": g[6], "grundlagen_gesamt": sum(g),
            "nachrechnung": round(nach), "nachrechnung_delta": round(nach - s_druck),
            "beleg_kreisumlage": f"{dok} S. {seite}", "beleg_grundlagen": f"{gdok} S. {gseite}",
        })
        for name, w in zip(GEMEINDEN, werte):
            csvrows.append([jahr, art, name, round(w, 2), dok, seite])

    with open(OUT / "zeitreihe_kreisumlage_gemeinden.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["jahr", "art", "gemeinde", "kreisumlage_eur", "dokument_id", "seite"])
        w.writerows(csvrows)

    # Veränderung je Gemeinde 2019 -> 2026 (Festsetzungen) ohne Leuna
    def wert(j, n):
        return next(r[3] for r in csvrows if r[0] == j and r[2] == n)
    veraenderung = {n: round(wert(2026, n) - wert(2019, n)) for n in GEMEINDEN}
    steigend = sorted([n for n in GEMEINDEN if n != "Leuna" and veraenderung[n] > 0])

    erg = {"reihe": reihe, "pruefungen": pruef,
           "veraenderung_2019_2026_je_gemeinde": veraenderung,
           "uebrige_mit_anstieg_2019_2026": len(steigend)}
    (OUT / "zeitreihe_kreisumlage.json").write_text(json.dumps(erg, ensure_ascii=False, indent=1), encoding="utf-8")

    print("Jahr  Art          gesamt        Leuna      übrige19  Anteil  GewSt-Grundl.   SZW-Grundl.  Nachr.Δ")
    for r in reihe:
        print(f"{r['jahr']}  {r['art']:<11} {r['kreisumlage_gesamt']:>12,} {r['leuna']:>12,} {r['uebrige_19']:>12,}"
              f" {r['anteil_leuna_pct']:>5}% {r['grundlage_gewst']:>14,} {r['grundlage_szw']:>13,} {r['nachrechnung_delta']:>6}")
    print(*pruef, sep="\n")
    print("Übrige Gemeinden mit höherer Kreisumlage 2026 als 2019:", len(steigend), "von 19")
    print({n: v for n, v in sorted(veraenderung.items(), key=lambda x: x[1])})


if __name__ == "__main__":
    main()
