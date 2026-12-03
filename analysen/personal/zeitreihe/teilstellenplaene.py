"""Liest die Summenzeilen der Teilstellenpläne ("Anlage zum Teilplan …") je Produkt aus den Seitentexten.

Je Produkt: Beamte und Arbeitnehmer mit Soll Haushaltsjahr, Soll Vorjahr, Ist 30.06. Vorjahr.
Quelle: Tabelle `seite` der jeweiligen Datenbank (Text wie im PDF), Beleg dokument_id + Seite.
Aufruf: python3 -I analysen/personal/zeitreihe/teilstellenplaene.py
"""
import csv, re, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "ergebnis"
QUELLEN = [  # (Haushaltsjahr, Datenbank, dokument_id)
    (2026, ROOT / "db/haushalt_2026.sqlite", "HH2026_T1"),
    (2027, ROOT / "db/haushalt.sqlite", "HH2027_T1"),
]
NUM = r"(-?\d{1,3}(?:\.\d{3})*,\d{3})"
KOPF = re.compile(r"Anlage zum Teilplan (\d{5})\s*(.*)")
SUMME = re.compile(r"^Insgesamt\s+" + NUM + r"\s+" + NUM + r"\s+" + NUM + r"\s*$")


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def lese(jahr, db, dok):
    con = sqlite3.connect(db)
    zeilen = {}
    aktuell = None
    teil = None
    for seite, text in con.execute(
        "select seite, text from seite where dokument_id=? order by seite", (dok,)
    ):
        for line in text.splitlines():
            line = line.strip()
            m = KOPF.search(line)
            if m:
                nr = m.group(1)
                if nr not in zeilen:
                    zeilen[nr] = {"produkt_nr": nr, "bezeichnung": m.group(2).strip(), "seite": seite}
                aktuell, teil = nr, None
                continue
            if aktuell is None:
                continue
            if re.match(r"A\.\s*Beamte", line):
                teil = "beamte"
            elif re.match(r"B\.\s*Arbeitnehmer", line):
                teil = "an"
            m = SUMME.match(line)
            if m and teil:
                z = zeilen[aktuell]
                if f"{teil}_soll_hj" in z:
                    raise SystemExit(f"doppelte Summe {jahr} {aktuell} {teil} S. {seite}")
                z[f"{teil}_soll_hj"], z[f"{teil}_soll_vj"], z[f"{teil}_ist_vj"] = map(zahl, m.groups())
                z[f"seite_{teil}"] = seite
                if teil == "an":
                    aktuell = None  # Produkt abgeschlossen
        if seite > 400 and not zeilen:
            break
    rows = []
    for z in zeilen.values():
        for k in ("beamte", "an"):
            if f"{k}_soll_hj" not in z:
                raise SystemExit(f"fehlende Summe {jahr} {z['produkt_nr']} {k}")
        rows.append({
            "haushaltsjahr": jahr, "dokument_id": dok, "produkt_nr": z["produkt_nr"],
            "bezeichnung": z["bezeichnung"],
            "soll_hj": round(z["beamte_soll_hj"] + z["an_soll_hj"], 3),
            "soll_vj": round(z["beamte_soll_vj"] + z["an_soll_vj"], 3),
            "ist_30_06_vj": round(z["beamte_ist_vj"] + z["an_ist_vj"], 3),
            "beamte_soll_hj": z["beamte_soll_hj"], "beamte_soll_vj": z["beamte_soll_vj"],
            "beamte_ist_vj": z["beamte_ist_vj"],
            "an_soll_hj": z["an_soll_hj"], "an_soll_vj": z["an_soll_vj"], "an_ist_vj": z["an_ist_vj"],
            "seite_von": z["seite"], "seite_bis": z["seite_an"],
        })
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    alle = []
    for jahr, db, dok in QUELLEN:
        r = lese(jahr, db, dok)
        print(jahr, dok, len(r), "Produkte; Soll HJ", round(sum(x["soll_hj"] for x in r), 3),
              "Soll VJ", round(sum(x["soll_vj"] for x in r), 3), "Ist VJ", round(sum(x["ist_30_06_vj"] for x in r), 3))
        alle += r
    with open(OUT / "teilstellenplaene.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(alle[0]), delimiter=";")
        w.writeheader(); w.writerows(alle)


if __name__ == "__main__":
    main()
