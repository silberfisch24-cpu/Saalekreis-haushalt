#!/usr/bin/env python3
"""Eigene Einrichtungen mit Standort: laufender Betrieb je Produkt und Gemeinde, Abgleich gegen den Gesamtergebnisplan.

Frage (Christian, 06.12.2026): Die Gemeindeansicht zeigt nur Zuschüsse und Anlagen 2–4. Was der Kreis an eigenen
Einrichtungen am Ort betreibt (Burg Querfurt, Schulen, Museen, Musikschulen, Hallen), fehlt.

Laufender Betrieb je Produkt und Jahr = ordentliche Aufwendungen (Z. 17)
  − bilanzielle Abschreibungen (Z. 16, sonst doppelt mit den Investitionen der Anl. 3)
  − Transferaufwendungen (Z. 13, stehen einzeln im Transferabgleich, analysen/abgleich_transfers)
  − Erhaltungsaufwand der Anl. 2 mit diesem Produkt (steht einzeln in Spalte Anl. 2)
  − Erstattungen an Gemeinden (Konten 5452…, Z. 14; stehen als Block C im Transferabgleich).
Interne Leistungsbeziehungen (Z. 23/24) bleiben außen vor. Daneben werden ordentliche Erträge (Z. 9) und das
Ergebnis (Z. 25, Zuschussbedarf laut Plan) ausgegeben.

Einstufung je Produkt: Ortszuordnung der Datenbank (E-010, Produktstandort), Ergänzungen in einstufung.csv, sonst
„kreisweit“ (Produkt ohne festen Standort). Keine Schätzung.
Abgleich: Summe Z. 17, Z. 16 und Z. 13 über alle Produkte gleich Gesamtergebnisplan (S. 120), Rest 0, sonst Abbruch.
Aufruf: python3 -I analysen/abgleich_standorte/standorte.py (aus dem Repo-Root)
"""
import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIER = Path(__file__).resolve().parent
JAHRE = list(range(2025, 2031))
DOK = "HH2027_T1"


def bereich(p):
    if p in ("36711", "36712") or p[:2] in ("21", "22", "23", "24"):
        return "Schulen"
    if p[:2] in ("25", "26", "27", "28"):
        return "Kultur und Bildung"
    if p[:2] == "42":
        return "Sport"
    if p == "54211":
        return "Kreisstraßen"
    if p[:3] == "547":
        return "ÖPNV"
    if p[:2] == "36":
        return "Kinder und Jugend"
    if p[:1] == "3":
        return "Soziales"
    if p[:2] == "41":
        return "Gesundheit"
    if p[:1] == "1":
        return "Verwaltung und Sicherheit"
    if p[:1] == "5":
        return "Bauen, Umwelt, Wirtschaft"
    return "Finanzen"


def main():
    con = sqlite3.connect(ROOT / "db" / "haushalt.sqlite")
    ext = {}
    for z in open(HIER / "einstufung.csv", encoding="utf-8"):
        if z.strip() and not z.startswith(("#", "produkt|")):
            p, e, g, grund, beleg = z.rstrip("\n").split("|")
            ext[p] = (e, g, grund, beleg)
    ort = {p: (g, o) for p, g, o in con.execute(
        "SELECT objekt_id, gemeinde, orte FROM v_ort_objekt WHERE objekt_typ='produkt'")}
    prod = {p: (b, s1) for p, b, s1 in con.execute(
        "SELECT produkt_nr, bezeichnung, seite_von FROM produkt WHERE haushaltsjahr=2027")}
    w = {}
    for p, zn, j, b, s in con.execute("""SELECT produkt_nr, zeile_nr, jahr, betrag_eur, seite FROM wert
            WHERE planjahr=2027 AND dokument_id=? AND plan='Ergebnisplan' AND ebene='produkt'
            AND zeile_nr IN (9,13,16,17,25)""", (DOK,)):
        w.setdefault(p, {}).setdefault(zn, {})[j] = b
        if zn == 17:
            w[p]["s"] = s
    anl2 = {}
    for p, j, b in con.execute("""SELECT a.produkt_nr, v.jahr, v.betrag_eur FROM wert v
            JOIN anlage_zeile a ON a.zeile_id=v.anlage_zeile_id
            WHERE a.anlage='Anl2_Erhaltung' AND a.zeilentyp='Detail' AND a.dokument_id=? AND a.produkt_nr IS NOT NULL""", (DOK,)):
        anl2.setdefault(p, {})[j] = anl2.get(p, {}).get(j, 0) + b
    erst = {}
    for p, j, b in con.execute("""SELECT produkt_nr, jahr, betrag_eur FROM wert WHERE planjahr=2027 AND dokument_id=?
            AND plan='Ergebnisplan' AND ebene='konto' AND zeile_nr=14 AND sachkonto LIKE '5452%'""", (DOK,)):
        erst.setdefault(p, {})[j] = erst.get(p, {}).get(j, 0) + b
    zeilen = []
    for p in sorted(w):
        b, s1 = prod.get(p, ("", None))
        if p in ext:
            e, g, grund, beleg = ext[p]
        elif p in ort:
            e, g, grund, beleg = "gemeinde", ort[p][0], f"Produktstandort {ort[p][1]} (Ortszuordnung E-010)", f"{DOK} S. {s1}"
        else:
            e, g, grund, beleg = "kreisweit", "", "Produkt ohne festen Standort", ""
        x = w[p]
        r = dict(produkt=p, bezeichnung=b, bereich=bereich(p), einstufung=e, gemeinde=g, grund=grund, beleg=beleg,
                 quelle=f"{DOK} S. {x.get('s')}")
        for j in JAHRE:
            a17, a16, a13, e9, e25 = (x.get(z, {}).get(j, 0.0) for z in (17, 16, 13, 9, 25))
            r[f"betrieb_{j}"] = round(a17 - a16 - a13 - anl2.get(p, {}).get(j, 0.0) - erst.get(p, {}).get(j, 0.0), 2)
            r[f"ertrag_{j}"] = round(e9, 2)
            r[f"ergebnis_{j}"] = round(e25, 2)
            r[f"auf17_{j}"], r[f"abschr_{j}"], r[f"transfer_{j}"], r[f"anl2_{j}"] = a17, a16, a13, anl2.get(p, {}).get(j, 0.0)
            r[f"erstattung_{j}"] = erst.get(p, {}).get(j, 0.0)
        zeilen.append(r)
    # Abgleich gegen den Gesamtergebnisplan
    ges = {(zn, j): b for zn, j, b in con.execute("""SELECT zeile_nr, jahr, betrag_eur FROM wert WHERE planjahr=2027
            AND dokument_id=? AND plan='Ergebnisplan' AND ebene='gesamt' AND zeile_nr IN (9,13,16,17)""", (DOK,))}
    abg, fehler = [], []
    for zn, feld in ((17, "auf17"), (16, "abschr"), (13, "transfer"), (9, "ertrag")):
        for j in JAHRE:
            s = sum(r[f"{feld}_{j}"] for r in zeilen)
            rest = round(ges[(zn, j)] - s, 2)
            abg.append(dict(zeile=zn, jahr=j, gesamt_laut_plan=ges[(zn, j)], summe_produkte=round(s, 2), rest=rest,
                            beleg=f"Gesamtergebnisplan Z. {zn}, {DOK} S. 120"))
            if abs(rest) > 0.5:
                fehler.append((zn, j, rest))
    felder = ["produkt", "bezeichnung", "bereich", "einstufung", "gemeinde", "grund", "beleg", "quelle"] + \
             [f"{k}_{j}" for k in ("betrieb", "ertrag", "ergebnis", "auf17", "abschr", "transfer", "anl2", "erstattung") for j in JAHRE]
    with open(HIER / "einrichtungen.csv", "w", encoding="utf-8", newline="") as fh:
        wr = csv.DictWriter(fh, felder, delimiter=";")
        wr.writeheader()
        wr.writerows(zeilen)
    with open(HIER / "abgleich_summen.csv", "w", encoding="utf-8", newline="") as fh:
        wr = csv.DictWriter(fh, list(abg[0]), delimiter=";")
        wr.writeheader()
        wr.writerows(abg)
    for e in ("gemeinde", "außerhalb", "offen", "kreisweit"):
        t = [r for r in zeilen if r["einstufung"] == e]
        print(f"{e:10} {len(t):3} Produkte, Betrieb 2027 {sum(r['betrieb_2027'] for r in t)/1e6:8.2f} Mio. €")
    print(f"Betrieb gesamt 2027 {sum(r['betrieb_2027'] for r in zeilen)/1e6:.2f} Mio. €")
    if fehler:
        sys.exit(f"Abgleich mit Rest ≠ 0: {fehler}")
    print("Abgleich Z. 9, 13, 16, 17 gegen S. 120: Rest 0 in allen Jahren 2025–2030")


if __name__ == "__main__":
    main()
