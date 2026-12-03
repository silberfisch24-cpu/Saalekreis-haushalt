"""Herkunft der älteren KU- und KW-Vermerke im Stellenplan 2027 (Vermerke ohne Stichtag 31.12.2026).

Sucht jede Erläuterung aus `../ergebnis_2027/ku_kw_vermerke_2027.csv` in den Gesamtstellenplänen 2024 bis 2027 (PDF-Seiten) und in den
Textfassungen 2020 und 2021 (Zeilennummern). Ergebnis: `ergebnis/ku_kw_herkunft.csv` (je Vermerk und Plan: Fundstelle oder „nicht gefunden“).
Grenze: Gesucht wird die datierte Erläuterung auf der Seite, nicht die einzelne Tabellenzeile. Erläuterungen ohne Datum („nach
Stellenbewertung“) sind nicht eindeutig und werden nicht zugeordnet.
Ausführen: python3 -I analysen/personal/zeitreihe/ku_vermerke.py
"""
import csv
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
from quellen import seiten  # noqa: E402

ROOT = HIER.parents[2]
GESAMT = {"HH2024_KF": (122, 134), "HH2025_T1": (127, 139), "HH2026_T1": (128, 145), "HH2027_T1": (120, 137)}
TEXTE = {"TXT2020_HH": ROOT / "raw/text/2020_HH-Plan_Textfassung.txt",
         "TXT2021_ENTWURF": ROOT / "raw/text/2021_Entwurf_HH-Plan_Textfassung.txt"}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("/ ", "/")).strip().lower()


def schluessel(erl):
    """Unverwechselbarer Teil der Erläuterung: Datum/Beschluss, sonst der ganze Text."""
    m = re.search(r"(lt\. StB \d\d/\d{4}|vom \d\d\.\d\d\.\d{4}|vom \d\d/\d{4}|§ 56 Abs\. 2 BauO LSA)", erl)
    return m.group(1) if m else erl


def main():
    alt = [r for r in csv.DictReader(open(HIER.parent / "ergebnis_2027/ku_kw_vermerke_2027.csv"), delimiter=";")
           if not r["stichtag"]]
    quellen = {}
    for dok, (a, b) in GESAMT.items():
        quellen[dok] = [(s, norm(t)) for s, t in seiten(dok, a, b)]
    for dok, p in TEXTE.items():
        quellen[dok] = [(i, norm(l)) for i, l in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1)]
    rows, gesehen = [], set()
    for r in alt:
        key = (r["funktion"], r["besoldung_eg"], r["erlaeuterung"])
        if key in gesehen:
            continue
        gesehen.add(key)
        anzahl = sum(float(x["anzahl"]) for x in alt if (x["funktion"], x["besoldung_eg"], x["erlaeuterung"]) == key)
        k, f = norm(schluessel(r["erlaeuterung"])), norm(r["funktion"])
        zeile = {"vermerk": r["vermerk"], "funktion": r["funktion"], "besoldung_eg": r["besoldung_eg"], "anzahl_2027": anzahl,
                 "erlaeuterung": r["erlaeuterung"], "seite_2027": r["seite"], "suchtext": schluessel(r["erlaeuterung"])}
        for dok in ["TXT2020_HH", "TXT2021_ENTWURF", "HH2024_KF", "HH2025_T1", "HH2026_T1", "HH2027_T1"]:
            q = quellen[dok]
            if dok.startswith("TXT"):  # Erläuterung und Funktion höchstens 4 Zeilen auseinander
                treffer = [q[i][0] for i in range(len(q)) if k in q[i][1]
                           and any(f in q[j][1] for j in range(max(0, i - 4), min(len(q), i + 5)))]
            else:
                treffer = [s for s, t in q if k in t and f in t]
            if zeile["suchtext"] == r["erlaeuterung"]:
                zeile[dok] = "nicht eindeutig (Erläuterung ohne Datum)"
                continue
            zeile[dok] = (("Z. " if dok.startswith("TXT") else "S. ") + ", ".join(map(str, treffer[:3]))) if treffer else "nicht gefunden"
        rows.append(zeile)
    with open(HIER / "ergebnis/ku_kw_herkunft.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "Vermerke,", sum(r["anzahl_2027"] for r in rows), "Stellen")
    for r in rows:
        print(r["vermerk"], r["funktion"], r["besoldung_eg"], r["suchtext"], "|", r["TXT2020_HH"], "|", r["TXT2021_ENTWURF"], "|", r["HH2024_KF"], "|",
              r["HH2025_T1"], "|", r["HH2026_T1"], "|", r["HH2027_T1"])


if __name__ == "__main__":
    main()
