"""Überleitung der Produkte aller erfassten Pläne (2020–2027) auf die 147 Produkte 2027 und Ist je Produkt im Zuschnitt 2027.

Eingang : db/haushalt_JJJJ.sqlite (2020–2026), db/haushalt.sqlite (2027) – Ebene produkt, Ergebnisplan
Ausgang : data/zeitreihe/ueberleitung_produkte_2027.csv  je Produktnummer: Nachfolger 2027, Art der Zuordnung, Beleg,
                                                          Pläne und Ist-Jahre, in denen das Produkt vorkommt
          data/zeitreihe/ist_produkt_2027.csv            Ist (Spalte „Ergebnis“, Zeilen 9/17/18) je Produkt 2027 und Jahr,
                                                          Vorgänger zusammengerechnet; entfallene Produkte unter eigener Nummer
          data/zeitreihe/ansatz_produkt_2027.csv         Ansatz je Produkt 2027 und Jahr 2020–2027 (Quelle je Jahr: ANSATZ_QUELLE),
                                                          Gegenprobe Σ Produkte = Gesamtergebnisplan des Beschlusses

Das Ist eines Jahres steht im Plan zwei Jahre später. „vorlaeufig“ = 1, wenn das Ist nicht dem Jahresabschluss entspricht:
aus einem Entwurf (Planstand „Entwurf“), vor dem Jahresabschluss gedruckt (Ist 2019/2020 ≠ JA lt. plausi_vorjahre
Prüfung 3; Ist 2025 vor JA 2025) oder ohne JA im Bestand (2018). Gleiche Produktnummer = gleiches Produkt. Abweichungen nur mit Beleg (ZUORDNUNG).

Aufruf aus dem Repo-Root: python3 -I scripts/ueberleitung_produkte.py
"""
import csv
import pathlib
import sqlite3
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "zeitreihe"
DBS = {j: ROOT / "db" / f"haushalt_{j}.sqlite" for j in range(2020, 2027)}
DBS[2027] = ROOT / "db" / "haushalt.sqlite"
# Ist-Jahre, deren Planwert vom Jahresabschluss abweicht (tests/plausi_vorjahre.py, Prüfung 3) oder ohne JA im Bestand
IST_VORLAEUFIG = {2018, 2019, 2020, 2025}
# Ansatz je Produkt: Jahr -> (DB-Planjahr, Planstand, Hinweis). Eigener Plan, wo er Produkte druckt; sonst Vorjahresspalte
# des Folgeplans (2021: Entwurf HH 2022, Σ je Teilhaushalt = Beschluss HH2021_T1; 2022: HH 2023, Beschluss 2022 ohne Produkte)
ANSATZ_QUELLE = {2020: (2020, "Beschluss", "Plan 2020, Druckstand vor Änderungen Kreisausschuss (1. Nachtrag nicht enthalten)"),
                 2021: (2022, "Entwurf", "Vorjahresspalte Entwurf HH 2022"),
                 2022: (2023, "Beschluss", "Vorjahresspalte HH 2023"),
                 **{j: (j, "Beschluss", f"Plan {j}") for j in range(2023, 2027)},
                 2027: (2027, "Vorlage", "Plan 2027 (Vorlage)")}

# produkt -> (produkt_2027 oder "", zuordnung, beleg)
ZUORDNUNG = {
    "11181": ("11183", "zusammengelegt", "HH 2021 Entwurf, Produktname 11181: Pressearbeit ab 2021 im Produkt 11183"),
    "21614": ("21913", "zusammengelegt", "HH 2021 Entwurf, Produkt 21614: seit Schuljahr 2020/2021 Gemeinschaftsschule, Produkt 21913"),
    "21623": ("21914", "zusammengelegt", "HH2024_HP S. 394 (Produktname: ab 2024 im Produkt 21914)"),
    "22114": ("", "entfallen", "HH2024_HP S. 436 (Produktname: geschlossen 2022)"),
    "31131": ("31411", "zusammengelegt", "HH 2020, Produktname 31131: Eingliederungshilfe ab 2020 im Produkt 31411"),
    "31332": ("", "ohne Teilplan 2027", "HH2027_T1 S. 15 nennt das Produkt beim Ausländeramt, Teilergebnisplan fehlt"),
    "31352": ("", "ohne Teilplan 2027", "HH2027_T1 S. 15 nennt das Produkt beim Ausländeramt, Teilergebnisplan fehlt"),
    "35181": ("", "entfallen", "HH 2020, Produkt 35181: Bundesprogramm „Soziale Teilhabe am Arbeitsmarkt“, endete 2018"),
    "36751": ("36331", "zusammengelegt", "HH 2021 Entwurf, Produkt 36751: ab 01.01.2021 im Produkt 36331 Hilfen zur Erziehung"),
}
UKRAINE = ("", "entfallen", "Unterbringung Kriegsflüchtlinge Ukraine; ab 2026 kein Produkt (HH2026_T1, HH2027_T1)")


def main():
    plaene, istjahre = defaultdict(set), defaultdict(set)
    ist = defaultdict(lambda: defaultdict(float))       # (ziel, jahr, zeile) -> Summe; Belege getrennt
    belege, staende = defaultdict(set), defaultdict(set)
    for pj, f in DBS.items():
        c = sqlite3.connect(f)
        for p, j, z, v, d, s, st in c.execute(
                "SELECT produkt_nr, jahr, zeile_nr, betrag_eur, dokument_id, seite, planstand FROM wert WHERE ebene='produkt' "
                "AND plan='Ergebnisplan' AND zeile_nr IN (9, 17, 18) "
                "AND art='Ergebnis'"):
            istjahre[p].add(j)
            ist[(p, j)][z] += v
            belege[(p, j)].add(f"{d} S. {s}")
            staende[(p, j)].add(st)
        for (p,) in c.execute("SELECT DISTINCT produkt_nr FROM wert WHERE ebene='produkt' AND planstand NOT IN ('Entwurf')"):
            plaene[p].add(pj)
    p27 = {p: (n, b) for p, n, b in sqlite3.connect(DBS[2027]).execute(
        "SELECT produkt_nr, bezeichnung, budget_kz FROM produkt WHERE haushaltsjahr=2027")}
    ziel = {}
    zeilen = []
    for p in sorted(set(plaene) | set(istjahre)):
        if p in p27:
            z, art, beleg = p, "gleich", "gleiche Produktnummer"
        elif p in ZUORDNUNG:
            z, art, beleg = ZUORDNUNG[p]
        elif p.startswith("3155"):
            z, art, beleg = UKRAINE
        else:
            raise SystemExit(f"Produkt {p} ohne Zuordnung – ZUORDNUNG ergänzen")
        ziel[p] = z or p
        zeilen.append([p, z, p27[z][0] if z else "", p27[z][1] if z else "", art,
                       " ".join(map(str, sorted(plaene[p]))), " ".join(map(str, sorted(istjahre[p]))), beleg])
    for p in sorted(set(p27) - set(ziel)):
        raise SystemExit(f"Produkt 2027 {p} in keinem Plan gefunden")
    with open(OUT / "ueberleitung_produkte_2027.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["produkt", "produkt_2027", "bezeichnung_2027", "th_2027", "zuordnung", "plaene", "ist_jahre", "beleg"])
        w.writerows(zeilen)

    agg = defaultdict(lambda: defaultdict(float))
    quelle = defaultdict(set)
    vor = defaultdict(set)
    vorl = defaultdict(bool)
    for (p, j), zz in ist.items():
        k = (ziel[p], j)
        for z, v in zz.items():
            agg[k][z] += v
        quelle[k] |= belege[(p, j)]
        if ziel[p] != p:
            vor[k].add(p)
        vorl[k] |= j in IST_VORLAEUFIG or "Entwurf" in staende[(p, j)]
    with open(OUT / "ist_produkt_2027.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["produkt_2027", "jahr", "ertraege_z9", "aufwendungen_z17", "ord_ergebnis_z18", "vorlaeufig",
                    "enthaltene_vorgaenger", "belege"])
        for (p, j) in sorted(agg):
            a = agg[(p, j)]
            w.writerow([p, j, f"{a[9]:.2f}", f"{a[17]:.2f}", f"{a[18]:.2f}", int(vorl[(p, j)]),
                        " ".join(sorted(vor[(p, j)])), "; ".join(sorted(quelle[(p, j)]))])
    # Gegenprobe: Σ je Jahr = Σ aller Produkte (keine Doppelzählung, nichts verloren)
    for j in sorted({j for _, j in agg}):
        s1 = sum(v[18] for (p, jj), v in agg.items() if jj == j)
        s0 = sum(v[18] for (p, jj), v in ist.items() if jj == j)
        if abs(s1 - s0) > 1:
            raise SystemExit(f"Ist {j}: Σ Zuschnitt 2027 {s1:.2f} ≠ Σ Produkte {s0:.2f}")
    # Ansatz je Produkt im Zuschnitt 2027
    ans, ans_q, ans_vor = defaultdict(lambda: defaultdict(float)), defaultdict(set), defaultdict(set)
    probe = []
    for j, (dbj, stand, hinweis) in ANSATZ_QUELLE.items():
        c = sqlite3.connect(DBS[dbj])
        summe = defaultdict(float)
        for p, z, v, d, s in c.execute(
                "SELECT produkt_nr, zeile_nr, betrag_eur, dokument_id, seite FROM wert WHERE ebene='produkt' "
                "AND plan='Ergebnisplan' AND zeile_nr IN (9, 17, 18) AND art='Ansatz' AND jahr=? AND planstand=?", (j, stand)):
            if p not in ziel:
                raise SystemExit(f"Ansatz {j}: Produkt {p} ohne Zuordnung")
            ans[(ziel[p], j)][z] += v
            ans_q[(ziel[p], j)].add(f"{d} S. {s}")
            summe[z] += v
            if ziel[p] != p:
                ans_vor[(ziel[p], j)].add(p)
        cj = sqlite3.connect(DBS[j])
        for z in (9, 17, 18):
            g = cj.execute("SELECT betrag_eur, dokument_id, seite FROM wert WHERE ebene='gesamt' AND plan='Ergebnisplan' "
                           "AND zeile_nr=? AND jahr=? AND art='Ansatz' AND planstand=(SELECT MIN(planstand) FROM wert)",
                           (z, j)).fetchone()
            if g is None or abs(g[0] - summe[z]) > 1:
                raise SystemExit(f"Ansatz {j} Z. {z}: Σ Produkte {summe[z]:.2f} ≠ Gesamtplan {g}")
            probe.append((j, z))
    with open(OUT / "ansatz_produkt_2027.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["produkt_2027", "jahr", "ertraege_z9", "aufwendungen_z17", "ord_ergebnis_z18", "quelle",
                    "enthaltene_vorgaenger", "belege"])
        for (p, j) in sorted(ans):
            a = ans[(p, j)]
            w.writerow([p, j, f"{a[9]:.2f}", f"{a[17]:.2f}", f"{a[18]:.2f}", ANSATZ_QUELLE[j][2],
                        " ".join(sorted(ans_vor[(p, j)])), "; ".join(sorted(ans_q[(p, j)]))])
    print(f"Ansatz je Produkt 2020–2027: Σ Produkte = Gesamtergebnisplan in {len(probe)} Prüfungen")
    print(f"{len(zeilen)} Produktnummern → {len(p27)} Produkte 2027; Ist-Jahre {sorted({j for _, j in agg})}")


if __name__ == "__main__":
    main()
