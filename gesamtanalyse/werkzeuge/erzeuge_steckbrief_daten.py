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
import re
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GA = REPO / "gesamtanalyse"
DB_2027 = REPO / "db" / "haushalt.sqlite"
DB_VORJAHRE = {j: REPO / "db" / f"haushalt_{j}.sqlite" for j in (2020, 2021, 2022, 2023, 2024, 2025, 2026)}
SCHWELLE_VOLL, SCHWELLE_KURZ = 1.0, 0.25
VOLL_AB, STUFEN = 2028, 5  # Hebelregel „Entgelt“: lineare Stufen ab 2028, voll wirksam nach 5 Jahren
FORTSCHREIBUNG = 1.27      # Kosten 2025 → 2032 mit 3,5 % pro Jahr (DOKUPRAXIS B5)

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
    """Konten 521100 (Unterhaltung) und 521101 (Wartung): ab 2027 im Immobilienmanagement 11171 geplant (T5).
    Ist 2021/2023/2024 aus den Plänen zwei Jahre später, Ist 2025 und Plan 2026–2030 aus HH 2027."""
    sql = """SELECT jahr, SUM(betrag_eur) AS s, MIN(dokument_id) AS d, MIN(seite) AS seite FROM wert
             WHERE ebene = 'konto' AND produkt_nr = ? AND sachkonto IN ('521100', '521101') AND zeile_nr = 12 {} GROUP BY jahr"""
    aus = {}
    for jahr, db in ((2021, DB_VORJAHRE[2023]), (2023, DB_VORJAHRE[2025]), (2024, DB_VORJAHRE[2026])):
        with con(db) as c:
            for z in c.execute(sql.format("AND art = 'Ergebnis' AND jahr = ?"), (produkt, jahr)):
                aus[z["jahr"]] = {"jahr": z["jahr"], "eur": r(z["s"], 2), "quelle": z["d"], "seite": z["seite"]}
    with con(DB_2027) as c:
        for z in c.execute(sql.format(""), (produkt,)):
            aus[z["jahr"]] = {"jahr": z["jahr"], "eur": r(z["s"], 2), "quelle": z["d"], "seite": z["seite"]}
    return [aus[j] for j in sorted(aus)]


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


# ------------------------------------------------------------------ Kennzahlen (Kapitelanfang, DOKUPRAXIS A6 (2))
# Lehrkraft-Stellen je Musikschule: „Anlage zum Teilplan“ je Produkt, Werte aus dem Seitentext (◇, nicht von P geprüft;
# Tabelle stelle 2025/2026 ist gesperrt). Zeilen Musikschullehrer/in 09a/09b = unbefristete Stellen; Spalten: Soll
# Planjahr, Soll Vorjahr, besetzt am 30.06. des Vorjahres. Die befristeten Stellen (09c, frühere Honorarkräfte)
# stehen nur im Gesamtstellenplan und sind keiner Schule zugeordnet.
TEILPLAN_STELLEN = {2027: ("haushalt", "HH2027_T1", {"26311": 205, "26312": 206, "26313": 207}),
                    2026: ("haushalt_2026", "HH2026_T1", {"26311": 213, "26312": 214, "26313": 215})}
BEFRISTET_SEITE = (("haushalt", "HH2027_T1", 279))


def musikschul_stellen():
    """Unbefristete Lehrkraft-Stellen je Schule: besetzt am 30.06.2025 (Ist 2025, aus HH 2026) und Soll 2027."""
    aus = {}
    for hh, (db, dok, seiten) in TEILPLAN_STELLEN.items():
        with con(REPO / "db" / f"{db}.sqlite") as c:
            for prod, s in seiten.items():
                z = c.execute("SELECT text FROM seite WHERE dokument_id = ? AND seite = ?", (dok, s)).fetchone()
                soll = ist = 0.0
                for m in re.finditer(r"^Musikschullehrer/in (09[ab])((?: [\d,]+){3})", z["text"] if z else "", re.M):
                    n = [float(t.replace(",", ".")) for t in m.group(2).split()]
                    soll += n[0]
                    ist += n[2]
                e = aus.setdefault(prod, {})
                if hh == 2026:
                    e[2025] = {"stellen": r(ist, 3), "art": "Ist", "quelle": dok, "seite": s, "ungeprueft": True}
                else:
                    e[2027] = {"stellen": r(soll, 3), "art": "Plan", "quelle": dok, "seite": s, "ungeprueft": True}
    return aus


def befristete_stellen():
    """Befristete Musikschullehrer-Stellen (09c) im Gesamtstellenplan HH 2027: Soll und besetzt."""
    db, dok, s = BEFRISTET_SEITE
    with con(REPO / "db" / f"{db}.sqlite") as c:
        z = c.execute("SELECT text FROM seite WHERE dokument_id = ? AND seite = ?", (dok, s)).fetchone()
    m = re.search(r"^Musikschullehrer/ ?in 09c ([\d,]+) ([\d,]+)", z["text"] if z else "", re.M)
    return {"soll": float(m.group(1).replace(",", ".")), "besetzt": float(m.group(2).replace(",", ".")),
            "quelle": dok, "seite": s, "ungeprueft": True} if m else None


def kennzahlen(daten, regel):
    """Menge, Zuschuss je Einheit ohne Gebäudeunterhalt und Entgeltdeckung, Ist 2025 und Plan 2027 [R].
    Ohne Gebäudeunterhalt, weil die Konten 521100/521101 ab 2027 im Immobilienmanagement stehen."""
    if regel.get("normierung") == "keine":
        return None
    zb = {e["jahr"]: e["eur"] for e in daten["reihe_zuschussbedarf_eur"]}
    gu = {e["jahr"]: e["eur"] or 0.0 for e in daten["gebaeudeunterhalt_eur"]}
    for name, werte in daten["mengen"].items():
        w = {e["jahr"]: e["wert"] for e in werte}
        if 2025 in w and 2027 in w and w[2025] and w[2027]:
            je = {j: r((zb[j] - gu.get(j, 0.0)) / w[j], 0) for j in (2025, 2027)}
            return {"menge": name, "menge_2025": w[2025], "menge_2027": w[2027], "je_einheit_2025_eur": je[2025],
                    "je_einheit_2027_eur": je[2027],
                    "je_einheit_2027_mit_menge_2025_eur": r((zb[2027] - gu.get(2027, 0.0)) / w[2025], 0)}
    return None


# ------------------------------------------------------------------ Hebel
def lade_regeln(ordner):
    pfad = ordner / "daten" / f"D{ordner.name[2:]}-hebel_regeln.csv"
    with pfad.open(encoding="utf-8") as f:
        return {z["produkt"]: z for z in csv.DictReader(z for z in f if not z.startswith("#"))}


def produktzeilen(produkt, jahr):
    """Ergebnisplan-Zeilen eines Produkts für ein Jahr aus HH 2027 (Ist 2025, Ansatz 2026, Plan 2027)."""
    with con(DB_2027) as c:
        rows = c.execute("""SELECT zeile_nr, betrag_eur, seite FROM wert WHERE plan = 'Ergebnisplan'
                            AND ebene = 'produkt' AND produkt_nr = ? AND jahr = ?""", (produkt, jahr)).fetchall()
    return {z["zeile_nr"]: (z["betrag_eur"], z["seite"]) for z in rows}


def ist_2021(produkt):
    """Zeilen 17 und 25 Ist 2021 laut HH 2023 (Produktebene)."""
    with con(DB_VORJAHRE[2023]) as c:
        rows = c.execute("""SELECT zeile_nr, betrag_eur, seite FROM wert WHERE plan = 'Ergebnisplan' AND ebene = 'produkt'
                            AND produkt_nr = ? AND art = 'Ergebnis' AND jahr = 2021 AND zeile_nr IN (17, 25)""",
                         (produkt,)).fetchall()
    return {z["zeile_nr"]: (z["betrag_eur"], z["seite"]) for z in rows}


def budget_2020(th):
    """Zeilen 17 und 25 Ist 2020 des Budgets laut HH 2022 (nur Budgetebene vorhanden)."""
    with con(DB_VORJAHRE[2022]) as c:
        rows = c.execute("""SELECT zeile_nr, betrag_eur, seite FROM wert WHERE plan = 'Ergebnisplan' AND ebene = 'budget'
                            AND budget_kz = ? AND art = 'Ergebnis' AND jahr = 2020 AND zeile_nr IN (17, 25)""",
                         (th,)).fetchall()
    return {z["zeile_nr"]: (z["betrag_eur"], z["seite"]) for z in rows}


def ist_2020(produkt):
    """Zeilen 17 und 25 Ist 2020 je Produkt, vorläufig aus dem Entwurf HH 2022 (HH2022_E, PR #374)."""
    with con(DB_VORJAHRE[2022]) as c:
        rows = c.execute("""SELECT zeile_nr, betrag_eur, dokument_id, seite FROM wert WHERE plan = 'Ergebnisplan'
                            AND ebene = 'produkt' AND produkt_nr = ? AND art = 'Ergebnis' AND jahr = 2020
                            AND zeile_nr IN (17, 25)""", (produkt,)).fetchall()
    return {z["zeile_nr"]: (z["betrag_eur"], z["seite"], z["dokument_id"]) for z in rows}


def grundrechnung_th(th, produkte, regeln):
    """Grundrechnung (DOKUPRAXIS B3): Gesamtkosten = Zeile 17, Zuschuss = −Zeile 25, Ist 2020 und Ist 2025, Mio. EUR.

    Ist 2025 je Produkt aus HH 2027. Ist 2020 gibt es nur je Budget (HH 2022); übertragene Rechnung (ü):
    - Produkte, die 2020 im Budget des Teilhaushalts standen (Spalte budget_2020 = ja in hebel_regeln.csv):
      Ist 2021 × (Budget Ist 2020 ÷ Summe derselben Produkte Ist 2021); die Summe ergibt genau den Budgetwert 2020.
    - übrige Produkte (2020 in anderen Budgets ohne Produktwerte): Ist 2021 eingesetzt.
    Seit PR #374 gibt es ein vorläufiges Ist 2020 je Produkt aus dem Entwurf HH 2022 (HH2022_E); es hat Vorrang.
    Jeder Wert ist genau einmal gezählt."""
    werte, b20 = {}, budget_2020(th)
    imbudget = [p for p in produkte if regeln.get(p, {}).get("budget_2020") == "ja"]
    i21 = {p: ist_2021(p) for p in produkte}
    summe21 = {n: sum(i21[p].get(n, (0.0, None))[0] for p in imbudget) for n in (17, 25)}
    for p in produkte:
        z25 = produktzeilen(p, 2025)
        e = {}
        for n, name in ((17, "kosten"), (25, "zuschuss")):
            vz = -1 if n == 25 else 1
            w21 = i21[p].get(n, (None, None))[0]
            v20 = ist_2020(p).get(n)
            if v20 is not None:            # vorläufiges Ist 2020 je Produkt (Entwurf HH 2022) hat Vorrang
                w20, art = v20[0], f"vorläufig: {v20[2]} S. {v20[1]}"
            elif p in imbudget and n in b20 and summe21[n]:
                w20, art = w21 * b20[n][0] / summe21[n], "ü: Ist 2021 × Budgetverhältnis 2020/2021"
            elif w21 is not None:
                w20, art = w21, "ü: Ist 2021"
            else:
                w20, art = None, "–"
            e[name] = {"ist_2020": r(vz * w20 / 1e6, 4) if w20 is not None else None, "art_2020": art,
                       "ist_2025": r(vz * z25.get(n, (0.0, None))[0] / 1e6, 4),
                       "beleg_2025": {"quelle": "HH2027_T1", "seite": z25.get(n, (0, None))[1]},
                       "beleg_2021": {"quelle": "HH2023_HP", "seite": i21[p].get(n, (0, None))[1]}}
        werte[p] = e
    kap = {name: {"ist_2020": r(sum(werte[p][name]["ist_2020"] or 0 for p in produkte), 4),
                  "ist_2025": r(sum(werte[p][name]["ist_2025"] for p in produkte), 4)} for name in ("kosten", "zuschuss")}
    kap["budget_2020"] = {"kosten": r(b20[17][0] / 1e6, 4), "zuschuss": r(-b20[25][0] / 1e6, 4),
                          "quelle": "HH2022_HP", "seite": b20[17][1], "produkte": imbudget} if b20 else None
    return werte, kap


def hebel(regel, produkt, gu_2025):
    """Wirkung 2032 nominal (DOKUPRAXIS B4/B5), Mio. EUR in Euro von 2032. Alles [M].

    Basis Ist 2025 laut HH 2027 ohne Gebäudeunterhalt (ab 2027 im Immobilienmanagement, sonst doppelt gezählt).
    Kosten (Zeilen 17 + 24) ohne Abschreibungen wachsen bis 2032 mit FORTSCHREIBUNG (3,5 % pro Jahr); Abschreibungen
    (Zeile 16) und Erträge bleiben konstant.
    Entgeltwirkung (für alle Produkte gleich): Ziel × Kosten 2032 − Entgelte Ist 2025 (Zeilen 4 + 5) − Mehrertrag,
           der schon im Plan 2027 steht (Gegenprobe B1; nur wenn positiv). real = Ziel `zieldeckung`, best = Ziel
           `zieldeckung_best` (sonst wie real).
    Kürzung (nur Best Case, getrennt ausgewiesen): Anteil `best_kuerzung` (25 %) des Zuschusses 2032, der nach
           Mehrertrag und Entgeltwirkung real bleibt. T19 liest nur die Entgeltwirkung und rechnet die Kürzung selbst.
    Jahrespfad: Entgelte in `stufen` gleichen Stufen ab 2028 (Musikschulen 5 bis 2032, Museen und Burg 3 bis 2030),
           Kürzung in fünf Stufen 2028–2032; zahlungswirksam."""
    z25, z27 = produktzeilen(produkt, 2025), produktzeilen(produkt, 2027)
    w = lambda z, n: z.get(n, (0.0, None))[0]
    kosten_25 = (w(z25, 17) + w(z25, 24) - gu_2025) / 1e6
    entgelte_25, entgelte_27 = (w(z25, 4) + w(z25, 5)) / 1e6, (w(z27, 4) + w(z27, 5)) / 1e6
    zuschuss_25 = (-w(z25, 25) - gu_2025) / 1e6
    afa_25 = w(z25, 16) / 1e6
    kosten_32 = (kosten_25 - afa_25) * FORTSCHREIBUNG + afa_25
    mehrertrag_27 = max(entgelte_27 - entgelte_25, 0.0)
    zuschuss_32 = zuschuss_25 + (kosten_25 - afa_25) * (FORTSCHREIBUNG - 1)
    weg = [f"Basis Ist 2025 ohne Gebäudeunterhalt: Kosten {kosten_25:.3f}, Entgelte {entgelte_25:.3f}, "
           f"Zuschuss {zuschuss_25:.3f} Mio. EUR; Kosten 2032 = ({kosten_25:.3f} − Abschreibungen {afa_25:.3f}) × "
           f"{FORTSCHREIBUNG} + {afa_25:.3f} = {kosten_32:.3f}, "
           f"Zuschuss 2032 ohne Maßnahme {zuschuss_32:.3f} Mio. EUR"]
    stufen = int(regel.get("stufen") or STUFEN)
    entgelt = {}
    for fall, feld in (("real", "zieldeckung"), ("best", "zieldeckung_best")):
        ziel = regel.get(feld) or regel.get("zieldeckung")
        if not ziel:
            entgelt[fall] = 0.0
            continue
        ziel = float(ziel)
        entgelt[fall] = max(ziel * kosten_32 - entgelte_25 - mehrertrag_27, 0.0)
        if fall == "real" or regel.get("zieldeckung_best"):
            weg.append(f"Entgelte {fall} auf {ziel:.0%} Kostendeckung: {ziel:.2f} × {kosten_32:.3f} − Entgelte Ist 2025 "
                       f"{entgelte_25:.3f} − Mehrertrag Plan 2027 {mehrertrag_27:.3f} = {entgelt[fall]:.3f} Mio. EUR, "
                       f"{stufen} Stufen ab {VOLL_AB}, voll {VOLL_AB + stufen - 1}")
    anteil = float(regel["best_kuerzung"]) if regel.get("best_kuerzung") else 0.0
    rest = max(zuschuss_32 - mehrertrag_27 - entgelt["real"], 0.0)
    kuerzung = anteil * rest
    if anteil:
        weg.append(f"Best Case Kürzung {anteil:.0%} des übrigen Zuschusses 2032: {anteil:.2f} × {rest:.3f} = {kuerzung:.3f} Mio. EUR, "
                   f"fünf Stufen 2028–2032")
    real, best = entgelt["real"], entgelt["best"] + kuerzung
    pfad = lambda x, n: {j: r(x * min(j - VOLL_AB + 1, n) / n) for j in range(VOLL_AB, 2033)} if x else {}
    p_real, p_eb, p_k = pfad(real, stufen), pfad(entgelt["best"], stufen), pfad(kuerzung, STUFEN)
    voll = max([VOLL_AB + stufen - 1 if entgelt["best"] else 0, VOLL_AB + STUFEN - 1 if kuerzung else 0]) or None
    return {"real_mio": r(real, 2), "best_mio": r(best, 2),
            "entgelt_real_mio": r(entgelt["real"], 3), "entgelt_best_mio": r(entgelt["best"], 3),
            "kuerzung_best_mio": r(kuerzung, 3), "stufen_entgelt": stufen,
            "ab": VOLL_AB, "voll_ab": voll, "voll_ab_real": VOLL_AB + stufen - 1 if real else None,
            "zahlungswirksam": True, "euro_von": 2032,
            "pfad_real": p_real, "pfad_entgelt_best": p_eb, "pfad_kuerzung_best": p_k,
            "pfad_best": {j: r((p_eb.get(j) or 0) + (p_k.get(j) or 0)) for j in range(VOLL_AB, 2033)} if best else {},
            "basis_2025": {"kosten_mio": r(kosten_25), "entgelte_mio": r(entgelte_25), "entgelte_plan_2027_mio":
                           r(entgelte_27), "mehrertrag_plan_2027_mio": r(mehrertrag_27), "zuschuss_mio": r(zuschuss_25),
                           "gebaeudeunterhalt_mio": r(gu_2025 / 1e6)},
            "zuschuss_2032_ohne_massnahme_mio": r(zuschuss_32, 2),
            "regel": regel.get("regel", ""), "rechenweg": weg}


# ------------------------------------------------------------------ Grafiken (SVG, ohne Fremdbibliothek)
def svg_zeitreihe(reihe, titel, ziel):
    """Zuschussbedarf in Mio. EUR (DOKUPRAXIS B2): Ist 2020–2025 durchgezogen, Ansatz 2026 und Plan 2027 gestrichelt.
    Jahre ohne Produktwert (2020, 2022) bleiben Lücken, die Ist-Linie wird dort unterbrochen."""
    jahre = list(range(2020, 2028))
    werte = {e["jahr"]: (e["eur"] / 1e6, e["art"]) for e in reihe if e["jahr"] in jahre}
    svg = gr.Svg(titel, "Zuschussbedarf je Jahr ohne Gebäudeunterhalt in Mio. EUR, Ist 2021–2025, Ansatz 2026 und Plan 2027 laut HH 2027.", b=640, h=262)
    ist = [j for j, (_, a) in werte.items() if a == "Ist"]
    plan = [j for j, (_, a) in werte.items() if a == "Plan"]
    beschriften = sorted({min(ist), max(ist)} if ist else set()) + [j for j in (2027,) if j in plan]
    x, y = gr.zeitreihe_ist_plan(svg, werte, jahre, oben=44, unten=232, links=46, rechts=570, nk=2,
                                 beschriften=beschriften)
    eintraege = [("Ist", gr.TEXT, "linie"), ("Ansatz 2026 und Plan 2027", gr.IST, "linie_plan")]
    gr.legende(svg, 20, 14, eintraege)
    svg.schreibe(ziel)


def svg_uebersicht(punkte, titel, ziel):
    """Balken: Zuschuss 2032 ohne Maßnahmen je Punkt (Farbe = Rechtsbindung), darin Wirkung 2032 realistisch und
    zusätzlich Best Case (alles Euro von 2032, DOKUPRAXIS B5)."""
    O, Z = 34, 24
    svg = gr.Svg(titel, "Zuschuss 2032 ohne Maßnahmen je Produkt in Mio. EUR mit Wirkung der Maßnahmen 2032, realistisch und Best Case.",
                 b=640, h=O + Z * len(punkte) + 26)
    gr.balken_h(svg, [dict(label=p["label"], wert=p["zb_2032"],
                           farbe=gr.RECHTSBINDUNG.get(p["rechtsbindung"], gr.IST),
                           teile=[(p.get("real") or 0, gr.GUT),
                                  (max((p.get("best") or 0) - (p.get("real") or 0), 0), gr.GUT_ZUSATZ)])
                      for p in punkte], oben=O, links=170, rechts=60, zeile=Z, schritt=0.5)
    rb = sorted({p["rechtsbindung"] for p in punkte})
    gr.legende(svg, 20, 14, [(f"Zuschuss 2032 ohne Maßnahmen ({', '.join(rb)})", gr.RECHTSBINDUNG.get(rb[0], gr.IST) if len(rb) == 1 else gr.IST, "flaeche"),
                              ("Wirkung realistisch", gr.GUT, "flaeche"), ("zusätzlich Best Case", gr.GUT_ZUSATZ, "flaeche")])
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
    gr_werte, gr_kapitel = grundrechnung_th(a.th, [p["produkt"] for p in alle], regeln)
    for p in alle:
        stufe = "voll" if p["zb_2027"] >= SCHWELLE_VOLL else "kurz" if p["zb_2027"] >= SCHWELLE_KURZ else None
        if stufe is None:
            rest.append(p)
            continue
        pid = f"D{a.th}-{p['produkt']}"
        regel = regeln.get(p["produkt"], {})
        st = struktur_2027(p["produkt"])
        gu = {e["jahr"]: e["eur"] for e in gebaeudeunterhalt(p["produkt"])}.get(2025) or 0.0
        reihe = reihe_zuschuss(p["produkt"])
        zb = r(p["zb_2027"], 2)
        hb = hebel(regel, p["produkt"], gu)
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
            "grundrechnung": gr_werte[p["produkt"]],
            "gebaeudeunterhalt_eur": gebaeudeunterhalt(p["produkt"]),
            "mengen": kennzahl(p["produkt"]),
            "hinweis": "Ist = vorläufiges Ergebnis laut Plan zwei Jahre später; 2020 und 2022 ohne Produktwerte. "
                       "Hebel [M] nach hebel_regeln.csv, Wirkung 2032 in Euro von 2032.",
        }
        # Kosten je Mengeneinheit (Zuschussbedarf ÷ Menge), nur wo beide Werte vorliegen [R]
        je = {}
        for name, werte in daten["mengen"].items():
            zbj = {e["jahr"]: e["eur"] for e in reihe}
            je[name] = [{"jahr": w["jahr"], "art": w["art"], "eur": r(zbj[w["jahr"]] / w["wert"], 2)}
                        for w in werte if w["jahr"] in zbj and w["wert"]]
        daten["zuschuss_je_einheit"] = je
        kz = kennzahlen(daten, regel)
        b = hb["basis_2025"]
        daten["kennzahlen"] = {**(kz or {}), "entgeltdeckung_2025": r(b["entgelte_mio"] / b["kosten_mio"], 3)
                               if b["kosten_mio"] else None}
        schreibe_json(ordner / "daten" / f"{pid}.json", daten)
        if stufe == "voll":
            gu_j = {e["jahr"]: e["eur"] or 0.0 for e in daten["gebaeudeunterhalt_eur"]}   # Verschiebung bereinigt (B2)
            bereinigt = [{**e, "eur": r(e["eur"] - gu_j.get(e["jahr"], 0.0), 2)} for e in reihe]
            svg_zeitreihe(bereinigt, regel.get("grafiktitel") or p["bezeichnung"], ordner / "grafiken" / f"{pid}_1.svg")
        uebersicht.append({"id": pid, "produkt": p["produkt"], "label": regel.get("label") or p["bezeichnung"][:30],
                           "zb_2027": zb, "zb_2032": hb["zuschuss_2032_ohne_massnahme_mio"], "real": hb["real_mio"],
                           "entgelt_real": hb["entgelt_real_mio"], "entgelt_best": hb["entgelt_best_mio"],
                           "kuerzung_best": hb["kuerzung_best_mio"], "voll_ab": hb["voll_ab"], "best": hb["best_mio"], "stufe": stufe,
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
           "grundrechnung": gr_kapitel,
           "zuschuss_2032_ohne_massnahme_mio": r(sum(p["zb_2032"] for p in uebersicht), 2),
           "entgelt_real_mio": r(sum(p["entgelt_real"] for p in uebersicht), 3),
           "entgelt_best_mio": r(sum(p["entgelt_best"] for p in uebersicht), 3),
           "kuerzung_best_mio": r(sum(p["kuerzung_best"] for p in uebersicht), 3),
           "hebel_real_mio": r(sum(p["real"] for p in uebersicht), 2),
           "hebel_best_mio": r(sum(p["best"] for p in uebersicht), 2),
           "gruppen_mio": {k: r(v, 2) for k, v in sorted(gruppen.items(), key=lambda kv: -kv[1])},
           "punkte": uebersicht, "quelle": "HH2027_T1, Ergebnisplan Zeile 25 je Produkt"}
    ms = [p["produkt"] for p in uebersicht if regeln.get(p["produkt"], {}).get("gruppe") == "Musikschulen"]
    if ms:                          # Schüler je feste Lehrkraft-Stelle (◇), Ist 2025 und Plan 2027
        st = musikschul_stellen()
        kap["musikschulen_befristet_09c"] = befristete_stellen()
        kap["musikschulen_schueler_je_lehrkraftstelle"] = {}
        for prod in ms:
            f = ordner / "daten" / f"D{a.th}-{prod}.json"
            d = json.loads(f.read_text(encoding="utf-8"))
            schueler = {e["jahr"]: e["wert"] for e in d["mengen"].get("Schüler", [])}
            kap["musikschulen_schueler_je_lehrkraftstelle"][prod] = [
                {"jahr": j, "art": e["art"], "schueler": schueler[j], "stellen": e["stellen"],
                 "je_stelle": r(schueler[j] / e["stellen"], 0), "ungeprueft": True, "quelle": e["quelle"], "seite": e["seite"]}
                for j, e in sorted(st.get(prod, {}).items()) if j in schueler and e["stellen"]]
    kap["kennzahlen"] = {p["produkt"]: json.loads((ordner / "daten" / f"{p['id']}.json").read_text(encoding="utf-8"))["kennzahlen"]
                         for p in uebersicht}
    schreibe_json(ordner / "daten" / f"D{a.th}-00.json", kap)
    titel = (lambda f: f.read_text(encoding="utf-8").strip() if f.exists() else "Übersicht")(ordner / "daten" / f"D{a.th}-00_grafiktitel.txt")
    svg_uebersicht(uebersicht, titel, ordner / "grafiken" / f"D{a.th}-00_1.svg")
    print(f"TH {a.th}: {len(uebersicht)} Steckbriefe, Sammelzeile {len(rest)} Produkte, "
          f"Zuschussbedarf 2027 {summe:.2f} Mio. EUR")


if __name__ == "__main__":
    main()
