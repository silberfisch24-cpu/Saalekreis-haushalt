"""T15: Planketten 2018–2030 auf Gesamt- und Teilhaushaltsebene aus allen Plan-DBs.

Liest je Planjahr 2020–2027 den beschlossenen Plan (2027: Vorlage) und schreibt alle Werte
(Ergebnis, Ansatz, Finanzplanung) der Ebenen gesamt und budget in eine lange Tabelle.
Aufruf aus dem Repo-Root: python3 -I analysen/langfristlinien/sammle_ketten.py
"""
import csv, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysen/langfristlinien/out"
PLAENE = {  # planjahr: (db, dokument_id)
    2020: ("db/haushalt_2020.sqlite", "HH2020_HP"),
    2021: ("db/haushalt_2021.sqlite", "HH2021_T1"),
    2022: ("db/haushalt_2022.sqlite", "HH2022_HP"),
    2023: ("db/haushalt_2023.sqlite", "HH2023_HP"),
    2024: ("db/haushalt_2024.sqlite", "HH2024_KF"),
    2025: ("db/haushalt_2025.sqlite", "HH2025_T1"),
    2026: ("db/haushalt_2026.sqlite", "HH2026_T1"),
    2027: ("db/haushalt.sqlite", "HH2027_T1"),
}

def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for pj, (db, dok) in PLAENE.items():
        con = sqlite3.connect(ROOT / db)
        q = ("select ebene, schluessel, plan, zeile_nr, position, jahr, art, betrag_eur, dokument_id, seite, "
             "coalesce(hinweis,'') from wert where dokument_id=? and ebene in ('gesamt','budget') "
             "and art in ('Ergebnis','Ansatz','Finanzplanung') and plan in ('Ergebnisplan','Finanzplan')")
        for r in con.execute(q, (dok,)):
            rows.append((pj,) + r)
    with open(OUT / "ketten_gesamt_th.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["quelle_planjahr", "ebene", "schluessel", "plan", "zeile_nr", "position", "jahr", "art",
                    "betrag_eur", "dokument_id", "seite", "hinweis"])
        w.writerows(sorted(rows))
    print(len(rows), "Werte")

if __name__ == "__main__":
    main()
