#!/usr/bin/env python3
"""Vollständigkeitsabgleich Transferkonten HH 2027 (Ist 2025 bis Finanzplanung 2030).

Frage (Christian, 06.12.2026): Sind alle Zuschuss-/Transferkonten erfasst und genau einmal einer Gemeinde,
„kreisweit“ oder „offen“ zugeordnet?

Blöcke
  A  Ergebnisplan Zeile 13 Transferaufwendungen: alle Konten der Teilergebnispläne (Ebene konto).
     Abgleich je Jahr gegen Gesamtergebnisplan Zeile 13 (HH2027_T1 S. 120). Rest muss 0 sein.
  B  Finanzplan Zeile 21 Auszahlungen von Zuwendungen für Investitionsfördermaßnahmen (Maßnahmen Anl. 3).
     Abgleich je Jahr gegen Gesamtfinanzplan Zeile 21 (S. 121).
  C  Erstattungen an Gemeinden (Konten 5452…, Ergebnisplan Zeile 14) – Zahlungen an Gemeinden außerhalb der
     Transferaufwendungen. Nur Liste, Zeile 14 enthält auch andere Konten.

Einstufung aus einstufung.csv (Einzelschlüssel vor Präfixregel *…). Ohne Treffer: „FEHLT“ – das Skript bricht ab.
Aufruf: python3 -I analysen/abgleich_transfers/abgleich.py (aus dem Repo-Root)
"""
import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIER = Path(__file__).resolve().parent
DB = ROOT / "db" / "haushalt.sqlite"
JAHRE = list(range(2025, 2031))
DOK = "HH2027_T1"


def regeln():
    einzel, praefix = {}, []
    with open(HIER / "einstufung.csv", encoding="utf-8") as fh:
        for z in fh:
            if not z.strip() or z.startswith("#") or z.startswith("schluessel|"):
                continue
            s, e, g, grund, beleg = z.rstrip("\n").split("|")
            if s.startswith("*"):
                praefix.append((s[1:], (e, g, grund, beleg)))
            else:
                if s in einzel:
                    sys.exit(f"doppelt eingestuft: {s}")
                einzel[s] = (e, g, grund, beleg)
    return einzel, praefix


def einstufen(schluessel, konto, einzel, praefix):
    if schluessel in einzel:
        return einzel[schluessel]
    for p, v in praefix:
        if konto.startswith(p):
            return v
    return ("FEHLT", "", "", "")


def main():
    con = sqlite3.connect(DB)
    einzel, praefix = regeln()
    zeilen, abgleich = [], []

    # Block A
    q = """SELECT schluessel, produkt_nr, sachkonto, position, jahr, betrag_eur, seite FROM wert
           WHERE planjahr=2027 AND dokument_id=? AND plan='Ergebnisplan' AND zeile_nr=? AND ebene=?"""
    pn = dict(con.execute("SELECT produkt_nr, bezeichnung FROM produkt"))
    konten = {}
    for s, p, k, pos, j, b, sei in con.execute(q, (DOK, 13, "konto")):
        konten.setdefault(s, {"produkt": p, "konto": k, "pos": pos, "seite": sei})[j] = b
    benutzt = set()
    for s, r in sorted(konten.items()):
        e, g, grund, beleg = einstufen(s, r["konto"], einzel, praefix)
        if s in einzel:
            benutzt.add(s)
        zeilen.append(dict(block="A Transferaufwendungen (Z. 13)", schluessel=s, produkt=r["produkt"],
                           produkt_bez=pn.get(r["produkt"], ""), konto=r["konto"], bezeichnung=r["pos"],
                           einstufung=e, gemeinde=g, grund=grund, beleg=beleg,
                           quelle=f"{DOK} S. {r['seite']}", **{str(j): r.get(j, 0.0) for j in JAHRE}))
    unbenutzt = set(einzel) - benutzt
    if unbenutzt:
        sys.exit(f"Einstufung ohne Konto im Plan: {sorted(unbenutzt)}")
    ges = {j: b for j, b in con.execute(
        "SELECT jahr, betrag_eur FROM wert WHERE planjahr=2027 AND dokument_id=? AND plan='Ergebnisplan' "
        "AND zeile_nr=13 AND ebene='gesamt'", (DOK,))}
    for j in JAHRE:
        sa = sum(z[str(j)] for z in zeilen if z["block"].startswith("A"))
        abgleich.append(("A", j, ges[j], sa, round(ges[j] - sa, 2), "Gesamtergebnisplan Z. 13, S. 120"))

    # Block B: Maßnahmen mit Auszahlungen von Investitionszuwendungen (Anl. 3)
    b_def = [
        ("01.0723", "gemeinde", "Querfurt", "Zuweisung an Stadt Querfurt, 20 % Eigenanteil Städtebaulicher Denkmalschutz", "S. 108"),
        ("01.1123", "gemeinde", "Querfurt", "Zuweisung an Stadt Querfurt, 20 % Eigenanteil Städtebaulicher Denkmalschutz", "S. 108"),
        ("01.1823", "gemeinde", "Querfurt", "Zuweisung an Stadt Querfurt, 20 % Eigenanteil Städtebaulicher Denkmalschutz", "S. 109"),
        ("01.2523", "gemeinde", "Querfurt", "Zuweisung an Stadt Querfurt, 20 % Eigenanteil Städtebaulicher Denkmalschutz", "S. 109"),
        ("04.0027", "gemeinde", "Bad Lauchstädt", "K 2155 Kreuzungsvereinbarung LSBB, Kreisel L 172/K 2155 Bad Lauchstädt", "S. 112"),
        ("04.0028", "gemeinde", "Bad Dürrenberg", "K 2176 Kreuzungsvereinbarung LSBB, L 187 Bad Dürrenberg", "S. 112"),
    ]
    for m, e, g, grund, sei in b_def:
        w = {j: 0.0 for j in JAHRE}
        for j, b in con.execute("SELECT jahr, betrag_eur FROM wert WHERE planjahr=2027 AND dokument_id=? "
                                "AND plan='Investition' AND schluessel=? AND (sachkonto LIKE '2312%' OR sachkonto='096201')",
                                (DOK, m)):
            w[j] += b
        zeilen.append(dict(block="B Investitionszuwendungen (FP Z. 21)", schluessel=m, produkt=m[:0], produkt_bez="",
                           konto="", bezeichnung=grund, einstufung=e, gemeinde=g, grund=grund,
                           beleg=f"{DOK} {sei}", quelle=f"{DOK} {sei}", **{str(j): w[j] for j in JAHRE}))
    gesb = {j: b for j, b in con.execute(
        "SELECT jahr, betrag_eur FROM wert WHERE planjahr=2027 AND dokument_id=? AND plan='Finanzplan' "
        "AND bereich='inv' AND zeile_nr=21 AND ebene='gesamt'", (DOK,))}
    rest = {j: round(gesb[j] - sum(z[str(j)] for z in zeilen if z["block"].startswith("B")), 2) for j in JAHRE}
    if any(rest.values()):
        zeilen.append(dict(block="B Investitionszuwendungen (FP Z. 21)", schluessel="Rest", produkt="", produkt_bez="",
                           konto="", bezeichnung="ohne Maßnahme in Anl. 3 (nur Ist)", einstufung="offen", gemeinde="",
                           grund="Ist ohne Maßnahmenzeile; Empfänger nicht im Plan", beleg=f"{DOK} S. 121",
                           quelle=f"{DOK} S. 121", **{str(j): rest[j] for j in JAHRE}))
    for j in JAHRE:
        sb = sum(z[str(j)] for z in zeilen if z["block"].startswith("B"))
        abgleich.append(("B", j, gesb[j], sb, round(gesb[j] - sb, 2), "Gesamtfinanzplan Z. 21, S. 121"))

    # Block C: Erstattungen an Gemeinden (Z. 14)
    kc = {}
    for s, p, k, pos, j, b, sei in con.execute(q.replace("zeile_nr=?", "zeile_nr=? AND sachkonto LIKE '5452%'"),
                                               (DOK, 14, "konto")):
        kc.setdefault(s, {"produkt": p, "konto": k, "pos": pos, "seite": sei})[j] = b
    port = {o: g for o, g in con.execute("SELECT objekt_id, gemeinde FROM ort_zuordnung WHERE objekt_typ='produkt'")}
    for s, r in sorted(kc.items()):
        st = port.get(r["produkt"])
        grund = "Erstattung an Gemeinden, Empfänger nicht im Plan" + (f" (Standort des Produkts: {st})" if st else "")
        zeilen.append(dict(block="C Erstattungen an Gemeinden (Z. 14)", schluessel=s, produkt=r["produkt"],
                           produkt_bez=pn.get(r["produkt"], ""), konto=r["konto"], bezeichnung=r["pos"],
                           einstufung="offen", gemeinde="", grund=grund, beleg=f"{DOK} S. {r['seite']}",
                           quelle=f"{DOK} S. {r['seite']}", **{str(j): r.get(j, 0.0) for j in JAHRE}))

    fehlt = [z["schluessel"] for z in zeilen if z["einstufung"] == "FEHLT"]
    felder = ["block", "schluessel", "produkt", "produkt_bez", "konto", "bezeichnung", "einstufung", "gemeinde",
              "grund", "beleg", "quelle"] + [str(j) for j in JAHRE]
    with open(HIER / "transferkonten_einstufung.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=felder, delimiter=";")
        w.writeheader()
        for z in zeilen:
            w.writerow({k: (f"{v:.2f}" if isinstance(v, float) else v) for k, v in z.items()})
    with open(HIER / "abgleich_summen.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["block", "jahr", "gesamt_laut_plan", "summe_konten", "rest", "beleg"])
        for a in abgleich:
            w.writerow([a[0], a[1], f"{a[2]:.2f}", f"{a[3]:.2f}", f"{a[4]:.2f}", a[5]])
    # Übersicht je Block, Einstufung und Jahr
    print("Abgleich:")
    for a in abgleich:
        print(" ", a)
    print("Summen je Einstufung (Block A+B, 2027 / 2028):")
    agg = {}
    for z in zeilen:
        key = (z["block"][0], z["einstufung"], z["gemeinde"])
        a = agg.setdefault(key, [0, 0.0, 0.0])
        a[0] += 1; a[1] += z["2027"]; a[2] += z["2028"]
    for k, v in sorted(agg.items()):
        print(f"  {k}: {v[0]} Zeilen, 2027 {v[1]:,.0f}, 2028 {v[2]:,.0f}")
    if fehlt:
        sys.exit(f"ohne Einstufung: {fehlt}")
    if any(a[4] for a in abgleich):
        sys.exit("Abgleich mit Rest ≠ 0")


if __name__ == "__main__":
    main()
