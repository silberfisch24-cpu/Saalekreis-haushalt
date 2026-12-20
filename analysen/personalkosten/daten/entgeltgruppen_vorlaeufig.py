"""Vorläufige Erfassung Stellenplan Teil B (Beschäftigte) je Entgeltgruppe 2021–2027 (T25).

Liest den Seitentext des Gesamtstellenplans Teil B aus den Haushalts-DBs (Tabelle `seite`, nicht `stelle`).
Je Zeile: Gruppe, Soll Haushaltsjahr, Soll Vorjahr, besetzt am 30.06. des Vorjahres. Wird durch die geprüfte
Erfassung von T25.1 ersetzt (analysen/personalkosten/stellenplan/). Prüfung: Summe Soll = Beschäftigte laut Vorbericht.
Aufruf: python3 -I analysen/personalkosten/daten/entgeltgruppen_vorlaeufig.py
"""
import csv, pathlib, re, sqlite3
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[3]
AUS = pathlib.Path(__file__).with_name("entgeltgruppen_vorlaeufig.csv")
QUELLEN = [  # Dokument, DB, Haushaltsjahr
    ("HH2022_HP", "haushalt_2022", 2022), ("HH2023_HP", "haushalt_2023", 2023), ("HH2024_KF", "haushalt_2024", 2024),
    ("HH2025_T1", "haushalt_2025", 2025), ("HH2026_T1", "haushalt_2026", 2026), ("HH2027_T1", "haushalt", 2027)]
ZEILE = re.compile(r"\s(S\s?\d{1,2}[ab]?|\d{1,2}[abc]?)\s+(\d{1,3},\d{3})\s+(\d{1,3},\d{3})\s+(\d{1,3},\d{3})")


def gruppe(roh):
    g = roh.replace(" ", "")
    if g.startswith("S"):
        return "S" + g[1:].lstrip("0")
    return "E" + g.lstrip("0")


def main():
    zeilen = []
    for dok, db, jahr in QUELLEN:
        c = sqlite3.connect(f"file:{ROOT / 'db' / (db + '.sqlite')}?mode=ro", uri=True)
        agg, seiten = defaultdict(lambda: [0.0, 0.0, 0.0]), []
        for s, t in c.execute("SELECT seite, text FROM seite WHERE dokument_id=? AND text LIKE '%Teil B: Arbeitnehmer%' "
                              "ORDER BY seite", (dok,)):
            if "Teilplan" in t[:300] or "Anlage zum" in t[:300]:
                continue
            seiten.append(s)
            for z in t.split("\n"):
                m = ZEILE.search(" " + z)
                if m:
                    for i in range(3):
                        agg[gruppe(m.group(1))][i] += float(m.group(i + 2).replace(",", "."))
        bel = f"S. {min(seiten)}–{max(seiten)}"
        for g, (soll, soll_vj, ist_vj) in sorted(agg.items()):
            zeilen.append(dict(jahr=jahr, art="soll", gruppe=g, vze=round(soll, 3), dokument_id=dok, seiten=bel))
            zeilen.append(dict(jahr=jahr - 1, art="soll_lt_folgeplan", gruppe=g, vze=round(soll_vj, 3), dokument_id=dok, seiten=bel))
            zeilen.append(dict(jahr=jahr - 1, art="besetzt_30_06", gruppe=g, vze=round(ist_vj, 3), dokument_id=dok, seiten=bel))
    with open(AUS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=";")
        w.writeheader()
        w.writerows(zeilen)
    for dok, _, jahr in QUELLEN:
        print(jahr, "Soll Teil B", round(sum(z["vze"] for z in zeilen if z["jahr"] == jahr and z["art"] == "soll"), 3))


if __name__ == "__main__":
    main()
