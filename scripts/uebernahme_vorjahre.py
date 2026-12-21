"""Übernahme der Produktdaten der Vorjahre 2020–2023 aus den Extraktoren in data/hhJJJJ (Vergleichbarkeit, 21.12.2026).

Schritt 1 – Extraktoren (je Dokument, Ausgabe in ein Arbeitsverzeichnis <ex>):
  python3 -I scripts/extract_stellenplan.py raw/pdf/2020_Beschluss_HH-Plan.pdf HH2020_HP <ex>/stellen_2020.csv
  python3 -I scripts/extract_stellenplan.py raw/pdf/2021_Beschluss_HH-Plan_Teil-I.pdf HH2021_T1 <ex>/stellen_2021.csv
  python3 -I scripts/extract_stellenplan.py raw/pdf/2022_Beschluss_HH-Plan.pdf HH2022_HP <ex>/stellen_2022.csv
  python3 -I scripts/extract_stellenplan.py raw/pdf/2023_Beschluss_HH-Plan.pdf HH2023_HP <ex>/stellen_2023.csv
  python3 -I scripts/extract_produkte.py raw/pdf/2020_Beschluss_HH-Plan.pdf HH2020_HP <ex>/kz_2020
  python3 -I scripts/extract_produkte.py raw/pdf/2021_Entwurf_HH-Plan_Teil-I-II.pdf HH2021_E <ex>/kz_2021
  python3 -I scripts/extract_produkte.py raw/pdf/2022_Entwurf_HH-Plan_Lesefassung.pdf HH2022_E <ex>/kz_2022
  python3 -I scripts/extract_produkte.py raw/pdf/2023_Beschluss_HH-Plan.pdf HH2023_HP <ex>/kz_2023
  python3 -I scripts/extract_plaene.py raw/pdf/2022_Entwurf_HH-Plan_Lesefassung.pdf HH2022_E <ex>/plaene_2022e.csv
Schritt 2 – dieses Skript: python3 -I scripts/uebernahme_vorjahre.py <ex>
  - stellenplan.csv 2020–2023: nur Teilstellenpläne („Anlage zum Teilplan“, bereich Teilplan; Gesamtstellenplan: T25).
    2020: S. 151 trägt keinen Produktkopf (Stellen Brandschutz/Leitstelle) → nicht zugeordnet, nicht übernommen.
  - kennzahlen.csv / kennzahlen_verworfen.csv 2020–2023; 2021 und 2022 aus den Entwürfen mit planstand „Entwurf“.
  - hh2022/plaene_entwurf.csv: Entwurf HH 2022, nur Ergebnis 2020 (vorläufiges Ist) und Ansatz 2021 (Vorjahresspalte),
    nur Produkt- und Kontoebene (Teilhaushalte gelten aus dem Beschluss HH2022_HP).
Danach: python3 -I scripts/build_db.py 2020 … 2023, python3 -I tests/plausi_vorjahre.py <jahr>.
"""
import csv, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENTWURF = {2021, 2022}
HINWEIS_2022E = {
    ("2020", "Ergebnis"): "vorläufiges Ist 2020 laut Entwurf HH 2022 (Lesefassung), vor Feststellung JA 2020; weicht vom JA 2020 ab",
    ("2021", "Ansatz"): "Ansatz 2021 (Vorjahresspalte) laut Entwurf HH 2022 (Lesefassung); im Beschluss HH 2021 nur Gesamt- "
                        "und Teilhaushaltsebene gedruckt"}


def lies(p):
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def schreib(p, rows, felder):
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=felder)
        w.writeheader()
        w.writerows(rows)
    print(f"{p.relative_to(ROOT)}: {len(rows)} Zeilen")


def main(ex):
    for j in (2020, 2021, 2022, 2023):
        d = ROOT / "data" / f"hh{j}"
        r = lies(ex / f"stellen_{j}.csv")
        t = [x for x in r if x["bereich"] == "Teilplan" and not (j == 2020 and x["seite"] == "151")]
        schreib(d / "stellenplan.csv", t, list(r[0].keys()))
        for f in ("kennzahlen.csv", "kennzahlen_verworfen.csv"):
            r = lies(ex / f"kz_{j}" / f)
            felder = list(r[0].keys())
            if j in ENTWURF:
                felder.append("planstand")
                for x in r:
                    x["planstand"] = "Entwurf"
            schreib(d / f, r, felder)
    r = lies(ex / "plaene_2022e.csv")
    # nur Produkt- und Kontoebene: die Budgetebene druckt der Entwurf nur für TH 05 und sie steht im Beschluss (HH2022_HP)
    out = [dict(x, planstand="Entwurf", hinweis=HINWEIS_2022E[(x["jahr"], x["art"])]) for x in r
           if (x["jahr"], x["art"]) in HINWEIS_2022E and x["ebene"] != "budget"]
    schreib(ROOT / "data" / "hh2022" / "plaene_entwurf.csv", out, list(r[0].keys()) + ["planstand", "hinweis"])


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
