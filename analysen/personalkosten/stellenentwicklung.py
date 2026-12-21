"""Stellenplan-Entwicklung 2020–2026 (Ausblick 2027) je Teilhaushalt, Amt und Produkt.

Fragen:
  1. Wo wurden Stellen aufgebaut, wo abgebaut? Top 3 je Ebene (Teilhaushalt, Amt, Produkt).
  2. Welche Veränderungen sind nur Umgliederungen (neue oder geteilte Produktnummern, Umzug zwischen Produkten)?
     Diese werden zusammengefasst und getrennt ausgewiesen, damit kein Scheinaufbau und kein Scheinabbau entsteht.
  3. Welche Stellen sind dauerhaft unbesetzt?

Quellen:
  - Soll und Besetzung je Produkt aus den Teilstellenplänen (Erfassung T4:
    analysen/personal/zeitreihe/ergebnis/teilstellenplaene.csv, Beleg dokument_id + Seite/Zeile dort).
    Soll eines Jahres aus dem eigenen Plan (Spalte Haushaltsjahr), 2023 aus der Vorjahresspalte des Plans 2024.
    Besetzung am 30.06. eines Jahres und das zugehörige Soll aus der Vorjahresspalte des Folgeplans.
  - Ämterzuordnung einheitlich nach Plan 2027 (analysen/personal/ergebnis_2027/produkt_2027.csv, HH2027_T1 S. 15),
    für entfallene Produkte die Zuordnung aus langfrist.py (T4). Umzüge ganzer Produkte zwischen Ämtern sind damit
    herausgerechnet (z. B. Musikschulen).
  - Teilhaushalt = erste zwei Stellen des Amtskennzeichens (Berechtigungsbudgets liegen je Teilhaushalt).

Aufruf: python3 -I analysen/personalkosten/stellenentwicklung.py
"""
import csv
import sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIER = Path(__file__).resolve().parent
OUT = HIER / "out"
TSP = ROOT / "analysen/personal/zeitreihe/ergebnis/teilstellenplaene.csv"
P2027 = ROOT / "analysen/personal/ergebnis_2027/produkt_2027.csv"

VON, BIS, PLAN = 2020, 2026, 2027   # Stellen bis zum letzten Plan mit bekannter Besetzung (30.06.2026)
SOLL_QUELLE = {2020: (2020, "soll_hj"), 2021: (2021, "soll_hj"), 2023: (2024, "soll_vj"),
               2024: (2024, "soll_hj"), 2025: (2025, "soll_hj"), 2026: (2026, "soll_hj"), 2027: (2027, "soll_hj")}
SCHRITTE = [2020, 2021, 2023, 2024, 2025, 2026, 2027]
# Besetzung am 30.06. des Jahres j: Vorjahresspalten des Plans j+1
STICHTAGE = {2019: 2020, 2020: 2021, 2023: 2024, 2024: 2025, 2025: 2026, 2026: 2027}
DAUERHAFT = [2023, 2024, 2025, 2026]  # vier aufeinanderfolgende Stichtage
SCHWELLE_FREI = 1.0                    # mindestens eine volle Stelle an jedem Stichtag frei
AUFWAND_JE_STELLE = None               # aus out/stellschrauben.csv (S5), gleicher Wert wie im Modell

# Produkte, die es 2027 nicht mehr gibt: Zuordnung wie langfrist.py (T4), [E]
AMT_ENTFALLEN = {
    "21623": "04-1", "31332": "06-2", "31352": "06-2", "11113": "01-2", "11181": "01-1",
    "21614": "04-1", "21618": "04-1", "22114": "04-1", "31131": "06-1", "36751": "07",
    "31322": "06-2", "31342": "06-2", "53611": "05-1",
}

# Umgliederungen: Produktnummern neu, geteilt oder zusammengelegt. Erkennung: Nummer entsteht oder entfällt
# im Zeitraum, und im selben Planjahr sinkt ein fachlich gleiches Produkt um etwa denselben Wert.
# Diese Produkte werden als eine Einheit gezählt; die verschobenen Stellen stehen getrennt in der Tabelle.
UMGLIEDERUNGEN = [
    ("Eingliederungshilfe", ["31131", "31411"],
     "31131 entfällt 2021, 31411 neu (Bundesteilhabegesetz): −25,9 / +28,5"),
    ("Leistungen an Asylbewerber", ["31311", "31321", "31322", "31331", "31332", "31341", "31342", "31351", "31352"],
     "31311 bis 2023 auf 31321–31352 aufgeteilt: −11,3 / +9,3"),
    ("Erziehungshilfen und Inobhutnahme", ["36331", "36332", "36341", "36342", "36343", "36363"],
     "36342 Inobhutnahmen 2023 neu, zugleich 36332 und 36341 gesunken; 36363 2026 neu"),
    ("Organisation, Controlling, Datenschutz", ["11162", "11115", "11163", "11164"],
     "11163/11164 2025 und 11115 2026 neu, zugleich 11162 gesunken: −3,4 / +2,0 (2026)"),
    ("Beistandschaft und Sonderdienste Jugend", ["36351", "36352", "36353", "36354"],
     "36351 bis 2024 auf 36352–36354 aufgeteilt: −7,7 / +12,1"),
    ("Brandschutz", ["12621", "12622"],
     "12622 Brandsicherheitsschauen 2024 aus 12621 gelöst: −4,1 / +4,0"),
    ("Kreisschulen, Umwandlung in Gemeinschaftsschulen", ["21614", "21913", "21623", "21914", "22114", "22118"],
     "Sekundar- zu Gemeinschaftsschulen, Förderschule neu nummeriert"),
    ("Abfallwirtschaft", ["53710", "53711"],
     "53711 duale Systeme 2023 aus 53710 gelöst"),
]
# Umgliederung nach dem Betrachtungszeitraum, nur für den Ausblick 2027
# 24322 hieß 2023–2026 „IT Schulen/Medienzentrum“ (HH2024_KF S. 113): der Aufbau 2021–2023 ist echte neue Aufgabe.
UMGLIEDERUNG_2027 = ("Schul-IT", ["24322", "11161"],
                     "2027 wandern 11,9 Stellen vom Medienzentrum (24322) in die IT (11161)")


def f(v):
    return float(v) if v not in ("", None) else 0.0


def de(x, n=1, vz=False):
    s = f"{x:+,.{n}f}" if vz else f"{x:,.{n}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def lade():
    tsp = defaultdict(dict)
    namen = {}
    for r in csv.DictReader(open(TSP, encoding="utf-8"), delimiter=";"):
        tsp[int(r["haushaltsjahr"])][r["produkt_nr"]] = r
        namen[r["produkt_nr"]] = r["bezeichnung"].strip()
    soll = {j: {p: f(x[k]) for p, x in tsp[pj].items()} for j, (pj, k) in SOLL_QUELLE.items()}
    frei = {j: {p: (f(x["soll_vj"]), f(x["ist_30_06_vj"])) for p, x in tsp[pj].items()} for j, pj in STICHTAGE.items()}
    belege = {j: sorted({x["dokument_id"] for x in tsp[pj].values()}) for j, (pj, _) in SOLL_QUELLE.items()}
    return soll, frei, namen, belege


def zuordnung():
    amt, amtname = {}, {}
    for r in csv.DictReader(open(P2027, encoding="utf-8"), delimiter=";"):
        amt[r["produkt_nr"]] = r["amt_kz"]
        amtname[r["amt_kz"]] = r["amt"]
    for p, a in AMT_ENTFALLEN.items():
        amt.setdefault(p, a)
    # 36363 steht 2027 ohne Amt (S. 15), gehört nach Teilhaushalt 07 (HH2027_T1, Produktliste) zum Jugendamt [E]
    if amt.get("36363") in (None, "ohne"):
        amt["36363"] = "07"
    con = sqlite3.connect(ROOT / "db/haushalt.sqlite")
    thname = {k: n for k, n in con.execute(
        "select budget_kz, bezeichnung from budget where haushaltsjahr=2027 and art='Fachbudget'")}
    con.close()
    return amt, amtname, thname


def einheiten(alle):
    """Produkt -> Einheit (Produkt oder Umgliederung)."""
    e = {p: p for p in alle}
    for name, ps, _ in UMGLIEDERUNGEN:
        for p in ps:
            e[p] = "U:" + name
    return e


def main():
    global AUFWAND_JE_STELLE
    for r in csv.DictReader(open(OUT / "stellschrauben.csv", encoding="utf-8"), delimiter=";"):
        if r["nr"] == "S5":
            AUFWAND_JE_STELLE = -float(r["wirkung_eur_jahr"]) / 10
    soll, frei, namen, belege = lade()
    amt, amtname, thname = zuordnung()
    alle = sorted(set().union(*[soll[j] for j in SCHRITTE]))
    ohne = [p for p in alle if p not in amt]
    if ohne:
        raise SystemExit(f"Produkte ohne Amt: {ohne}")
    th = {p: amt[p][:2] for p in alle}
    einh = einheiten(alle)

    # ---- Produkte
    prod_rows = []
    for p in alle:
        prod_rows.append({
            "produkt_nr": p, "produkt": namen.get(p, ""), "amt_kz": amt[p], "th": th[p], "einheit": einh[p],
            **{f"soll_{j}": round(soll[j].get(p, 0.0), 3) for j in SCHRITTE},
            "diff": round(soll[BIS].get(p, 0) - soll[VON].get(p, 0), 3),
            "diff_plan": round(soll[PLAN].get(p, 0) - soll[BIS].get(p, 0), 3),
        })
    schreibe("stellen_produkt_2020-2027.csv", prod_rows)

    # ---- Ebenen
    def agg(schluessel, label):
        d = defaultdict(lambda: defaultdict(float))
        for p in alle:
            k = schluessel(p)
            for j in SCHRITTE:
                d[k][j] += soll[j].get(p, 0.0)
        rows = []
        for k, v in d.items():
            rows.append({"ebene": label, "einheit": k, **{f"soll_{j}": round(v[j], 3) for j in SCHRITTE},
                         "diff": round(v[BIS] - v[VON], 3), "diff_plan": round(v[PLAN] - v[BIS], 3)})
        return rows

    ebenen = {"Teilhaushalt": agg(lambda p: th[p], "Teilhaushalt"),
              "Amt": agg(lambda p: amt[p], "Amt"),
              "Produkt": agg(lambda p: einh[p], "Produkt")}

    def name(ebene, k):
        if ebene == "Teilhaushalt":
            return f"TH {k} {thname.get(k, '')}"
        if ebene == "Amt":
            return f"{k} {amtname.get(k, '')}"
        if k.startswith("U:"):
            return k[2:] + " (umgegliedert)"
        return f"{k} {namen.get(k, '')}"

    top = []
    for ebene, rows in ebenen.items():
        auf = [r for r in sorted(rows, key=lambda r: -r["diff"]) if r["diff"] > 0][:3]
        ab = [r for r in sorted(rows, key=lambda r: r["diff"]) if r["diff"] < 0][:3]
        for richtung, liste in (("Aufbau", auf), ("Abbau", ab)):
            for i, r in enumerate(liste, 1):
                top.append({"ebene": ebene, "richtung": richtung, "rang": i, "einheit": r["einheit"],
                            "name": name(ebene, r["einheit"]), "soll_von": r[f"soll_{VON}"], "soll_bis": r[f"soll_{BIS}"],
                            "diff": r["diff"]})
    schreibe("stellen_top3.csv", top)
    # größte Treiber (Produkte bzw. Umgliederungen) in den drei Ämtern mit dem größten Aufbau
    treiber = []
    for r in [t_ for t_ in top if t_["ebene"] == "Amt" and t_["richtung"] == "Aufbau"]:
        e_ = defaultdict(lambda: [0.0, 0.0])
        for p in alle:
            if amt[p] == r["einheit"]:
                e_[einh[p]][0] += soll[VON].get(p, 0.0)
                e_[einh[p]][1] += soll[BIS].get(p, 0.0)
        for k, (a0, a1) in sorted(e_.items(), key=lambda t: -(t[1][1] - t[1][0]))[:2]:
            treiber.append({"amt_kz": r["einheit"], "einheit": k, "name": name("Produkt", k), "diff": round(a1 - a0, 3)})
    schreibe("stellen_treiber_aemter.csv", treiber)
    for ebene, rows in ebenen.items():
        for r in rows:
            r["name"] = name(ebene, r["einheit"])
    schreibe("stellen_ebenen.csv", [r for rows in ebenen.values() for r in rows])

    # ---- Umgliederungen: brutto verschobene Stellen je Planjahr = min(Abgänge, Zugänge) innerhalb der Einheit
    umg = []
    for name_, ps, beleg in UMGLIEDERUNGEN + [UMGLIEDERUNG_2027]:
        brutto = 0.0
        for a, b in zip(SCHRITTE, SCHRITTE[1:]):
            if name_ != UMGLIEDERUNG_2027[0] and b > BIS:
                continue
            if name_ == UMGLIEDERUNG_2027[0] and b != PLAN:
                continue
            d = [soll[b].get(p, 0) - soll[a].get(p, 0) for p in ps]
            brutto += min(-sum(x for x in d if x < 0), sum(x for x in d if x > 0))
        s0 = sum(soll[VON].get(p, 0) for p in ps)
        s1 = sum(soll[BIS].get(p, 0) for p in ps)
        s2 = sum(soll[PLAN].get(p, 0) for p in ps)
        umg.append({"einheit": name_, "produkte": " ".join(ps), "zeitraum": "2027" if name_ == UMGLIEDERUNG_2027[0] else f"{VON}–{BIS}",
                    "verschoben_brutto": round(brutto, 2), "soll_2020": round(s0, 2), "soll_bis": round(s1, 2),
                    "soll_2027": round(s2, 2), "netto": round(s1 - s0, 2), "erkennung": beleg})
    schreibe("stellen_umgliederungen.csv", umg)

    # ---- Dauerhaft unbesetzt
    stich = []
    for j in sorted(frei):
        s = sum(a for a, _ in frei[j].values())
        b = sum(x for _, x in frei[j].values())
        stich.append({"stichtag": f"30.06.{j}", "soll": round(s, 1), "besetzt": round(b, 1), "frei": round(s - b, 1),
                      "frei_proz": round(100 * (s - b) / s, 1), "plan": f"Teilstellenpläne {STICHTAGE[j]}"})
    schreibe("stellen_frei_stichtage.csv", stich)
    dauer = []
    sockel_alle = 0.0
    for p in alle:
        if not all(p in frei[j] for j in DAUERHAFT):
            continue
        fr = [frei[j][p][0] - frei[j][p][1] for j in DAUERHAFT]
        sockel = min(fr)
        if sockel > 0:
            sockel_alle += sockel
        if sockel >= SCHWELLE_FREI:
            dauer.append({"produkt_nr": p, "produkt": namen.get(p, ""), "amt_kz": amt[p],
                          **{f"frei_{j}": round(x, 2) for j, x in zip(DAUERHAFT, fr)},
                          "soll_2026": round(frei[2026][p][0], 2), "sockel_frei": round(sockel, 2)})
    dauer.sort(key=lambda r: -r["sockel_frei"])
    schreibe("stellen_dauerhaft_frei.csv", dauer)

    # ---- Kennwerte für den Bericht
    ges = {j: sum(soll[j].values()) for j in SCHRITTE}
    kenn = {
        "soll_2020": ges[VON], "soll_2025": ges[2025], "soll_2026": ges[BIS], "soll_2027": ges[PLAN],
        "umg_brutto": sum(u["verschoben_brutto"] for u in umg if u["zeitraum"] != "2027"),
        "frei_mittel": sum(s["frei"] for s in stich if int(s["stichtag"][-4:]) in DAUERHAFT) / len(DAUERHAFT),
        "frei_proz_mittel": sum(s["frei_proz"] for s in stich if int(s["stichtag"][-4:]) in DAUERHAFT) / len(DAUERHAFT),
        "dauer_n": len(dauer), "dauer_sockel": sum(r["sockel_frei"] for r in dauer), "sockel_alle": sockel_alle,
        "je_stelle": AUFWAND_JE_STELLE,
    }
    with open(OUT / "stellen_kennwerte.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["kennwert", "wert"])
        for k, v in kenn.items():
            w.writerow([k, round(v, 3)])
    print(f"Soll {de(ges[VON])} -> {de(ges[BIS])} -> {de(ges[PLAN])}; Umgliederungen brutto {de(kenn['umg_brutto'])}; "
          f"dauerhaft frei {len(dauer)} Produkte, Sockel {de(kenn['dauer_sockel'])} (alle {de(sockel_alle)})")
    print("Belege Soll:", {j: belege[j] for j in SCHRITTE})


def schreibe(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
