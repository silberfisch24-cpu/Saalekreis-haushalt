#!/usr/bin/env python3
"""Daten und Grafiken der Steckbriefe eines Teilhaushalts (Gesamtanalyse Teil D) aus den Haushalts-DBs.

Schreibt je Punkt `D_einzelanalysen/THxx/daten/<id>.json` und `…/grafiken/<id>_1.svg`, dazu die Kapiteldaten
`daten/Dxx-00.json` und die Übersichtsgrafik `grafiken/Dxx-00_1.svg` (Kapitelanfang, DOKUPRAXIS §6). Text, Kopf und Grafik lesen
dieselben Werte (DOKUPRAXIS Regel 5). Keine Zahl von Hand; Hebel nur nach den Regeln in `THxx/daten/Dxx-hebel_regeln.csv` (DOKUPRAXIS §6).

Aufruf (Repo-Root):  python3 -I gesamtanalyse/werkzeuge/erzeuge_steckbrief_daten.py [--th 05]
Muster: Pilot T20.D05 (Kultur). Für weitere Teilhaushalte `daten/Dxx-hebel_regeln.csv` und `daten/Dxx-00_grafiktitel.txt` anlegen.

Quellen:
- Zuschussbedarf = Ergebnisplan Zeile 25 (Ergebnis nach interner Leistungsverrechnung), Vorzeichen umgedreht.
- Ist = Spalte „Ergebnis“ des Plans zwei Jahre später (vorläufiges Ergebnis laut Plan, nicht Jahresabschluss).
  Ist 2021 aus HH 2023, Ist 2023 aus HH 2025, Ist 2024 aus HH 2026, Ist 2025 aus HH 2027. Für 2020 und 2022 gibt es
  keine Produktwerte (HH 2022 und HH 2024 nur Budgetebene in der DB).
- Plan = HH 2027 (Vorlage, BV 062/2026): Ansatz 2026 und 2027, Finanzplanung 2028–2030.
- Auswahl wie Punkteliste (T20.I): ab 1 Mio. EUR voll, ab 0,25 Mio. kurz, darunter Sammelzeile.
Grafiken ohne Quellenzeile: die Quelle steht im Steckbrief als Fußnote direkt hinter dem Bild (`![Titel](grafiken/<id>_1.svg)[^1]`,
Definition `[^1]: …` vor den Details; DOKUPRAXIS §7). erzeuge_pdf.py setzt sie in die Fußzeile.
"""
import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GA = REPO / "gesamtanalyse"
DB_2027 = REPO / "db" / "haushalt.sqlite"
DB_VORJAHRE = {j: REPO / "db" / f"haushalt_{j}.sqlite" for j in (2020, 2021, 2022, 2023, 2024, 2025, 2026)}
SCHWELLE_VOLL, SCHWELLE_KURZ = 1.0, 0.25
VOLL_AB, STUFEN = 2028, 5  # Hebelregel „Entgelt“: lineare Stufen ab 2028, voll wirksam nach 5 Jahren

# Farben, Schrift und Diagrammbausteine aus werkzeuge/grafik.py (Atlas hell, Titel nicht im SVG; T20 17.12.2026)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik as gr  # noqa: E402


def r(x, n=3):
    return None if x is None else round(x + 0.0, n)


# ------------------------------------------------------------------ Datenbank
def con(pfad):
    c = sqlite3.connect(f"file:{pfad}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    return c


def produkte_th(th):
    """Produkte des Teilhaushalts mit Zuschussbedarf Plan 2027 (Zeile 25)."""
    with con(DB_2027) as c:
        rows = c.execute("""SELECT w.produkt_nr, p.bezeichnung, p.rechtsbindungsgrad, p.personaleinsatz_vbe,
                                   p.seite_von, w.betrag_eur, w.seite
                            FROM wert w JOIN produkt p ON p.produkt_nr = w.produkt_nr AND p.haushaltsjahr = 2027
                            WHERE w.plan = 'Ergebnisplan' AND w.ebene = 'produkt' AND w.zeile_nr = 25
                              AND w.jahr = 2027 AND w.budget_kz = ?""", (th,)).fetchall()
    return sorted(({"produkt": z["produkt_nr"], "bezeichnung": z["bezeichnung"],
                    "rechtsbindungsgrad_hh": z["rechtsbindungsgrad"], "vbe_2027": z["personaleinsatz_vbe"],
                    "produktseite": z["seite_von"], "zb_2027": -z["betrag_eur"] / 1e6, "seite_zb": z["seite"]}
                   for z in rows), key=lambda d: -d["zb_2027"])


def reihe_zuschuss(produkt):
    """Zuschussbedarf (EUR, positiv = Bedarf) Ist 2021–2025 und Plan 2026–2030 mit Beleg."""
    aus = []
    for jahr, db in DB_VORJAHRE.items():
        if not db.exists():
            continue
        with con(db) as c:
            for z in c.execute("""SELECT jahr, betrag_eur, dokument_id, seite FROM wert
                                  WHERE plan = 'Ergebnisplan' AND ebene = 'produkt' AND zeile_nr = 25
                                    AND produkt_nr = ? AND art = 'Ergebnis' AND jahr >= 2020""", (produkt,)):
                aus.append({"jahr": z["jahr"], "art": "Ist", "eur": r(-z["betrag_eur"], 2),
                            "quelle": z["dokument_id"], "seite": z["seite"]})
    with con(DB_2027) as c:
        for z in c.execute("""SELECT jahr, art, betrag_eur, dokument_id, seite FROM wert
                              WHERE plan = 'Ergebnisplan' AND ebene = 'produkt' AND zeile_nr = 25 AND produkt_nr = ?
                              ORDER BY jahr""", (produkt,)):
            aus.append({"jahr": z["jahr"], "art": "Ist" if z["art"] == "Ergebnis" else "Plan",
                        "eur": r(-z["betrag_eur"], 2), "quelle": z["dokument_id"], "seite": z["seite"]})
    eindeutig = {}
    for e in aus:  # je Jahr ein Wert; Ist vor Plan, jüngere Quelle zuletzt
        eindeutig[e["jahr"]] = e if e["jahr"] not in eindeutig or e["art"] == "Ist" else eindeutig[e["jahr"]]
    return [eindeutig[j] for j in sorted(eindeutig)]


def zeilen_2027(produkt):
    with con(DB_2027) as c:
        rows = c.execute("""SELECT zeile_nr, betrag_eur, seite FROM wert WHERE plan = 'Ergebnisplan'
                            AND ebene = 'produkt' AND produkt_nr = ? AND jahr = 2027""", (produkt,)).fetchall()
    return {z["zeile_nr"]: (z["betrag_eur"], z["seite"]) for z in rows}


def struktur_2027(produkt):
    z = zeilen_2027(produkt)
    wert = lambda n: z.get(n, (0.0, None))[0]
    kosten = wert(17) + wert(24)
    entgelte = wert(4) + wert(5)
    return {"kosten_mio": r(kosten / 1e6), "entgelte_mio": r(entgelte / 1e6),
            "zuwendungen_mio": r(wert(2) / 1e6), "personal_mio": r(wert(10) / 1e6),
            "transfer_mio": r(wert(13) / 1e6), "abschreibungen_mio": r(wert(16) / 1e6),
            "deckung_entgelte": r(entgelte / kosten, 4) if kosten else None,
            "seiten": sorted({s for _, s in z.values() if s})}


def gebaeudeunterhalt(produkt):
    """Konten 521100 (Unterhaltung) und 521101 (Wartung): ab 2027 im Immobilienmanagement 11171 geplant (T5)."""
    with con(DB_2027) as c:
        rows = c.execute("""SELECT jahr, SUM(betrag_eur) AS s, MIN(seite) AS seite FROM wert
                            WHERE ebene = 'konto' AND produkt_nr = ? AND sachkonto IN ('521100', '521101')
                              AND zeile_nr = 12 GROUP BY jahr ORDER BY jahr""", (produkt,)).fetchall()
    return [{"jahr": z["jahr"], "eur": r(z["s"], 2), "quelle": "HH2027_T1", "seite": z["seite"]} for z in rows]


T5_JE_NUTZER = REPO / "analysen" / "aufgabenart" / "freiwillig" / "je_nutzer.csv"


def kennzahl(produkt):
    """Mengen laut Produktblatt (Grundzahlen): Ist 2025 und Plan 2026–2030 aus HH 2027; Ist 2023 und 2024 aus der
    geprüften T5-Tabelle je_nutzer.csv (die kennzahl-Tabellen der DBs 2025/2026 sind für neue Skripte gesperrt, QA M4)."""
    aus = {}
    with con(DB_2027) as c:
        for z in c.execute("""SELECT kennzahl, jahr, art, wert, dokument_id, seite FROM kennzahl
                              WHERE produkt_nr = ? AND tabelle = 'Grundzahlen'""", (produkt,)):
            aus[(z["kennzahl"], z["jahr"])] = {"name": z["kennzahl"], "jahr": z["jahr"],
                                               "art": "Ist" if z["art"].startswith("Ergebnis") else "Plan",
                                               "wert": z["wert"], "quelle": z["dokument_id"], "seite": z["seite"]}
    namen = {k[0] for k in aus}
    if T5_JE_NUTZER.exists() and len(namen) == 1:
        name = namen.pop()
        with T5_JE_NUTZER.open(encoding="utf-8") as f:
            for z in csv.DictReader(f, delimiter=";"):
                if z["produkt"] != produkt:
                    continue
                for j in (2023, 2024):
                    if z.get(f"nutzer_{j}"):
                        quelle, _, seiten = z[f"beleg_{j}"].partition(" S. ")
                        aus[(name, j)] = {"name": name, "jahr": j, "art": "Ist", "wert": float(z[f"nutzer_{j}"]),
                                          "quelle": quelle, "seite": int(seiten.split("/")[0]),
                                          "ueber": "analysen/aufgabenart/freiwillig/je_nutzer.csv (T5)"}
    namen = sorted({k[0] for k in aus})
    return {n: [aus[k] for k in sorted(aus) if k[0] == n] for n in namen}


# ------------------------------------------------------------------ Hebel
def lade_regeln(ordner):
    pfad = ordner / "daten" / f"D{ordner.name[2:]}-hebel_regeln.csv"
    with pfad.open(encoding="utf-8") as f:
        return {z["produkt"]: z for z in csv.DictReader(z for z in f if not z.startswith("#"))}


def hebel(regel, struktur, zb_2027):
    """real = Vorgabe Christian (Entgelt-Zieldeckung, T19 H2); best = real + 25 % des verbleibenden Zuschussbedarfs
    2027 (T19 H1, Stufe −25 %). Beides [M], Wirkung je Jahr in Mio. EUR, voll ab VOLL_AB + STUFEN − 1."""
    real, weg = 0.0, []
    ziel = float(regel["zieldeckung"]) if regel.get("zieldeckung") else None
    if ziel is not None:
        luecke = ziel * struktur["kosten_mio"] - struktur["entgelte_mio"]
        real = max(luecke, 0.0)
        weg.append(f"Entgelte auf {ziel:.0%} Kostendeckung: {ziel:.2f} × Kosten {struktur['kosten_mio']:.3f} "
                   f"− Entgelte {struktur['entgelte_mio']:.3f} = {real:.3f} Mio. EUR, in {STUFEN} gleichen Stufen "
                   f"ab {VOLL_AB}, voll {VOLL_AB + STUFEN - 1}")
    anteil = float(regel["best_kuerzung"]) if regel.get("best_kuerzung") else 0.0
    rest = max(zb_2027 - real, 0.0)
    best = real + anteil * rest
    if anteil:
        weg.append(f"Best Case zusätzlich {anteil:.0%} des verbleibenden Zuschussbedarfs: {anteil:.2f} × "
                   f"({zb_2027:.3f} − {real:.3f}) = {anteil * rest:.3f} Mio. EUR")
    stufen = {j: r(real * min(j - VOLL_AB + 1, STUFEN) / STUFEN) for j in range(VOLL_AB, 2033)} if real else {}
    return {"real_mio": r(real, 2), "best_mio": r(best, 2), "ab": VOLL_AB, "voll_ab": VOLL_AB + STUFEN - 1,
            "stufen_real": stufen, "regel": regel.get("regel", ""), "rechenweg": weg}


# ------------------------------------------------------------------ Grafiken (SVG, ohne Fremdbibliothek)
def svg_zeitreihe(reihe, titel, ziel, hebel_real=None):
    """Zuschussbedarf in Mio. EUR: Ist durchgezogen, Plan gestrichelt (grau), optional Ziel nach Hebel.
    Jahre ohne Produktwert (2020, 2022) bleiben Lücken, die Ist-Linie wird dort unterbrochen."""
    jahre = list(range(2021, 2031))
    werte = {e["jahr"]: (e["eur"] / 1e6, e["art"]) for e in reihe if e["jahr"] in jahre}
    svg = gr.Svg(titel, "Zuschussbedarf je Jahr in Mio. EUR, Ist 2021–2025, Plan HH 2027 bis 2030.", b=640, h=262)
    ist = [j for j, (_, a) in werte.items() if a == "Ist"]
    plan = [j for j, (_, a) in werte.items() if a == "Plan"]
    beschriften = sorted({min(ist), max(ist)} if ist else set()) + [j for j in (2027, 2030) if j in plan]
    x, y = gr.zeitreihe_ist_plan(svg, werte, jahre, oben=44, unten=232, links=46, rechts=570, nk=2,
                                 beschriften=beschriften)
    eintraege = [("Ist", gr.TEXT, "linie"), ("Plan HH 2027", gr.IST, "linie_plan")]
    if hebel_real and 2030 in plan:
        ziel_v = werte[2030][0] - hebel_real
        svg.linie(x(2030) - 12, y(ziel_v), x(2030) + 12, y(ziel_v), gr.GUT, 3)
        svg.text(x(2030) + 16, y(ziel_v) + 4, gr.de(ziel_v, 2), 12, gr.GUT, "start", 600)
        eintraege.append(("Plan 2030 abzüglich Hebel realistisch", gr.GUT, "linie"))
    gr.legende(svg, 20, 14, eintraege)
    svg.schreibe(ziel)


def svg_uebersicht(punkte, titel, ziel):
    """Balken: Zuschussbedarf 2027 je Punkt (Farbe = Rechtsbindung), darin Hebel realistisch und zusätzlich Best Case."""
    O, Z = 34, 24
    svg = gr.Svg(titel, "Zuschussbedarf 2027 je Produkt in Mio. EUR mit Hebel realistisch und Best Case.",
                 b=640, h=O + Z * len(punkte) + 26)
    gr.balken_h(svg, [dict(label=p["label"], wert=p["zb_2027"],
                           farbe=gr.RECHTSBINDUNG.get(p["rechtsbindung"], gr.IST),
                           teile=[(p.get("real") or 0, gr.GUT),
                                  (max((p.get("best") or 0) - (p.get("real") or 0), 0), gr.GUT_ZUSATZ)])
                      for p in punkte], oben=O, links=170, rechts=60, zeile=Z, schritt=0.5)
    rb = sorted({p["rechtsbindung"] for p in punkte})
    gr.legende(svg, 20, 14, [(f"Zuschussbedarf 2027 ({', '.join(rb)})", gr.RECHTSBINDUNG.get(rb[0], gr.IST) if len(rb) == 1 else gr.IST, "flaeche"),
                              ("Hebel realistisch", gr.GUT, "flaeche"), ("zusätzlich Best Case", gr.GUT_ZUSATZ, "flaeche")])
    svg.schreibe(ziel)


# ------------------------------------------------------------------ Hauptteil
def schreibe_json(pfad, daten):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--th", help="Teilhaushalt zweistellig, z. B. 05; ohne Angabe alle TH mit daten/Dxx-hebel_regeln.csv")
    a = ap.parse_args()
    if a.th:
        erzeuge(a.th)
    else:
        for regeln in sorted((GA / "D_einzelanalysen").glob("TH*/daten/D*-hebel_regeln.csv")):
            erzeuge(regeln.parent.parent.name[2:])


def erzeuge(th):
    a = argparse.Namespace(th=th)
    ordner = GA / "D_einzelanalysen" / f"TH{a.th}"
    regeln = lade_regeln(ordner)
    alle = produkte_th(a.th)
    uebersicht, rest = [], []
    for p in alle:
        stufe = "voll" if p["zb_2027"] >= SCHWELLE_VOLL else "kurz" if p["zb_2027"] >= SCHWELLE_KURZ else None
        if stufe is None:
            rest.append(p)
            continue
        pid = f"D{a.th}-{p['produkt']}"
        regel = regeln.get(p["produkt"], {})
        st = struktur_2027(p["produkt"])
        reihe = reihe_zuschuss(p["produkt"])
        zb = r(p["zb_2027"], 2)
        hb = hebel(regel, st, p["zb_2027"])
        ist = [e for e in reihe if e["art"] == "Ist"]
        plan = {e["jahr"]: e for e in reihe if e["art"] == "Plan"}
        daten = {
            "id": pid, "th": a.th, "produkt": p["produkt"], "bezeichnung": p["bezeichnung"], "stufe": stufe,
            "rechtsbindung": regel.get("rechtsbindung", ""), "rechtsbindungsgrad_hh": p["rechtsbindungsgrad_hh"],
            "produktseite": p["produktseite"], "vbe_2027": p["vbe_2027"],
            "zuschussbedarf_2027_mio": zb, "beleg_2027": {"quelle": "HH2027_T1", "seite": p["seite_zb"]},
            "hebel_real_mio": hb["real_mio"], "hebel_best_mio": hb["best_mio"], "hebel": hb,
            "reihe_zuschussbedarf_eur": reihe,
            "veraenderung": {
                "ist_erstes": ist[0] if ist else None, "ist_letztes": ist[-1] if ist else None,
                "plan_2030": plan.get(2030),
                "pct_ist_erstes_bis_plan_2030": r((plan[2030]["eur"] / ist[0]["eur"] - 1) * 100, 1)
                if ist and 2030 in plan and ist[0]["eur"] else None,
                "pct_ist_2025_bis_plan_2027": r((plan[2027]["eur"] / ist[-1]["eur"] - 1) * 100, 1)
                if ist and 2027 in plan and ist[-1]["eur"] else None},
            "struktur_2027": st,
            "gebaeudeunterhalt_eur": gebaeudeunterhalt(p["produkt"]),
            "mengen": kennzahl(p["produkt"]),
            "hinweis": "Ist = vorläufiges Ergebnis laut Plan zwei Jahre später; 2020 und 2022 ohne Produktwerte. "
                       "Hebel [M] nach hebel_regeln.csv.",
        }
        # Kosten je Mengeneinheit (Zuschussbedarf ÷ Menge), nur wo beide Werte vorliegen [R]
        je = {}
        for name, werte in daten["mengen"].items():
            zbj = {e["jahr"]: e["eur"] for e in reihe}
            je[name] = [{"jahr": w["jahr"], "art": w["art"], "eur": r(zbj[w["jahr"]] / w["wert"], 2)}
                        for w in werte if w["jahr"] in zbj and w["wert"]]
        daten["zuschuss_je_einheit"] = je
        schreibe_json(ordner / "daten" / f"{pid}.json", daten)
        if stufe == "voll":
            svg_zeitreihe(reihe, regel.get("grafiktitel") or p["bezeichnung"], ordner / "grafiken" / f"{pid}_1.svg",
                          hebel_real=hb["real_mio"] or None)
        uebersicht.append({"id": pid, "produkt": p["produkt"], "label": regel.get("label") or p["bezeichnung"][:30],
                           "zb_2027": zb, "real": hb["real_mio"], "best": hb["best_mio"], "stufe": stufe,
                           "rechtsbindung": daten["rechtsbindung"]})
    # Sammelzeile
    if rest:
        pid = f"D{a.th}-REST"
        schreibe_json(ordner / "daten" / f"{pid}.json", {
            "id": pid, "th": a.th, "stufe": "Sammelzeile",
            "zuschussbedarf_2027_mio": r(sum(p["zb_2027"] for p in rest), 2),
            "produkte": [{"produkt": p["produkt"], "bezeichnung": p["bezeichnung"], "zb_2027_mio": r(p["zb_2027"], 3),
                          "quelle": "HH2027_T1", "seite": p["seite_zb"], "reihe_zuschussbedarf_eur":
                          reihe_zuschuss(p["produkt"])} for p in rest]})
    # Kapitel
    summe = sum(p["zb_2027"] for p in alle)
    gruppen = {}
    for p in uebersicht:
        g = regeln.get(p["produkt"], {}).get("gruppe", "")
        gruppen.setdefault(g, 0.0)
        gruppen[g] += p["zb_2027"]
    kap = {"id": f"D{a.th}-00", "th": a.th, "zuschussbedarf_2027_mio": r(summe, 2),
           "anzahl": {"voll": sum(p["stufe"] == "voll" for p in uebersicht),
                      "kurz": sum(p["stufe"] == "kurz" for p in uebersicht), "sammelzeile": len(rest)},
           "hebel_real_mio": r(sum(p["real"] for p in uebersicht), 2),
           "hebel_best_mio": r(sum(p["best"] for p in uebersicht), 2),
           "gruppen_mio": {k: r(v, 2) for k, v in sorted(gruppen.items(), key=lambda kv: -kv[1])},
           "punkte": uebersicht, "quelle": "HH2027_T1, Ergebnisplan Zeile 25 je Produkt"}
    schreibe_json(ordner / "daten" / f"D{a.th}-00.json", kap)
    titel = (lambda f: f.read_text(encoding="utf-8").strip() if f.exists() else "Übersicht")(ordner / "daten" / f"D{a.th}-00_grafiktitel.txt")
    svg_uebersicht(uebersicht, titel, ordner / "grafiken" / f"D{a.th}-00_1.svg")
    print(f"TH {a.th}: {len(uebersicht)} Steckbriefe, Sammelzeile {len(rest)} Produkte, "
          f"Zuschussbedarf 2027 {summe:.2f} Mio. EUR")


if __name__ == "__main__":
    main()
