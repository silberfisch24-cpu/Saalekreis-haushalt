"""T28 Stufe 3: Inventar aller Produkte HH 2027 mit Zielen, Grund- und Kennzahlen.

Liest db/haushalt.sqlite und schreibt analysen/kennzahlen/produkte_inventar.csv (eine Zeile je Produkt)
und analysen/kennzahlen/kennzahlen_hh2027.csv (eine Zeile je Produkt und Grund-/Kennzahl, Werte 2025–2027).
Aufruf aus dem Repo-Root: python3 -I analysen/kennzahlen/erzeuge_inventar.py
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "db" / "haushalt.sqlite"
OUT = ROOT / "analysen" / "kennzahlen"
PJ = 2027


def main():
    c = sqlite3.connect(DB)
    produkte = c.execute(
        "select p.produkt_nr, p.bezeichnung, p.budget_kz, p.rechtsbindungsgrad, p.seite_von, p.seite_bis "
        "from produkt p where p.haushaltsjahr=? order by p.produkt_nr", (PJ,)).fetchall()
    budget = dict(c.execute("select produkt_nr, budget_kz from budget_produkt where haushaltsjahr=?", (PJ,)).fetchall())
    art = dict(c.execute("select schluessel, kategorie from aufgabenart where ebene='produkt'").fetchall())

    def wert(nr, zeile, jahr, a):
        r = c.execute("select betrag_eur, seite from wert where ebene='produkt' and planjahr=? and schluessel=? "
                      "and zeile_nr=? and jahr=? and art=?", (PJ, nr, zeile, jahr, a)).fetchone()
        return r if r else (None, None)

    def text(nr, titel):
        r = c.execute("select t.text, t.seite_von from textabschnitt t join textabschnitt_bezug b using(abschnitt_id) "
                      "where b.schluessel=? and t.dokument_id='HH2027_T1' and t.titel=?", (nr, titel)).fetchone()
        return (" ".join(r[0].split()), r[1]) if r else ("", None)

    zeilen, kz_zeilen = [], []
    for nr, bez, bkz, rb, s_von, s_bis in produkte:
        zb27, s27 = wert(nr, 25, 2027, "Ansatz")
        zb25, _ = wert(nr, 25, 2025, "Ergebnis")
        auf27, _ = wert(nr, 17, 2027, "Ansatz")
        ziele, s_ziel = text(nr, "Ziele")
        kz = c.execute("select tabelle, kennzahl, einheit, count(*), min(seite) from kennzahl where planjahr=? "
                       "and produkt_nr=? group by tabelle, kennzahl order by tabelle, kennzahl", (PJ, nr)).fetchall()
        n_g = sum(1 for k in kz if k[0] == "Grundzahlen")
        n_k = sum(1 for k in kz if k[0] == "Kennzahlen")
        zeilen.append({
            "produkt_nr": nr, "bezeichnung": bez, "produktgruppe": nr[:3], "budget": budget.get(nr, bkz or ""),
            "aufgabenart": art.get(nr, ""), "rechtsbindungsgrad_hh": (rb or "").replace("\n", " "),
            "zuschuss_ist_2025": "" if zb25 is None else round(-zb25), "zuschuss_plan_2027": "" if zb27 is None else round(-zb27),
            "aufwand_plan_2027": "" if auf27 is None else round(auf27),
            "anzahl_grundzahlen": n_g, "anzahl_kennzahlen": n_k,
            "grundzahlen": " | ".join(k[1] for k in kz if k[0] == "Grundzahlen"),
            "kennzahlen": " | ".join(k[1] for k in kz if k[0] == "Kennzahlen"),
            "ziele": ziele, "beleg": f"HH2027_T1 S. {s_von}–{s_bis}" + (f", Ziele S. {s_ziel}" if s_ziel else ""),
        })
        for tab, name, einheit, _, seite in kz:
            werte = dict(((j, a), w) for j, a, w in c.execute(
                "select jahr, art, wert from kennzahl where planjahr=? and produkt_nr=? and tabelle=? and kennzahl=?",
                (PJ, nr, tab, name)))
            g = lambda j: next((w for (jj, a), w in werte.items() if jj == j), "")
            reihe = [g(j) for j in (2026, 2027, 2028, 2029, 2030)]
            kz_zeilen.append({
                "produkt_nr": nr, "bezeichnung": bez, "aufgabenart": art.get(nr, ""), "tabelle": tab, "kennzahl": name,
                "einheit": einheit or "", "ist_2025": g(2025), "plan_2026": g(2026), "plan_2027": g(2027), "plan_2030": g(2030),
                "plan_konstant_2027_2030": "ja" if all(x != "" for x in reihe[1:]) and len(set(reihe[1:])) == 1 else "nein",
                "beleg": f"HH2027_T1 S. {seite}",
            })

    # Rang nach Zuschussbedarf 2027 (für die Recherchetiefe)
    rang = sorted((z for z in zeilen if z["zuschuss_plan_2027"] != ""), key=lambda z: -z["zuschuss_plan_2027"])
    for i, z in enumerate(rang, 1):
        z["rang_zuschuss_2027"] = i
    for z in zeilen:
        z.setdefault("rang_zuschuss_2027", "")
        z["recherchetiefe"] = "tief" if (z["aufgabenart"] == "freiwillig" or (z["rang_zuschuss_2027"] != "" and z["rang_zuschuss_2027"] <= 25)) else "gruppe"

    for name, rows in (("produkte_inventar.csv", zeilen), ("kennzahlen_hh2027.csv", kz_zeilen)):
        with open(OUT / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
            w.writeheader()
            w.writerows(rows)
    print(f"{len(zeilen)} Produkte, {len(kz_zeilen)} Grund-/Kennzahlen, tief: {sum(z['recherchetiefe']=='tief' for z in zeilen)}")


if __name__ == "__main__":
    main()
