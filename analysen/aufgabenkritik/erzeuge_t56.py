#!/usr/bin/env python3
"""T56: Aufgaben- und Leistungskritik – Spalten für die Matrix, Zuschussprodukte, Bericht und Anhang.

Eingaben: eingabe/spalten.csv (Formen), eingabe/produkte.csv (Einordnung der Produkte),
eingabe/BERICHT.vorlage.md, eingabe/ANHANG.vorlage.md,
gesamtanalyse/D_einzelanalysen/grundlage/daten/rangliste.csv (Zuschuss je Produkt).
Ausgaben: BERICHT.md, ANHANG.md, out/produkte.csv. Kein Eingriff in Modell oder Kapitel.

Aufruf (Repo-Root):
  python3 -I analysen/aufgabenkritik/erzeuge_t56.py
  python3 -I analysen/aufgabenkritik/erzeuge_t56.py --pdf <zielordner>   zusätzlich Lesefassung (HTML und PDF)
"""
import csv
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
RANGLISTE = REPO / "gesamtanalyse" / "D_einzelanalysen" / "grundlage" / "daten" / "rangliste.csv"
KURZ = 12          # Produkte im Bericht, alle übrigen nur im Anhang
ARTEN = {"Fall": "Leistung je Fall", "Vorhaltung": "Vorhalten", "beides": "beides", "Bearbeitung": "Bearbeitung"}


def lies(pfad):
    with pfad.open(encoding="utf-8-sig", newline="") as f:
        zeilen = list(csv.DictReader(f, delimiter=";"))
    if any(None in z or None in z.values() for z in zeilen):
        raise SystemExit(f"{pfad.name}: Spaltenzahl stimmt nicht")
    return zeilen


def de(x, nk=1):
    return f"{x:.{nk}f}".replace(".", ",")


def produkte(formen):
    rang = {z["produkt_oder_gruppe"]: z for z in lies(RANGLISTE)}
    plan = lambda p: float(rang[p]["zuschuss_plan_2027_mio"])
    auswahl = lies(HIER / "eingabe" / "produkte.csv")
    # Vollständigkeit: genau die Produkte mit dem höchsten Zuschuss, in dieser Reihenfolge
    soll = sorted(rang, key=plan, reverse=True)[:len(auswahl)]
    if [z["produkt"] for z in auswahl] != soll:
        raise SystemExit(f"produkte.csv weicht von der Rangliste ab: {soll}")
    for z in auswahl:
        if z["art"] not in ARTEN or not set(z["formen"].split()) <= formen:
            raise SystemExit(f"unbekannte Art oder Form: {z['produkt']}")
        z.update(plan=plan(z["produkt"]), ist=float(rang[z["produkt"]]["zuschuss_ist_2025_mio"]),
                 bindung=rang[z["produkt"]]["rechtsbindung"])
    return auswahl, sum(map(plan, rang))


def tabelle(kopf, zeilen):
    return "\n".join(["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)] + ["| " + " | ".join(map(str, z)) + " |" for z in zeilen])


def main():
    formen = lies(HIER / "eingabe" / "spalten.csv")
    prod, gesamt = produkte({f["nr"] for f in formen})
    summe = {a: sum(z["plan"] for z in prod if z["art"] == a) for a in ARTEN}
    oben = sum(summe.values())
    liste = lambda z: ", ".join(z["formen"].split())
    werte = {
        "n": len(prod), "kurz": KURZ, "gesamt": de(gesamt), "oben": de(oben), "anteil": de(oben / gesamt * 100, 0), "formen": len(formen),
        **{a.lower(): de(v) for a, v in summe.items()}, "vor_anteil": de(summe["Vorhaltung"] / oben * 100, 0),
        "fall_anteil": de(summe["Fall"] / oben * 100, 0),
        "tab_formen": tabelle(["Nr.", "Form", "Leitfrage", "Grenze"],
                              [[f["nr"], f"**{f['form']}**", f["leitfrage"], f["grenze"]] for f in formen]),
        "tab_belege": tabelle(["Nr.", "Form", "Was belegt ist", "Art des Belegs", "Quelle"],
                              [[f["nr"], f["form"], f["belegt"], f["beleggrad"], f["quelle"]] for f in formen]),
        "tab_regeln": tabelle(["Nr.", "Form", "Gilt vor allem für", "Zählregel", "Spalte im Entwurf"],
                              [[f["nr"], f["form"], f["gilt_fuer"], f["zaehlregel"], f["entwurf"]] for f in formen]),
        "tab_kurz": tabelle(["Produkt", "Zuschuss 2027", "Art", "Ansatzpunkte", "Spalten"],
                            [[f"**{z['kurzname']}**", de(z["plan"]), ARTEN[z["art"]], z["ansatz"], liste(z)] for z in prod[:KURZ]]),
        "tab_lang": tabelle(["Produkt", "Ist 2025", "Plan 2027", "Bindung", "Art", "Ansatzpunkte", "Grenze", "Spalten", "Kapitel"],
                            [[f"{z['kurzname']} ({z['produkt']})", de(z["ist"]), de(z["plan"]), z["bindung"], ARTEN[z["art"]], z["ansatz"],
                              z["grenze"], liste(z), z["kapitel"]] for z in prod]),
    }
    for vorlage, ziel in (("BERICHT.vorlage.md", "BERICHT.md"), ("ANHANG.vorlage.md", "ANHANG.md")):
        t = (HIER / "eingabe" / vorlage).read_text(encoding="utf-8")
        (HIER / ziel).write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: str(werte[m.group(1)]), t), encoding="utf-8")
    (HIER / "out").mkdir(exist_ok=True)
    with (HIER / "out" / "produkte.csv").open("w", encoding="utf-8", newline="") as f:
        s = csv.writer(f, delimiter=";", lineterminator="\n")
        s.writerow(["produkt", "kurzname", "zuschuss_ist_2025_mio", "zuschuss_plan_2027_mio", "rechtsbindung", "art", *[f"form_{x['nr']}" for x in formen]])
        for z in prod:
            s.writerow([z["produkt"], z["kurzname"], de(z["ist"], 3), de(z["plan"], 3), z["bindung"], z["art"],
                        *["Ansatz" if x["nr"] in z["formen"].split() else "" for x in formen]])
    print(f"T56: {len(formen)} Formen, {len(prod)} Produkte mit {de(oben)} von {de(gesamt)} Mio. EUR; " +
          ", ".join(f"{a} {de(v)}" for a, v in summe.items()))
    if "--pdf" in sys.argv:
        pdf(sys.argv[sys.argv.index("--pdf") + 1])


def pdf(ordner):
    sys.path.insert(0, str(REPO / "gesamtanalyse" / "werkzeuge"))
    import erzeuge_pdf as d
    ordner = Path(ordner).resolve()
    ordner.mkdir(parents=True, exist_ok=True)
    d.AUSGABE = ordner                       # Schriftpfade relativ zum Zielordner
    seiten = [f'<section class="seite lesen">{d.dokument_lesen(HIER / n, band=b)[1]}</section>'
              for n, b in (("BERICHT.md", "Aufgaben- und Leistungskritik"), ("ANHANG.md", "Anhang"))]
    h = ordner / "Aufgaben_und_Leistungskritik.html"
    h.write_text(d.dokument(seiten, "Aufgaben- und Leistungskritik"), encoding="utf-8")
    d.drucke(h, h.with_suffix(".pdf"))
    print("PDF:", h.with_suffix(".pdf"))


if __name__ == "__main__":
    main()
