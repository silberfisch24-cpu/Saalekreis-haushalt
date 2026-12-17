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
"""
import argparse
import csv
import json
import sqlite3
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GA = REPO / "gesamtanalyse"
DB_2027 = REPO / "db" / "haushalt.sqlite"
DB_VORJAHRE = {j: REPO / "db" / f"haushalt_{j}.sqlite" for j in (2020, 2021, 2022, 2023, 2024, 2025, 2026)}
SCHWELLE_VOLL, SCHWELLE_KURZ = 1.0, 0.25
VOLL_AB, STUFEN = 2028, 5  # Hebelregel „Entgelt“: lineare Stufen ab 2028, voll wirksam nach 5 Jahren

# Farben wie Atlas (dashboard/index.html) und DOKUPRAXIS §2
FARBE = {"text": "#17211f", "muted": "#5b6b67", "linie": "#d5dedb", "plan": "#6e7b77", "gut": "#0072b2",
         "schlecht": "#c84f00", "echte Pflicht": "#6e7b77", "Pflicht mit Spielraum": "#0c6466",
         "freiwillig": "#6b4c9a"}
SCHRIFT = "IBM Plex Sans, Arial, sans-serif"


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
def fmt(x, n=1):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def svg_zeitreihe(reihe, titel, ziel, hebel_real=None):
    """Zuschussbedarf in Mio. EUR: Ist durchgezogen, Plan gestrichelt (grau), optional Ziel nach Hebel."""
    B, H, L, R_, O, U = 640, 262, 46, 70, 34, 30
    jahre = list(range(2021, 2031))
    werte = {e["jahr"]: e for e in reihe if e["jahr"] in jahre}
    vmax = max(e["eur"] for e in werte.values()) / 1e6
    oben = max(0.5, (int(vmax * 1.25 / 0.5) + 1) * 0.5) if vmax > 1 else (int(vmax * 1.25 / 0.1) + 1) * 0.1
    x = lambda j: L + (j - jahre[0]) * (B - L - R_) / (len(jahre) - 1)
    y = lambda v: O + (H - O - U) * (1 - v / oben)
    t = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B} {H}" width="{B}" height="{H}" '
         f'font-family="{SCHRIFT}" font-size="12" role="img"><title>{titel}</title>']
    schritt = oben / 4
    for i in range(5):
        v = i * schritt
        t.append(f'<line x1="{L}" x2="{B - R_}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{FARBE["linie"]}"/>')
        t.append(f'<text x="{L - 6}" y="{y(v) + 4:.1f}" text-anchor="end" fill="{FARBE["muted"]}">'
                 f'{fmt(v, 1 if oben >= 1 else 2)}</text>')
    t.append(f'<text x="{L - 6}" y="{O - 6}" text-anchor="end" fill="{FARBE["muted"]}" font-size="11">Mio. €</text>')
    for j in jahre:
        t.append(f'<text x="{x(j):.1f}" y="{H - 10}" text-anchor="middle" fill="{FARBE["muted"]}">{j}</text>')
    ist = [(j, werte[j]["eur"] / 1e6) for j in jahre if j in werte and werte[j]["art"] == "Ist"]
    plan = [(j, werte[j]["eur"] / 1e6) for j in jahre if j in werte and werte[j]["art"] == "Plan"]
    pfad = lambda pts: " ".join(f"{'M' if i == 0 else 'L'}{x(j):.1f},{y(v):.1f}" for i, (j, v) in enumerate(pts))
    if ist:
        t.append(f'<path d="{pfad(ist)}" fill="none" stroke="{FARBE["text"]}" stroke-width="2.5"/>')
        for j, v in ist:
            t.append(f'<circle cx="{x(j):.1f}" cy="{y(v):.1f}" r="3.5" fill="{FARBE["text"]}"/>')
    if plan:
        anschluss = ist[-1:] + plan
        t.append(f'<path d="{pfad(anschluss)}" fill="none" stroke="{FARBE["plan"]}" stroke-width="2.5" '
                 f'stroke-dasharray="6 4"/>')
        for j, v in plan:
            t.append(f'<circle cx="{x(j):.1f}" cy="{y(v):.1f}" r="3" fill="#fff" stroke="{FARBE["plan"]}" '
                     f'stroke-width="2"/>')
    beschrift = [ist[0]] if ist else []
    beschrift += [p for p in (ist[-1:] + [q for q in plan if q[0] in (2027, 2030)]) if p not in beschrift]
    for j, v in beschrift:
        t.append(f'<text x="{x(j):.1f}" y="{y(v) - 9:.1f}" text-anchor="middle" font-weight="600" '
                 f'fill="{FARBE["text"]}">{fmt(v, 2)}</text>')
    if hebel_real:
        j2030 = dict(plan).get(2030)
        if j2030:
            ziel_v = j2030 - hebel_real
            t.append(f'<line x1="{x(2030) - 12:.1f}" x2="{x(2030) + 12:.1f}" y1="{y(ziel_v):.1f}" '
                     f'y2="{y(ziel_v):.1f}" stroke="{FARBE["gut"]}" stroke-width="3"/>')
            t.append(f'<text x="{x(2030) + 16:.1f}" y="{y(ziel_v) + 4:.1f}" fill="{FARBE["gut"]}" '
                     f'font-weight="600">{fmt(ziel_v, 2)}</text>')
    t.append(f'<g font-size="11" fill="{FARBE["muted"]}">'
             f'<line x1="{L}" x2="{L + 22}" y1="8" y2="8" stroke="{FARBE["text"]}" stroke-width="2.5"/>'
             f'<text x="{L + 27}" y="12">Ist</text>'
             f'<line x1="{L + 55}" x2="{L + 77}" y1="8" y2="8" stroke="{FARBE["plan"]}" '
             f'stroke-width="2.5" stroke-dasharray="6 4"/><text x="{L + 82}" y="12">Plan HH 2027</text>'
             + (f'<line x1="{L + 165}" x2="{L + 187}" y1="8" y2="8" stroke="{FARBE["gut"]}" stroke-width="3"/>'
                f'<text x="{L + 192}" y="12">Plan 2030 abzüglich Hebel realistisch</text>' if hebel_real else "")
             + '</g>')
    t.append("</svg>")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text("\n".join(t) + "\n", encoding="utf-8")


def svg_uebersicht(punkte, titel, ziel):
    """Balken: Zuschussbedarf 2027 je Punkt, darin Hebel realistisch (blau) und Best Case (hellblau)."""
    zeilen = [p for p in punkte]
    B, Z, L, R_, O = 640, 24, 170, 60, 34
    H = O + Z * len(zeilen) + 26
    vmax = max(p["zb_2027"] for p in zeilen)
    oben = (int(vmax / 0.5) + 1) * 0.5
    x = lambda v: L + (B - L - R_) * v / oben
    t = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B} {H}" width="{B}" height="{H}" '
         f'font-family="{SCHRIFT}" font-size="12" role="img"><title>{titel}</title>']
    for i in range(int(oben / 0.5) + 1):
        v = i * 0.5
        t.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{O - 4}" y2="{H - 22}" stroke="{FARBE["linie"]}"/>')
        t.append(f'<text x="{x(v):.1f}" y="{H - 8}" text-anchor="middle" fill="{FARBE["muted"]}">{fmt(v, 1)}</text>')
    t.append(f'<text x="{B - 4}" y="{H - 8}" text-anchor="end" fill="{FARBE["muted"]}" font-size="11">Mio. €</text>')
    for i, p in enumerate(zeilen):
        yy = O + i * Z
        farbe = FARBE.get(p["rechtsbindung"], FARBE["plan"])
        t.append(f'<text x="{L - 8}" y="{yy + 15}" text-anchor="end" fill="{FARBE["text"]}">{p["label"]}</text>')
        t.append(f'<rect x="{L}" y="{yy + 4}" width="{x(p["zb_2027"]) - L:.1f}" height="{Z - 8}" fill="{farbe}" '
                 f'fill-opacity="0.85"/>')
        if p.get("best"):
            t.append(f'<rect x="{x(p["zb_2027"] - p["best"]):.1f}" y="{yy + 4}" width="{x(p["best"]) - L:.1f}" '
                     f'height="{Z - 8}" fill="#9cc9e6"/>')
        if p.get("real"):
            t.append(f'<rect x="{x(p["zb_2027"] - p["real"]):.1f}" y="{yy + 4}" width="{x(p["real"]) - L:.1f}" '
                     f'height="{Z - 8}" fill="{FARBE["gut"]}"/>')
        t.append(f'<text x="{x(p["zb_2027"]) + 5:.1f}" y="{yy + 15}" fill="{FARBE["text"]}" font-weight="600">'
                 f'{fmt(p["zb_2027"], 2)}</text>')
    lg = 14
    t.append(f'<g font-size="11" fill="{FARBE["muted"]}">'
             f'<rect x="{L}" y="{lg - 8}" width="12" height="9" fill="{FARBE["freiwillig"]}" fill-opacity="0.85"/>'
             f'<text x="{L + 16}" y="{lg}">Zuschussbedarf 2027 (freiwillig)</text>'
             f'<rect x="{L + 210}" y="{lg - 8}" width="12" height="9" fill="{FARBE["gut"]}"/>'
             f'<text x="{L + 226}" y="{lg}">Hebel realistisch</text>'
             f'<rect x="{L + 330}" y="{lg - 8}" width="12" height="9" fill="#9cc9e6"/>'
             f'<text x="{L + 346}" y="{lg}">zusätzlich Best Case</text></g>')
    t.append("</svg>")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text("\n".join(t) + "\n", encoding="utf-8")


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
