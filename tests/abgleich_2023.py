"""HH 2023: berechnete Budget-/Gesamtwerte (Σ Produkte, Bildseiten) gegen gedruckte Werte anderer Pläne.

Vergleicht je Teilhaushalt und Gesamt, Ergebnisplan Zeilen 1–25:
  - Ansatz 2023 in db/haushalt_2023.sqlite  ↔  Spalte „Ansatz Vorjahr“ im HH 2024 (db/haushalt_2024.sqlite, Textebene)
  - Ansatz 2023  ↔  Finanzplanung 2023 im HH 2022 (db/haushalt_2022.sqlite, falls vorhanden; Abweichungen dort = Planänderung)
Aufruf: python3 -I tests/abgleich_2023.py
"""
import pathlib, sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
Q = """SELECT ebene, COALESCE(budget_kz,''), zeile_nr, betrag_eur, seite FROM wert
       WHERE plan='Ergebnisplan' AND ebene IN ('gesamt','budget') AND jahr=2023 AND art=?"""
a = {(e, k, z): (v, s) for e, k, z, v, s in sqlite3.connect(ROOT / "db/haushalt_2023.sqlite").execute(Q, ("Ansatz",))}
for db, art, name in (("haushalt_2024.sqlite", "Ansatz", "HH 2024, Spalte Ansatz 2023"),
                      ("haushalt_2022.sqlite", "Finanzplanung", "HH 2022, Finanzplanung 2023")):
    if not (ROOT / "db" / db).exists():
        print(f"-- {name}: DB fehlt, nicht geprüft")
        continue
    b = {(e, k, z): (v, s) for e, k, z, v, s in sqlite3.connect(ROOT / "db" / db).execute(Q, (art,))}
    gem = sorted(set(a) & set(b))
    abw = [(k, a[k][0], b[k][0]) for k in gem if abs(a[k][0] - b[k][0]) > 1]
    fehlt = sorted(set(a) - set(b))
    print(f"{'OK ' if not abw else '!! '}{name}: {len(gem)} Werte verglichen, {len(abw)} Abweichungen, "
          f"{len(fehlt)} ohne Gegenwert ({sorted({k[1] for k in fehlt})})")
    g = [x for x in abw if x[0][0] == "gesamt"]
    print(f"   davon Gesamtebene: {len(g)} Abweichungen")
    for k, x, y in (g + [x for x in abw if x[0][0] != "gesamt"])[:20]:
        print(f"   {k}: 2023 berechnet {x:,.2f} / {name} {y:,.2f}")
