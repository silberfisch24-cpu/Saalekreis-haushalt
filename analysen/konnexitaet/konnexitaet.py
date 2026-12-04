"""Auswertung Konnexität (T12): Wer bezahlt die Aufgaben, die Bund und Land dem Kreis zuweisen?

Grundlage allein HH 2027 (db/haushalt.sqlite, dokument_id HH2027_T1): Teilergebnispläne je Produkt und Sachkonto,
Jahre 2025 (Ergebnis) bis 2030 (Finanzplanung). Aufruf aus dem Repo-Root:
    python3 -I analysen/konnexitaet/konnexitaet.py

Kennzeichen: Fakt (Planwert mit Seite) · [R] Rechnung · [E] Einstufung · [M] Modellrechnung.
- Aufgabenzuordnung und Wirkungskreis nach Rechtslage: [E], Datei aufgaben.csv (Belege R-Qxx aus docs/06_RECHTSGRUNDLAGEN.md).
- Geldgeber je Ertragskonto: [E] nach analysen/gegenfinanzierung/GELDGEBER_KONTEN.md (Regel geldgeber() im Atlas),
  mit einer begründeten Ausnahme (31161 Konto 448100, siehe UMDEUTUNG).
- Gemeinkosten der Querschnittsdienste: [M], Schlüssel Personalaufwand.
"""
import csv, json, sqlite3, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIER = Path(__file__).resolve().parent
OUT = HIER / "out"
DOK = "HH2027_T1"
JAHRE = [2025, 2026, 2027, 2028, 2029, 2030]

def geldgeber(kto, pr):
    """Wie geldgeber() in dashboard/index.html (Einstufung T11, geprüft T5)."""
    k = str(kto or "")
    if pr == "61111" or re.match(r"^(461500|461700|469300)$", k): return "allg"
    if re.match(r"^(453100|453400|458|459101|459102)", k): return "ohne"
    if re.match(r"^(4190|4191|4192|4193|4140|4480)", k): return "bund"
    if re.match(r"^(405|411|413|4141|4481)", k): return "land"
    if re.match(r"^(418|4142)", k) or (k.startswith("4482") and k != "448206"): return "gem"
    return "dritte"

# Begründete Umdeutung [E]: Das Konto heißt „Kostenerstattung vom Land“, das Geld stammt aber vom Bund. Nach § 46a Abs. 1
# SGB XII erstattet der Bund den Ländern 100 % der Nettoausgaben für Geldleistungen der Grundsicherung im Alter und bei
# Erwerbsminderung; das Land leitet sie an die Kreise weiter (R-Q05, 06_RECHTSGRUNDLAGEN B.4).
UMDEUTUNG = {("31161", "448100"): "bund"}

# Durchleitungen [E]: Geld, das der Kreis in gleicher Höhe weitergibt (Ertragskonto, Aufwandskonto im selben Produkt).
# Sie finanzieren keine Kosten des Kreises und werden für die Grafik herausgerechnet (Betrag = kleinerer der beiden Werte).
DURCHLEITUNG = [("31241", "419200", "546400", "Grundsicherungsgeld SGB II (Bund) an das Jobcenter, S. 569"),
                ("31251", "419300", "546500", "Eingliederung SGB II (Bund) an das Jobcenter, S. 571"),
                ("31211", "448000", "531506", "Kostenerstattung vom Bund an den Eigenbetrieb für Arbeit, S. 562"),
                ("36111", "414107", "531207", "Kita-Zuweisung des Landes an die Gemeinden, S. 629–630"),
                ("36111", "448104", "545204", "Geschwisterregelung § 13 KiFöG (Land) an die Gemeinden, S. 629–630"),
                ("54711", "414114", "531602", "Landesmittel Investitionen ÖPNV an die HAVAG, S. 618 (wie GELDGEBER_KONTEN.md)"),
                ("54711", "414110", "531210", "Landesmittel Investitionen ÖPNV an Gemeinden, S. 618")]

# FAG-/Deckungsmittelkonten, deren Geld vom Bund stammt: 405300 „Sonderbedarfs-Bundesergänzungszuweisungen und Landesmittel“
# führt der Vorbericht als „SoBEZ Bund“ (S. 72) [E].
FAG_BUND = {"405300"}

def lade_aufgaben():
    with open(HIER / "aufgaben.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    for r in rows:
        r["produkte"] = [p.strip() for p in r["produkte"].split(",") if p.strip()]
        r["fag_zuordnung"] = [k.strip() for k in r["fag_zuordnung"].split(",") if k.strip()]
    return rows

def main():
    c = sqlite3.connect(ROOT / "db" / "haushalt.sqlite")
    q = lambda s, a=(): c.execute(s, a).fetchall()
    # Produktzeilen (Zeilen 9–25) und Seiten
    prod = {}
    for pr, z, j, b, s in q("""SELECT produkt_nr, zeile_nr, jahr, betrag_eur, seite FROM wert WHERE dokument_id=? AND
            plan='Ergebnisplan' AND ebene='produkt' AND planjahr=2027""", (DOK,)):
        d = prod.setdefault(pr, {"z": {}, "seiten": set()})
        d["z"].setdefault(z, {})[j] = d["z"].setdefault(z, {}).get(j, 0) + b
        d["seiten"].add(s)
    bez = dict(q("SELECT produkt_nr, bezeichnung FROM produkt WHERE haushaltsjahr=2027"))
    # In der DB fehlt die Bezeichnung für 53611, im Plan „Produkt 05-53611 Breitband“ (Textfassung Teil I)
    bez = {p: (n or {"53611": "Breitband"}.get(p, "")) for p, n in bez.items()}
    kw = {}
    for pr, k, j, b in q("""SELECT produkt_nr, sachkonto, jahr, betrag_eur FROM wert WHERE dokument_id=? AND plan='Ergebnisplan'
            AND ebene='konto' AND planjahr=2027""", (DOK,)):
        kw[(pr, k, j)] = kw.get((pr, k, j), 0) + b
    # Ertragskonten (Zeilen 1–8) je Produkt
    kto = {}
    for pr, k, z, j, b, s in q("""SELECT produkt_nr, sachkonto, zeile_nr, jahr, betrag_eur, seite FROM wert WHERE dokument_id=?
            AND plan='Ergebnisplan' AND ebene='konto' AND planjahr=2027 AND zeile_nr BETWEEN 1 AND 8""", (DOK,)):
        kto.setdefault(pr, []).append((k, z, j, b, s))
    # Allgemeine Deckungsmittel (Produkt 61111), Seite
    fag = {}
    for k, j, b, s, pos in q("""SELECT sachkonto, jahr, betrag_eur, seite, position FROM wert WHERE dokument_id=? AND plan='Ergebnisplan'
            AND ebene='konto' AND planjahr=2027 AND produkt_nr='61111'""", (DOK,)):
        fag.setdefault(k, {"w": {}, "s": s, "bez": pos})["w"][j] = b
    zw = lambda pr, z, j: prod.get(pr, {"z": {}})["z"].get(z, {}).get(j, 0.0)

    kat = {r[0]: r for r in q("SELECT schluessel, kategorie, querschnitt, block FROM aufgabenart WHERE ebene='produkt'")}
    pool = sorted(p for p, r in kat.items() if r[2] == 1)                 # Querschnittsdienste (T5: querschnitt=1)
    nicht_fach = set(pool) | {"61111", "61211"}
    fach = sorted(p for p in prod if p not in nicht_fach)
    pers = lambda pr, j: zw(pr, 10, j) + zw(pr, 11, j)
    # Gemeinkostenpool [M]: Zuschussbedarf der Querschnittsdienste (Aufwand minus Erträge, Zeile 17 minus Zeile 9)
    pool_netto = {j: sum(zw(p, 17, j) - zw(p, 9, j) for p in pool) for j in JAHRE}
    pool_aufw = {j: sum(zw(p, 17, j) for p in pool) for j in JAHRE}
    pers_fach = {j: sum(pers(p, j) for p in fach) for j in JAHRE}
    zuschlag = {j: pool_netto[j] / pers_fach[j] for j in JAHRE}        # Euro Gemeinkosten je Euro Personalaufwand

    aufgaben = lade_aufgaben()
    zugeordnet = set()
    erg = []
    for a in aufgaben:
        P = a["produkte"]; zugeordnet |= set(P)
        fehl = [p for p in P if p not in prod]
        assert not fehl, (a["aufgabe_id"], fehl)
        r = {"id": a["aufgabe_id"], "aufgabe": a["aufgabe"], "kurz": a["kurz"], "rechtsquelle": a["rechtsquelle_aufgabe"], "wk": a["wk_recht"],
             "wk_beleg": a["wk_beleg"], "produkte": P, "seiten": sorted({s for p in P for s in prod[p]["seiten"] if s}),
             "fag_konten": a["fag_zuordnung"]}
        for j in JAHRE:
            v = {"aufw": sum(zw(p, 17, j) for p in P), "pers": sum(pers(p, j) for p in P),
                 "leist": sum(zw(p, 13, j) + zw(p, 14, j) for p in P),
                 "sach": sum(zw(p, 12, j) + zw(p, 15, j) + zw(p, 16, j) for p in P),
                 "ertr": sum(zw(p, 9, j) for p in P), "ilv": sum(zw(p, 24, j) - zw(p, 23, j) for p in P)}
            g = {"bund": 0.0, "land": 0.0, "gem": 0.0, "dritte": 0.0, "ohne": 0.0, "allg": 0.0}
            for p in P:
                for k, z, jj, b, s in kto.get(p, []):
                    if jj == j: g[UMDEUTUNG.get((p, k), geldgeber(k, p))] += b
            assert abs(sum(g.values()) - v["ertr"]) < 1.0, (a["aufgabe_id"], j, sum(g.values()), v["ertr"])
            v.update(g)
            dl = {"bund": 0.0, "land": 0.0}
            for pr_, ke, ka, _ in DURCHLEITUNG:
                if pr_ in P:
                    x = min(kw.get((pr_, ke, j), 0), kw.get((pr_, ka, j), 0))
                    dl[UMDEUTUNG.get((pr_, ke), geldgeber(ke, pr_))] += x
            v["dl_bund"], v["dl_land"] = dl["bund"], dl["land"]
            v["fag"] = sum(fag[k]["w"].get(j, 0) for k in a["fag_zuordnung"])
            v["fag_bund"] = sum(fag[k]["w"].get(j, 0) for k in a["fag_zuordnung"] if k in FAG_BUND)
            # Für die Grafik: wer bezahlt (ohne Durchleitungen), Kreis = Lücke [R][M]
            v["zahlt_bund"] = v["bund"] - v["dl_bund"] + v["fag_bund"]
            v["zahlt_land"] = v["land"] - v["dl_land"] + v["fag"] - v["fag_bund"]
            v["zahlt_dritte"] = v["gem"] + v["dritte"] + v["ohne"]
            v["direkt"] = v["aufw"] - v["ertr"] + v["ilv"]                          # Zuschussbedarf im Produkt [R]
            v["gemein"] = v["pers"] * zuschlag[j]                                   # [M]
            v["luecke"] = v["direkt"] + v["gemein"] - v["fag"]                       # [R] mit [M]
            r[j] = {k: round(x, 2) for k, x in v.items()}
        erg.append(r)

    # Summen nach Wirkungskreis (Rechtslage)
    def summe(filt):
        s = {}
        for j in JAHRE:
            s[j] = {k: round(sum(r[j][k] for r in erg if filt(r)), 2) for k in erg[0][2027]}
        return s
    summen = {"bund": summe(lambda r: r["id"].startswith("B")), "land": summe(lambda r: r["id"].startswith("L")),
              "alle": summe(lambda r: True), "ü": summe(lambda r: r["wk"] == "ü"), "e": summe(lambda r: r["wk"] == "e"),
              "h": summe(lambda r: r["wk"] == "h")}
    akp = fag["413101"]
    for j in JAHRE:  # Abgleich übertragener Wirkungskreis mit der Auftragskostenpauschale [R]
        summen["ü"][j]["akp"] = akp["w"].get(j, 0)
        summen["ü"][j]["luecke_nach_akp"] = round(summen["ü"][j]["luecke"] - akp["w"].get(j, 0), 2)
        summen["alle"][j]["akp"] = akp["w"].get(j, 0)
        summen["alle"][j]["luecke_nach_akp"] = round(summen["alle"][j]["luecke"] - akp["w"].get(j, 0), 2)

    # Variante [M]: Gemeinkostenzuschlag aus dem Ist 2025 statt aus dem jeweiligen Planjahr (Empfindlichkeit des Ergebnisses)
    for k in summen:
        for j in JAHRE:
            v = summen[k][j]
            v["gemein_ist25"] = round(v["pers"] * zuschlag[2025], 2)
            v["luecke_ist25"] = round(v["direkt"] + v["gemein_ist25"] - v["fag"], 2)
            if "akp" in v: v["luecke_nach_akp_ist25"] = round(v["luecke_ist25"] - v["akp"], 2)
    # Ausdrücklich als Personal-, IT- oder Verwaltungskosten bezeichnete Erstattungen von Bund und Land (Kontenbezeichnung)
    kbez = dict(q("SELECT sachkonto, bezeichnung FROM konto WHERE haushaltsjahr=2027"))
    alle_p = {p for a in erg for p in a["produkte"]}
    verw = []
    for pr in sorted(alle_p):
        for k, z, j, b, s in kto.get(pr, []):
            if j == 2027 and b and geldgeber(k, pr) in ("bund", "land") and re.search(r"Personal|IT\b|- IT|Verwaltungskosten", kbez.get(k, "")):
                verw.append({"produkt": pr, "konto": k, "bez": kbez.get(k, ""), "betrag": b, "seite": s})
    rest = sorted(p for p in prod if p not in zugeordnet and p not in nicht_fach)
    ausser = [{"produkt": p, "bez": bez.get(p, ""), "kategorie": kat.get(p, ("", ""))[1],
               "zuschuss_2027": round(zw(p, 17, 2027) - zw(p, 9, 2027), 2)} for p in rest]

    with open(HIER / "hinweise.csv", encoding="utf-8") as f:
        hinweise = list(csv.DictReader(f, delimiter=";"))
    assert all(None not in h and None not in h.values() for h in hinweise), "hinweise.csv: Spalten verrutscht (Semikolon im Text?)"
    res = {"stand": "HH 2027 (BV 062/2026), Teilergebnispläne; Ist 2025, Ansatz 2026, Plan 2027, Finanzplanung 2028–2030",
           "dokument_id": DOK, "aufgaben": erg, "summen": summen,
           "fag": {k: {"bez": v["bez"], "seite": v["s"], "w": v["w"]} for k, v in fag.items()
                   if k in ("413101", "411101", "411104", "411105", "411106", "405200", "405300", "418200")},
           "gemeinkosten": {"pool": [{"produkt": p, "bez": bez.get(p, ""), "seite": min(s for s in prod[p]["seiten"] if s),
                                      "zuschuss": {j: round(zw(p, 17, j) - zw(p, 9, j), 2) for j in JAHRE}} for p in pool],
                            "pool_netto": pool_netto, "pool_aufw": pool_aufw, "pers_fach": pers_fach, "zuschlag": zuschlag},
           "hinweise": hinweise, "nicht_einbezogen": ausser, "verwaltungserstattung_2027": verw, "durchleitung": [{"produkt": p, "ertrag": e, "aufwand": a, "text": t} for p, e, a, t in DURCHLEITUNG], "umdeutung": [{"produkt": p, "konto": k, "als": g} for (p, k), g in UMDEUTUNG.items()]}
    OUT.mkdir(exist_ok=True)
    felder = ("aufw", "dl_bund", "dl_land", "pers", "zahlt_bund", "zahlt_land", "zahlt_dritte", "direkt", "fag", "gemein", "luecke")
    atlas = {"aufgaben": [{"id": a["id"], "aufgabe": a["aufgabe"], "kurz": a["kurz"], "wk": a["wk"], "seiten": [a["seiten"][0], a["seiten"][-1]],
                           "w": {j: {k: a[j][k] for k in felder} for j in (2025, 2027, 2030)}} for a in erg],
             "ue": {j: {k: summen["ü"][j][k] for k in ("direkt", "fag", "gemein", "luecke", "akp", "luecke_nach_akp",
                                                       "luecke_nach_akp_ist25")} for j in JAHRE},
             "summen": {k: {j: {f: summen[k][j][f] for f in felder} for j in (2025, 2027, 2030)} for k in ("bund", "land", "alle")},
             "h2027": summen["h"][2027]["luecke"], "akp": akp["w"], "akp_seite": akp["s"],
             "zuschlag": {j: round(zuschlag[j], 3) for j in JAHRE}, "hinweise": hinweise,
             "verwaltung_2027": round(sum(x["betrag"] for x in verw), 2)}
    (OUT / "konnexitaet_atlas.json").write_text(json.dumps(atlas, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "konnexitaet.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(OUT / "aufgaben_2027.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "aufgabe", "wk_recht", "aufwand", "personal", "leistungen", "sach_afa", "bund", "land", "gemeinden",
                    "dritte", "ohne_geldgeber", "zuschuss_im_produkt", "fag_zugeordnet", "gemeinkosten_M", "luecke", "seiten"])
        for r in erg:
            v = r[2027]
            w.writerow([r["id"], r["aufgabe"], r["wk"], v["aufw"], v["pers"], v["leist"], v["sach"], v["bund"], v["land"], v["gem"],
                        v["dritte"], v["ohne"], v["direkt"], v["fag"], round(v["gemein"], 2), round(v["luecke"], 2),
                        ",".join(map(str, r["seiten"]))])
    return res

if __name__ == "__main__":
    r = main()
    m = lambda x: f"{x/1e6:8.2f}"
    print("Zuschlag Gemeinkosten je EUR Personal:", {j: round(v, 3) for j, v in r["gemeinkosten"]["zuschlag"].items()})
    print("Pool netto 2027:", m(r["gemeinkosten"]["pool_netto"][2027]), "Personal Fach:", m(r["gemeinkosten"]["pers_fach"][2027]))
    print(f"{'id':4} {'aufw':>8} {'pers':>8} {'bund':>8} {'land':>8} {'dritt':>8} {'direkt':>8} {'fag':>8} {'gemein':>8} {'luecke':>8}")
    for a in r["aufgaben"]:
        v = a[2027]
        print(f"{a['id']:4} {m(v['aufw'])} {m(v['pers'])} {m(v['bund'])} {m(v['land'])} {m(v['dritte']+v['gem']+v['ohne'])} {m(v['direkt'])} {m(v['fag'])} {m(v['gemein'])} {m(v['luecke'])}  {a['wk']} {a['aufgabe'][:40]}")
    for k, s in r["summen"].items():
        v = s[2027]; print(k, "direkt", m(v["direkt"]), "gemein", m(v["gemein"]), "fag", m(v["fag"]), "luecke", m(v["luecke"]), "nach AKP", m(v.get("luecke_nach_akp", 0)))
    for k in ("alle", "ü"):
        print(k, {j: round(r["summen"][k][j]["luecke"]/1e6, 2) for j in JAHRE})
    print("nicht einbezogen:", [(x["produkt"], x["bez"][:25], round(x["zuschuss_2027"]/1e6, 2)) for x in r["nicht_einbezogen"]])


def teur(x):
    s = f"{x/1000:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "−")

WK_TEXT = {"ü": "übertragen", "e": "eigener WK, Pflicht", "h": "Landesaufgabe, Kreis herangezogen"}

def tabellen(r):
    """Schreibt TABELLEN.md (erzeugt, nicht von Hand ändern)."""
    L = ["# Konnexität – Tabellen (erzeugt)", "",
         "> Erzeugt mit `python3 -I analysen/konnexitaet/konnexitaet.py` aus `db/haushalt.sqlite`. Beträge in TEUR. "
         "Quelle HH 2027 (`HH2027_T1`), Seiten je Zeile. 2025 Ergebnis, 2027 Plan, 2030 Finanzplanung. "
         "Kennzeichen: [R] Rechnung, [E] Einstufung, [M] Modellrechnung. Durchleitungen herausgerechnet (Abschnitt 4).", ""]
    for j in ("2027", "2025", "2030"):
        L += [f"## 1 Aufgaben {j}: Kosten, Erstattungen, Lücke", "",
              "| Nr. | Aufgabe | Wirkungskreis [E] | Aufwand ohne Durchleitung | davon Personal | Bund | Land zweckgebunden | Gemeinden und Dritte | Zuschussbedarf im Produkt [R] | FAG-Zuweisung zugeordnet [E] | Gemeinkosten [M] | Lücke [R][M] | Seiten |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for a in r["aufgaben"]:
            v = a[j]
            L.append(f"| {a['id']} | {a['aufgabe']} | {WK_TEXT[a['wk']]} | {teur(v['aufw']-v['dl_bund']-v['dl_land'])} | {teur(v['pers'])} | "
                     f"{teur(v['bund']-v['dl_bund'])} | {teur(v['land']-v['dl_land'])} | {teur(v['gem']+v['dritte']+v['ohne'])} | {teur(v['direkt'])} | "
                     f"{teur(v['fag'])} | {teur(v['gemein'])} | **{teur(v['luecke'])}** | {a['seiten'][0]}–{a['seiten'][-1]} |")
        for k, n in (("bund", "Summe Aufgaben aus Bundesgesetzen (B)"), ("land", "Summe Aufgaben aus Landesgesetzen (L)"), ("alle", "Summe alle")):
            v = r["summen"][k][j]
            L.append(f"| | **{n}** | | {teur(v['aufw']-v['dl_bund']-v['dl_land'])} | {teur(v['pers'])} | {teur(v['bund']-v['dl_bund'])} | "
                     f"{teur(v['land']-v['dl_land'])} | {teur(v['gem']+v['dritte']+v['ohne'])} | {teur(v['direkt'])} | {teur(v['fag'])} | "
                     f"{teur(v['gemein'])} | **{teur(v['luecke'])}** | |")
        L.append("")
    L += ["## 2 Nach Wirkungskreis und Auftragskostenpauschale [R][M]", "",
          "| Wirkungskreis [E] | Jahr | Zuschussbedarf im Produkt | Gemeinkosten [M] | Lücke vor Pauschale | Auftragskostenpauschale § 4 FAG | Lücke nach Pauschale | dto. mit Gemeinkostensatz Ist 2025 [M] |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    for k in ("ü", "e", "h"):
        for j in ("2025", "2026", "2027", "2028", "2029", "2030"):
            v = r["summen"][k][j]
            akp = v.get("akp")
            L.append(f"| {WK_TEXT[k]} | {j} | {teur(v['direkt']-v['fag'])} | {teur(v['gemein'])} | {teur(v['luecke'])} | "
                     f"{teur(akp) if akp is not None else '–'} | {teur(v['luecke_nach_akp']) if akp is not None else '–'} | "
                     f"{teur(v['luecke_nach_akp_ist25']) if akp is not None else '–'} |")
    L += ["", "Zuschussbedarf im Produkt hier nach Abzug der zugeordneten FAG-Zuweisungen. Auftragskostenpauschale: Konto 413101, "
          f"S. {r['fag']['413101']['seite']}; 2025 Ergebnis, 2026 Ansatz.", "",
          "## 3 Gemeinkosten der Querschnittsdienste [M]", "",
          "Pool = Zuschussbedarf (Aufwand minus Erträge) der Produkte mit Kennzeichen „interne Querschnittsleistung“ (T5). "
          "Verteilt nach dem Anteil am Personalaufwand aller Fachprodukte (ohne Querschnitt und Deckungsmittel).", "",
          "| Produkt | Bezeichnung | S. | 2025 | 2027 | 2030 |", "|---|---|---|---:|---:|---:|"]
    for p in r["gemeinkosten"]["pool"]:
        L.append(f"| {p['produkt']} | {p['bez']} | {p['seite']} | {teur(p['zuschuss'][2025] if 2025 in p['zuschuss'] else p['zuschuss']['2025'])} | "
                 f"{teur(p['zuschuss'][2027] if 2027 in p['zuschuss'] else p['zuschuss']['2027'])} | {teur(p['zuschuss'][2030] if 2030 in p['zuschuss'] else p['zuschuss']['2030'])} |")
    g = r["gemeinkosten"]; gj = lambda d, j: d[j] if j in d else d[str(j)]
    L += [f"| | **Pool** | | {teur(gj(g['pool_netto'],2025))} | {teur(gj(g['pool_netto'],2027))} | {teur(gj(g['pool_netto'],2030))} |",
          f"| | Personalaufwand der Fachprodukte | | {teur(gj(g['pers_fach'],2025))} | {teur(gj(g['pers_fach'],2027))} | {teur(gj(g['pers_fach'],2030))} |",
          f"| | **Zuschlag je Euro Personalaufwand** | | {gj(g['zuschlag'],2025):.3f} | {gj(g['zuschlag'],2027):.3f} | {gj(g['zuschlag'],2030):.3f} |", "",
          "## 4 Durchleitungen (aus Grafik und Summen „ohne Durchleitung“ herausgerechnet) [E]", "",
          "| Produkt | Ertragskonto | Aufwandskonto | Inhalt |", "|---|---|---|---|"]
    for d in r["durchleitung"]:
        L.append(f"| {d['produkt']} | {d['ertrag']} | {d['aufwand']} | {d['text']} |")
    L += ["", "## 5 Ausdrücklich als Personal-, IT- oder Verwaltungskosten bezeichnete Erstattungen 2027", "",
          "| Produkt | Konto | Bezeichnung | TEUR | S. |", "|---|---|---|---:|---|"]
    for x in r["verwaltungserstattung_2027"]:
        L.append(f"| {x['produkt']} | {x['konto']} | {x['bez']} | {teur(x['betrag'])} | {x['seite']} |")
    L.append(f"| | | **Summe** | **{teur(sum(x['betrag'] for x in r['verwaltungserstattung_2027']))}** | |")
    L += ["", "## 6 Nicht einbezogene Fachprodukte (freiwillig, gebühren- oder entgeltfinanziert, Bürgerservice)", "",
          "| Produkt | Bezeichnung | Einstufung T5 | Zuschussbedarf 2027 TEUR |", "|---|---|---|---:|"]
    for x in r["nicht_einbezogen"]:
        L.append(f"| {x['produkt']} | {x['bez']} | {x['kategorie']} | {teur(x['zuschuss_2027'])} |")
    L += ["", "## 7 Zuordnung der Produkte [E]", "", "| Nr. | Produkte | Rechtsquelle der Aufgabe | Wirkungskreis-Beleg |", "|---|---|---|---|"]
    for a in r["aufgaben"]:
        L.append(f"| {a['id']} | {', '.join(a['produkte'])} | {a['rechtsquelle']} | {a['wk_beleg']} |")
    (HIER / "TABELLEN.md").write_text("\n".join(L) + "\n", encoding="utf-8")

if __name__ == "__main__":
    tabellen(json.loads((OUT / "konnexitaet.json").read_text(encoding="utf-8")))
