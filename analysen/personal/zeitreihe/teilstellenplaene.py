"""Liest die Summenzeilen der Teilstellenpläne ("Anlage zum Teilplan …") je Produkt aus den Seitentexten.

Je Produkt: Beamte und Arbeitnehmer mit Soll Haushaltsjahr, Soll Vorjahr, Ist 30.06. Vorjahr.
Quelle: Tabelle `seite` der jeweiligen Datenbank (Text wie im PDF), Beleg dokument_id + Seite.
Aufruf: python3 -I analysen/personal/zeitreihe/teilstellenplaene.py
"""
import csv, re, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "ergebnis"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from quellen import seiten  # noqa: E402

TEXTE = {  # Textfassungen (Upload Christian, raw/text) – Beleg ist die Zeilennummer der Textdatei
    "TXT2020_HH": ROOT / "raw/text/2020_HH-Plan_Textfassung.txt",
    "TXT2021_ENTWURF": ROOT / "raw/text/2021_Entwurf_HH-Plan_Textfassung.txt",
}


def text_seiten(dok):
    """Textfassung als eine 'Seite' je Zeile: (Zeilennummer, Zeile)."""
    with open(TEXTE[dok], encoding="utf-8", errors="replace") as f:
        return [(i, line) for i, line in enumerate(f, 1)]


QUELLEN = [  # (Haushaltsjahr, dokument_id, Seiten der Teilstellenpläne bzw. None = ganze Textfassung)
    (2020, "TXT2020_HH", None),
    (2021, "TXT2021_ENTWURF", None),
    (2024, "HH2024_KF", (136, 268)),
    (2025, "HH2025_T1", (140, 278)),
    (2026, "HH2026_T1", (146, 284)),
    (2027, "HH2027_T1", (138, 277)),
]
NUM = r"(-?\d{1,3}(?:\.\d{3})*,\d{3})"
KOPF = re.compile(r"Anlage zum Teilplan (\d{5})\s*(.*)")
SUMME = re.compile(r"^Insgesamt\s+" + NUM + r"\s+" + NUM + r"\s+" + NUM + r"\s*$")


def zahl(s):
    return float(s.replace(".", "").replace(",", "."))


def lese(jahr, dok, bereich):
    zeilen = {}
    aktuell = None
    teil = None
    quelle = text_seiten(dok) if bereich is None else seiten(dok, *bereich)
    for seite, text in quelle:
        for line in text.splitlines():
            line = line.strip()
            m = KOPF.search(line)
            if m:
                nr = m.group(1)
                if nr not in zeilen:
                    zeilen[nr] = {"produkt_nr": nr, "bezeichnung": re.sub(r"\(cid:\d+\)", "", m.group(2)).strip(), "seite": seite}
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
    rows = []
    for z in zeilen.values():
        z.setdefault("hinweis", "")
        for k in ("beamte", "an"):
            if f"{k}_soll_hj" not in z:
                if dok not in TEXTE:
                    raise SystemExit(f"fehlende Summe {jahr} {z['produkt_nr']} {k}")
                # Textfassung: Teil ohne Summenzeile = keine Stellen dieses Teils (im PDF-Layout leer)
                z[f"{k}_soll_hj"] = z[f"{k}_soll_vj"] = z[f"{k}_ist_vj"] = 0.0
                z.setdefault(f"seite_{k}", z["seite"])
                z["hinweis"] += f"Teil {k} ohne Summenzeile, als 0 gezählt; "
        rows.append({
            "haushaltsjahr": jahr, "dokument_id": dok,
            "beleg_art": "Zeile der Textfassung" if dok in TEXTE else "Seite", "produkt_nr": z["produkt_nr"],
            "bezeichnung": z["bezeichnung"],
            "soll_hj": round(z["beamte_soll_hj"] + z["an_soll_hj"], 3),
            "soll_vj": round(z["beamte_soll_vj"] + z["an_soll_vj"], 3),
            "ist_30_06_vj": round(z["beamte_ist_vj"] + z["an_ist_vj"], 3),
            "beamte_soll_hj": z["beamte_soll_hj"], "beamte_soll_vj": z["beamte_soll_vj"],
            "beamte_ist_vj": z["beamte_ist_vj"],
            "an_soll_hj": z["an_soll_hj"], "an_soll_vj": z["an_soll_vj"], "an_ist_vj": z["an_ist_vj"],
            "seite_von": z["seite"], "seite_bis": z["seite_an"], "hinweis": z["hinweis"],
        })
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    alle = []
    for jahr, dok, bereich in QUELLEN:
        r = lese(jahr, dok, bereich)
        print(jahr, dok, len(r), "Produkte; Soll HJ", round(sum(x["soll_hj"] for x in r), 3),
              "Soll VJ", round(sum(x["soll_vj"] for x in r), 3), "Ist VJ", round(sum(x["ist_30_06_vj"] for x in r), 3))
        alle += r
    with open(OUT / "teilstellenplaene.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(alle[0]), delimiter=";")
        w.writeheader(); w.writerows(alle)


if __name__ == "__main__":
    main()
