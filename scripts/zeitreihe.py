"""Zeitreihen über die Haushaltsjahre aus den Jahres-DBs (db/haushalt*.sqlite) → data/zeitreihe/*.csv.

1) zeitreihe_werte.csv (lang): jeder gedruckte Wert ohne Sachkonto aus Ergebnis- und Finanzplan (Gesamt, Budget, Produkt)
   mit Quelle (Planjahr des Dokuments), Art (Ergebnis/Ansatz/Finanzplanung), dokument_id und Seite.
2) plan_ist.csv: je Produkt/Budget/Gesamt und Ergebniszeile: Ansatz eines Jahres (aus dem Plan des Jahres und aus der
   Vorjahresspalte des Folgeplans, die Nachträge enthalten kann) gegenüber der Ergebnisspalte des Plans zwei Jahre später
   (vorläufiges Ergebnis laut Plan, nicht der Jahresabschluss). Differenz gegen den Ansatz laut Folgeplan (sonst Planjahr).
3) fp_wandernd.csv: Wert für ein Zieljahr, wie ihn die Pläne nacheinander ausweisen (Finanzplanung → Ansatz).

Nur Fakten aus den DBs; Differenzen sind Rechnungen (Spalten diff_*). Aufruf: python3 -I scripts/zeitreihe.py
"""
import csv, sqlite3, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "zeitreihe"
DBS = sorted(p for p in (ROOT / "db").glob("haushalt*.sqlite"))
# DBs mit zusätzlichem Planstand „Entwurf“ nur für Produktwerte, die der Beschluss nicht druckt (2021: Ist 2019 aus dem
# Entwurf HH 2021; 2022: Ist 2020 und Ansatz 2021 aus dem Entwurf HH 2022)
NUR_IST_ENTWURF = {"haushalt_2021.sqlite", "haushalt_2022.sqlite"}


def lade():
    rows = []
    for f in DBS:
        con = sqlite3.connect(f)
        pj = con.execute("SELECT MIN(planjahr) FROM wert").fetchone()[0]
        staende = [r[0] for r in con.execute("SELECT DISTINCT planstand FROM wert")]
        if f.name in NUR_IST_ENTWURF:  # Zusatz „Entwurf“ enthält nur vorläufiges Ist, Zeitreihen nutzen den Beschluss
            staende = [s for s in staende if s != "Entwurf"]
        if len(staende) != 1:  # ausdrückliche Wahl nötig, sobald eine DB mehrere Planstände in wert führt (Hinweis P)
            raise SystemExit(f"{f.name}: mehrere Planstände in wert {staende} – Auswahl in zeitreihe.py festlegen")
        stand = staende[0]
        for r in con.execute("""
                SELECT plan, ebene, COALESCE(produkt_nr, budget_kz, 'gesamt'), bereich, zeile_nr, position, jahr, art,
                       betrag_eur, dokument_id, seite
                FROM wert WHERE anlage_zeile_id IS NULL AND sachkonto IS NULL AND plan IN ('Ergebnisplan','Finanzplan')
                  AND ebene IN ('gesamt','budget','produkt') AND planstand = ?""", (stand,)):
            plan, eb, key, ber, z, pos, j, art, v, dok, s = r
            rows.append(dict(quelle_planjahr=pj, quelle_planstand=stand, plan=plan, ebene=eb, schluessel=key,
                             bereich=ber or "", zeile_nr=z, position=(pos or "").split(" Produkt :")[0].split(" (")[0][:120], jahr=j,
                             art=art, betrag_eur=v, dokument_id=dok, seite=s))
    return rows


def schreibe(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";"); wr.writeheader(); wr.writerows(rows)
    print(name, len(rows))


def main():
    rows = lade()
    schreibe("zeitreihe_werte.csv", rows)
    idx = {}
    for r in rows:
        idx[(r["plan"], r["ebene"], r["schluessel"], r["bereich"], r["zeile_nr"], r["jahr"], r["art"], r["quelle_planjahr"])] = r
    keys = {(r["plan"], r["ebene"], r["schluessel"], r["bereich"], r["zeile_nr"]): r["position"] for r in rows}
    jahre = sorted({r["jahr"] for r in rows})
    pjs = sorted({r["quelle_planjahr"] for r in rows})
    g = lambda k, j, art, pj: idx.get((*k, j, art, pj))
    pi = []
    for k, pos in sorted(keys.items(), key=lambda x: tuple(str(v) for v in x[0])):
        if k[0] != "Ergebnisplan":
            continue
        for j in jahre:
            a0, a1, e = g(k, j, "Ansatz", j), g(k, j, "Ansatz", j + 1), g(k, j, "Ergebnis", j + 2)
            if not e or not (a0 or a1):
                continue
            ist = e["betrag_eur"]
            pi.append(dict(plan=k[0], ebene=k[1], schluessel=k[2], zeile_nr=k[4], position=pos, jahr=j,
                           ansatz_planjahr=a0["betrag_eur"] if a0 else None,
                           beleg_ansatz_planjahr=f"{a0['dokument_id']} S. {a0['seite']}" if a0 else "",
                           ansatz_lt_folgeplan=a1["betrag_eur"] if a1 else None,
                           beleg_ansatz_folgeplan=f"{a1['dokument_id']} S. {a1['seite']}" if a1 else "",
                           stand_ansatz_planjahr=a0["quelle_planstand"] if a0 else "",
                           stand_ansatz_folgeplan="Vorjahresspalte HH " + str(j + 1) + " (kann Nachträge enthalten)" if a1 else "",
                           ergebnis_lt_plan=ist, beleg_ergebnis=f"{e['dokument_id']} S. {e['seite']}",
                           diff_ergebnis_minus_ansatz_folgeplan=round(ist - (a1 or a0)["betrag_eur"], 2)))
    # Ist laut Jahresabschluss (data/ja/ja_eckwerte.csv, scripts/extract_ja.py) für die Gesamtzeilen 9/17/18/22
    jaf = ROOT / "data" / "ja" / "ja_eckwerte.csv"
    ja = {}
    if jaf.exists():
        zmap = {("Ordentliches Ergebnis", "Erträge"): 9, ("Ordentliches Ergebnis", "Aufwendungen"): 17,
                ("Ordentliches Ergebnis", "Ergebnis"): 18, ("Jahresergebnis", "Jahresergebnis"): 22}
        for r in csv.DictReader(open(jaf, encoding="utf-8"), delimiter=";"):
            z = zmap.get((r["abschnitt"], r["position"]))
            if r["rechenwerk"] == "Ergebnisrechnung" and z and r["spalte"].startswith("Ergebnis"):
                ja[(z, int(r["ja_jahr"]))] = (float(r["betrag_eur"]), f"{r['dokument_id']} S. {r['seite']}")
    for r in pi:
        x = ja.get((r["zeile_nr"], r["jahr"])) if r["ebene"] == "gesamt" else None
        r["ist_lt_jahresabschluss"], r["beleg_jahresabschluss"] = (x[0], x[1]) if x else (None, "")
    schreibe("plan_ist.csv", pi)
    fp = []
    for k, pos in sorted(keys.items(), key=lambda x: tuple(str(v) for v in x[0])):
        for t in jahre:
            werte = []
            for pj in pjs:
                r = g(k, t, "Finanzplanung" if pj < t else "Ansatz", pj) if pj <= t else None
                if r:
                    werte.append((pj, r))
            if len(werte) < 2:
                continue
            d = dict(plan=k[0], ebene=k[1], schluessel=k[2], bereich=k[3], zeile_nr=k[4], position=pos, zieljahr=t)
            for pj, r in werte:
                d[f"lt_hh{pj}"] = r["betrag_eur"]; d[f"beleg_hh{pj}"] = f"{r['dokument_id']} S. {r['seite']}"
            d["diff_letzter_minus_erster"] = round(werte[-1][1]["betrag_eur"] - werte[0][1]["betrag_eur"], 2)
            fp.append(d)
    cols = ["plan", "ebene", "schluessel", "bereich", "zeile_nr", "position", "zieljahr"] + \
           [c for pj in pjs for c in (f"lt_hh{pj}", f"beleg_hh{pj}")] + ["diff_letzter_minus_erster"]
    fp = [{c: r.get(c, "") for c in cols} for r in fp]
    schreibe("fp_wandernd.csv", fp)


if __name__ == "__main__":
    main()
