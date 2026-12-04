"""Zeitreihe Musikschulen 2021–2030 (T14): Stellen, Schüler, Kosten, Zuschussbedarf und Werte je Schüler.

Regel (Christian, 05.12.2026): je Jahr das Ist, wo vorhanden, sonst der Plan.
- 2021 Ist und 2022 Ansatz aus dem Haushalt 2023 (raw/pdf/2023_Beschluss_HH-Plan.pdf, Textebene mit pdfplumber)
- 2023 Ist aus HH 2025, 2024 Ist aus HH 2026 (db/haushalt_2025.sqlite, db/haushalt_2026.sqlite)
- 2025 Ist, 2026 Ansatz, 2027 Plan, 2028–2030 Finanzplanung aus HH 2027 (db/haushalt.sqlite)
- Stellen = Personaleinsatz in VbE laut Produktblatt; das ist immer ein Planwert für das Planjahr des jeweiligen Haushalts
  (2023, 2025, 2026, 2027). Für die übrigen Jahre weist kein Plan im Repo einen Wert aus.
Kosten = ordentliche Aufwendungen (Zeile 17) + Aufwendungen aus internen Leistungsbeziehungen (Zeile 24).
Zuschussbedarf = negatives Ergebnis (Zeile 25). Je-Schüler-Werte sind eigene Rechnungen [R].

Aufruf aus dem Repo-Root: python3 -I analysen/aufgabenart/freiwillig/erzeuge_musikschulen.py
"""
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "musikschulen_reihe.csv"
PRODUKTE = {"26311": "Merseburg", "26312": "Querfurt", "26313": "Halle"}
HH2023 = ROOT / "raw/pdf/2023_Beschluss_HH-Plan.pdf"
# Seiten im HH 2023 (Druckseite = PDF-Seite): Kennzahlen/VbE, Teilergebnisplan Zeile 17/24/25
S2023 = {"26311": (449, 451), "26312": (452, 455), "26313": (456, 458)}  # (Kennzahlseite, letzte Seite Teilergebnisplan)


def zahl(s):
    s = s.replace("­", "-").replace("­", "-")
    return float(s.replace(".", "").replace(",", "."))


def hh2023():
    import pdfplumber
    erg = {}
    with pdfplumber.open(HH2023) as pdf:
        for p, (s_k, s_e) in S2023.items():
            t = pdf.pages[s_k - 1].extract_text()
            vbe = re.search(r"(\d+,\d{3})\s*VbE", t)
            sch = re.search(r"^Schüler Anzahl ([\d.]+) ([\d.]+) ([\d.]+)", t, re.M)
            L = [l for s in range(s_k, s_e + 1) for l in pdf.pages[s - 1].extract_text().split("\n")]
            def zeile(prefix):
                for k, l in enumerate(L):
                    if l.startswith(prefix):
                        w = re.findall(r"[­-]?[\d.]+,\d{2}|[­-]?[\d.]+(?=\s|$)", L[k + 1])
                        return [zahl(x) for x in w]
                raise ValueError(f"{p}: {prefix} nicht gefunden auf S. {s_k}–{s_e}")
            z17, z24, z25 = zeile("17 = Ordentliche Aufwendungen"), zeile("24 - Aufwendungen aus internen"), zeile("25 = Ergebnis")
            for i, (jahr, art) in enumerate([(2021, "Ergebnis"), (2022, "Ansatz")]):
                erg[(p, jahr)] = dict(art=art, dok="HH2023", s_menge=s_k, s_geld=s_e,
                                      schueler=zahl(sch.group(1 + i)), kosten=z17[i] + z24[i], zuschuss=-z25[i])
            erg[(p, 2023, "vbe")] = (zahl(vbe.group(1)), "HH2023", s_k)
    return erg


def aus_db(db, dok, jahre):
    c = sqlite3.connect(ROOT / db)
    erg = {}
    for p in PRODUKTE:
        for jahr, art in jahre:
            w = {z: (b, s) for z, b, s in c.execute(
                "select zeile_nr, betrag_eur, seite from wert where dokument_id=? and produkt_nr=? and sachkonto is null "
                "and zeile_nr in (17,24,25) and jahr=? and art=?", (dok, p, jahr, art))}
            k = c.execute("select wert, seite from kennzahl where dokument_id=? and produkt_nr=? and kennzahl='Schüler' and jahr=? "
                          "and art=?", (dok, p, jahr, "Ergebnis" if art == "Ergebnis" else "Plan")).fetchone()
            if k is None and art == "Ergebnis":  # Kennzahl fehlt in der DB (HH2025 26313): erster Wert der Grundzahlen = Ist
                import pdfplumber
                pfad, s = c.execute("select d.datei, p.seite_von from produkt p, dokument d where p.produkt_nr=? and d.dokument_id=?",
                                    (p, dok)).fetchone()
                with pdfplumber.open(ROOT / pfad) as pdf:
                    m = re.search(r"^Schüler Anzahl ([\d.]+)", pdf.pages[s - 1].extract_text(), re.M)
                k = (zahl(m.group(1)), s)
            erg[(p, jahr)] = dict(art=art, dok=dok, s_menge=k[1], s_geld=w[25][1], schueler=k[0],
                                  kosten=w[17][0] + w[24][0], zuschuss=-w[25][0])
        v = c.execute("select personaleinsatz_vbe, haushaltsjahr, seite_von from produkt where produkt_nr=?", (p,)).fetchone()
        erg[(p, v[1], "vbe")] = (v[0], dok, v[2])
    return erg


def main():
    E = hh2023()
    E |= aus_db("db/haushalt_2025.sqlite", "HH2025_T1", [(2023, "Ergebnis")])
    E |= aus_db("db/haushalt_2026.sqlite", "HH2026_T1", [(2024, "Ergebnis")])
    E |= aus_db("db/haushalt.sqlite", "HH2027_T1", [(2025, "Ergebnis"), (2026, "Ansatz"), (2027, "Ansatz"),
                                                    (2028, "Finanzplanung"), (2029, "Finanzplanung"), (2030, "Finanzplanung")])
    rows = []
    for p, ort in PRODUKTE.items():
        for jahr in range(2021, 2031):
            r = E[(p, jahr)]
            v = E.get((p, jahr, "vbe"))
            rows.append(dict(produkt=p, schule=ort, jahr=jahr, wertart="Ist" if r["art"] == "Ergebnis" else
                             ("Finanzplanung" if r["art"] == "Finanzplanung" else "Plan"),
                             stellen_vbe=v[0] if v else "", stellen_beleg=f"{v[1]} S. {v[2]}" if v else "",
                             schueler=int(r["schueler"]), kosten_eur=round(r["kosten"], 2), zuschuss_eur=round(r["zuschuss"], 2),
                             kosten_je_schueler=round(r["kosten"] / r["schueler"], 2),
                             zuschuss_je_schueler=round(r["zuschuss"] / r["schueler"], 2),
                             dokument_id=r["dok"], seite_menge=r["s_menge"], seite_geld=r["s_geld"]))
    # Summe der drei Schulen [R]
    for jahr in range(2021, 2031):
        g = [x for x in rows if x["jahr"] == jahr]
        s = {k: sum(x[k] for x in g) for k in ("schueler", "kosten_eur", "zuschuss_eur")}
        vb = [x["stellen_vbe"] for x in g if x["stellen_vbe"] != ""]
        rows.append(dict(produkt="263", schule="Summe", jahr=jahr, wertart=g[0]["wertart"],
                         stellen_vbe=round(sum(vb), 3) if len(vb) == 3 else "", stellen_beleg="Summe [R]" if len(vb) == 3 else "",
                         schueler=s["schueler"], kosten_eur=round(s["kosten_eur"], 2), zuschuss_eur=round(s["zuschuss_eur"], 2),
                         kosten_je_schueler=round(s["kosten_eur"] / s["schueler"], 2),
                         zuschuss_je_schueler=round(s["zuschuss_eur"] / s["schueler"], 2),
                         dokument_id=g[0]["dokument_id"], seite_menge="", seite_geld=""))
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} Zeilen -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
