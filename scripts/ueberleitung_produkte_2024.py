"""Überleitung der 152 Produkte des Haushaltsplans 2024 auf die 147 Produkte des Plans 2027.

Eingang : db/haushalt_2024.sqlite (HH2024_HP, vollständiger Plan), db/haushalt.sqlite (HH2027_T1)
Ausgang : data/hh2024/ueberleitung_produkte_2024_2027.csv

Je Produkt 2024: Nachfolger 2027 und Art der Zuordnung, dazu Ist 2022 (Ergebnis-Spalte) des ordentlichen
Ergebnisses (Teilergebnisplan Zeile 18) mit Seite – damit lässt sich Ist 2022 je Produkt im Zuschnitt 2027 lesen.
Gleiche Produktnummer = gleiches Produkt (Bezeichnung kann abweichen). Abweichungen nur mit Beleg (ZUORDNUNG).
Produkte, die es nur 2027 gibt, stehen am Ende ohne Produkt 2024.

Aufruf aus dem Repo-Root: python3 -I scripts/ueberleitung_produkte_2024.py
"""
import csv
import pathlib
import re
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "hh2024" / "ueberleitung_produkte_2024_2027.csv"

# produkt_2024 -> (produkt_2027 oder "", zuordnung, beleg)
ZUORDNUNG = {
    "21623": ("21914", "zusammengelegt", "HH2024_HP S. 394 (Produktname: ab 2024 im Produkt 21914)"),
    "22114": ("", "entfallen", "HH2024_HP S. 436 (Produktname: geschlossen 2022)"),
    "31332": ("", "ohne Teilplan 2027", "HH2027_T1 S. 15 nennt das Produkt beim Ausländeramt, Teilergebnisplan fehlt; "
                                        "HH2024_HP S. 586 alle Spalten 0"),
    "31352": ("", "ohne Teilplan 2027", "HH2027_T1 S. 15 nennt das Produkt beim Ausländeramt, Teilergebnisplan fehlt; "
                                        "HH2024_HP S. 591 alle Spalten 0"),
}
UKRAINE = ("", "entfallen", "Unterbringung Kriegsflüchtlinge Ukraine; ab 2026 kein Produkt (HH2026_T1, HH2027_T1)")
NEU_2027 = "neu (nicht im Plan 2024)"


def kurz(s):
    return re.sub(r"\W", "", (s or "").lower())


def main():
    c24 = sqlite3.connect(ROOT / "db" / "haushalt_2024.sqlite")
    c27 = sqlite3.connect(ROOT / "db" / "haushalt.sqlite")
    p24 = {p: (n, b) for p, n, b in c24.execute("SELECT produkt_nr, bezeichnung, budget_kz FROM produkt WHERE haushaltsjahr=2024")}
    p27 = {p: (n, b) for p, n, b in c27.execute("SELECT produkt_nr, bezeichnung, budget_kz FROM produkt WHERE haushaltsjahr=2027")}
    ist = {p: (v, s) for p, v, s in c24.execute(
        "SELECT schluessel, betrag_eur, seite FROM wert WHERE ebene='produkt' AND plan='Ergebnisplan' AND zeile_nr=18 "
        "AND sachkonto IS NULL AND jahr=2022 AND art='Ergebnis'")}
    zeilen = []
    for p in sorted(p24):
        if p in p27:
            ziel, art = p, "gleich" if kurz(p24[p][0]) == kurz(p27[p][0]) else "gleich, Bezeichnung geändert"
            beleg = f"HH2027_T1 Produkt {p}"
        elif p in ZUORDNUNG:
            ziel, art, beleg = ZUORDNUNG[p]
        elif p.startswith("3155"):
            ziel, art, beleg = UKRAINE
        else:
            raise SystemExit(f"Produkt {p} ohne Zuordnung – ZUORDNUNG ergänzen")
        v, s = ist.get(p, (None, None))
        zeilen.append([p, p24[p][0], p24[p][1], ziel, p27[ziel][0] if ziel else "", p27[ziel][1] if ziel else "", art,
                       "" if v is None else f"{v:.2f}", f"HH2024_HP S. {s}" if s else "", beleg])
    for p in sorted(set(p27) - set(p24)):
        zeilen.append(["", "", "", p, p27[p][0], p27[p][1], NEU_2027, "", "", "HH2027_T1 Produkt " + p])
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["produkt_2024", "bezeichnung_2024", "th_2024", "produkt_2027", "bezeichnung_2027", "th_2027",
                    "zuordnung", "ist_2022_ord_ergebnis_eur", "beleg_ist_2022", "beleg_zuordnung"])
        w.writerows(zeilen)
    summe = sum(float(z[7]) for z in zeilen if z[7])
    ges = c24.execute("SELECT betrag_eur FROM wert WHERE ebene='gesamt' AND plan='Ergebnisplan' AND zeile_nr=18 "
                      "AND jahr=2022 AND art='Ergebnis'").fetchone()[0]
    if abs(summe - ges) > 1:
        raise SystemExit(f"Σ Ist 2022 Produkte {summe:.2f} ≠ Gesamtergebnisplan {ges:.2f}")
    print(f"{len(p24)} Produkte 2024 → {len(p27)} Produkte 2027; Σ Ist 2022 Z. 18 = {summe:,.2f} EUR = Gesamt (HH2024_HP S. 116)")


if __name__ == "__main__":
    main()
