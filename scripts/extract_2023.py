"""Haushaltsplan 2023 (BV 446/2023) → data/hh2023/plaene.csv.

Besonderheit: Im HH-Plan 2023 sind Gesamtergebnisplan (S. 106), Gesamtfinanzplan (S. 107–108) sowie je Teilhaushalt
Teilergebnisplan und Teilfinanzplan A nur als Bild ohne Textebene gedruckt (Liste BILDSEITEN). Die Produkt-
und Kontenebene der Teilergebnispläne hat eine Textebene und wird mit scripts/extract_vorjahre.py gelesen.

Vorgehen (keine OCR-Werte in der DB, Regel P: nichts raten):
  1. Produkt- und Kontowerte aus der Textebene (data/hh2023/plaene_text.csv).
  2. Teilergebnisplan je Teilhaushalt und Gesamtergebnisplan als Summe der Produkte BERECHNET (Spalte hinweis
     „berechnet: Σ Produkte …; gedruckt nur als Bild S. x“). Seite = Bildseite, auf der der Wert gedruckt steht.
  3. Teilfinanzpläne und Gesamtfinanzplan: Lücke (nur Bild, keine Produktebene zum Nachrechnen).
Prüfung der berechneten Werte gegen Satzung § 1, JA 2023 (Spalte Plan), HH 2024 (Spalte Ansatz 2023), HH 2022
(Finanzplanung 2023), JA 2021 (Ergebnis): tests/plausi_vorjahre.py 2023 und tests/abgleich_2023.py.

Aufruf: python3 -I scripts/extract_2023.py   (nach extract_vorjahre.py … plaene_text.csv 2023)
"""
import collections, csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data" / "hh2023"
BILDSEITEN = {"gesamt": {"Ergebnisplan": 106, "Finanzplan": "107–108"},
              "01": (262, 263), "02": (284, 285), "03": (320, 321), "04": (350, 351), "05": (488, 489),
              "06": (518, 519), "07": (601, 602), "08": (646, 647), "09": (679, 680), "10": (724, 725)}
FIELDS = ["dokument_id", "seite", "plan", "ebene", "budget_kz", "produkt_nr", "sachkonto", "bereich",
          "zeile_nr", "position", "jahr", "art", "betrag_eur", "hinweis"]

if __name__ == "__main__":
    rows = list(csv.DictReader(open(D / "plaene_text.csv")))
    summe, pos = collections.defaultdict(float), {}
    for r in rows:
        if r["ebene"] != "produkt" or r["plan"] != "Ergebnisplan":
            continue
        z = int(r["zeile_nr"])
        for k in ((r["budget_kz"], z, r["jahr"], r["art"]), ("", z, r["jahr"], r["art"])):
            summe[k] += float(r["betrag_eur"])
        pos.setdefault(z, r["position"])
    out = [dict(r, hinweis="Textebene") for r in rows]
    for (kz, z, jahr, art), v in sorted(summe.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
        seite = BILDSEITEN[kz][0] if kz else BILDSEITEN["gesamt"]["Ergebnisplan"]
        quelle = f"Σ Produkte TH {kz}" if kz else "Σ aller Produkte"
        out.append(dict(dokument_id="HH2023_HP", seite=seite, plan="Ergebnisplan", ebene="budget" if kz else "gesamt",
                        budget_kz=kz, produkt_nr="", sachkonto="", bereich="", zeile_nr=z, position=pos[z], jahr=jahr,
                        art=art, betrag_eur=round(v, 2),
                        hinweis=f"berechnet: {quelle} (Textebene); gedruckt nur als Bild S. {seite}"))
    with open(D / "plaene.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS)
        wr.writeheader()
        wr.writerows(out)
    print(f"{D / 'plaene.csv'}: {len(out)} Werte, davon berechnet {len(summe)}")
