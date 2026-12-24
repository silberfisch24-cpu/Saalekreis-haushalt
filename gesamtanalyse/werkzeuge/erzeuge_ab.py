#!/usr/bin/env python3
"""T20.AB – Daten und Grafiken für Teil A (Datenlage) und Teil B (Gesamtlage) der Gesamtanalyse.

Rechnet nichts neu, was es schon gibt: liest die DB und die gemergten Ausgaben von T9 (analysen/hauptbefunde/out),
T10 (analysen/verbindlichkeiten_ruecklagen/out) und T15 (analysen/langfristlinien/out). Jede Zahl kommt mit Beleg
(dokument_id, Seite) bzw. Herkunftsdatei in daten/<id>.json; Text und Grafik lesen dieselben Werte.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_ab.py
Schreibt: gesamtanalyse/A_datenlage/{daten,grafiken}/, gesamtanalyse/B_gesamtlage/{daten,grafiken}/
Exit 1, wenn eine Gegenprobe gegen die Quellanalyse scheitert.
"""
import collections
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
GA = ROOT / "gesamtanalyse"
DB = ROOT / "db" / "haushalt.sqlite"
T9 = ROOT / "analysen" / "hauptbefunde" / "out"
T10 = ROOT / "analysen" / "verbindlichkeiten_ruecklagen" / "out"
T15 = ROOT / "analysen" / "langfristlinien" / "out"
DOK = "HH2027_T1"
PJ, PS = 2027, "Vorlage"

import grafik as g  # gemeinsame SVG-Bausteine (T20.V), Farben Atlas hell

# Farben und Schrift aus werkzeuge/grafik.py (DOKUPRAXIS §2, Entscheidung T20 17.12.2026)
INK, MUTED, GRID, GRAU = g.TEXT, g.GEDAEMPFT, g.RASTER, g.IST
BLAU, ORANGE = g.GUT, g.SCHLECHT
BLAU_H, ORANGE_H, GRAU_H = g.GUT_HELL, g.SCHLECHT_HELL, g.IST_HELL
FONT = g.SCHRIFT

FEHLER = []


def pruefe(name, ok, detail=""):
    if not ok:
        FEHLER.append(f"{name}: {detail}")


def de(x, nk=1, vz=False):
    s = f"{x:+,.{nk}f}" if vz else f"{x:,.{nk}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".").replace("-", "−")


# ------------------------------------------------------------------ Quellen lesen
def db():
    return sqlite3.connect(DB)


def gesamt(con, plan, zeile):
    rows = con.execute("select jahr, betrag_eur, seite from wert where planjahr=? and planstand=? and ebene='gesamt' "
                       "and plan=? and zeile_nr=? order by jahr", (PJ, PS, plan, zeile)).fetchall()
    return {j: (b / 1e6, s) for j, b, s in rows}


def seite(con, dok, s):
    r = con.execute("select text from seite where dokument_id=? and seite=?", (dok, s)).fetchone()
    return re.sub(r"\s+", " ", r[0]) if r else ""


def zahl(con, dok, s, muster):
    m = re.search(muster, seite(con, dok, s))
    if not m:
        FEHLER.append(f"Textbeleg {dok} S. {s} nicht gefunden: {muster}")
        return None
    return float(m.group(1).replace(".", "").replace(",", "."))


def lies_csv(pfad, trenn=";"):
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=trenn))


def a5(reihe, quelle=None):
    out = {}
    for z in lies_csv(T9 / "a5_reihen.csv"):
        if z["reihe"] == reihe and (quelle is None or z["quelle"] == quelle):
            out[int(z["jahr"])] = float(z["wert_teur"]) / 1000
    return out


# ------------------------------------------------------------------ SVG-Bausteine (werkzeuge/grafik.py)
Svg, esc, legende_ist_plan = g.Svg, g.esc, g.legende_ist_plan


def saeulen(svg, werte, **kw):
    kw.setdefault("schritt", 20)          # bisheriger Standard dieses Generators
    return g.saeulen(svg, werte, **kw)


def speichere(teil, pid, daten, svg=None):
    ordner = GA / teil
    (ordner / "daten").mkdir(parents=True, exist_ok=True)
    daten = {"id": pid, "erzeugt_von": "gesamtanalyse/werkzeuge/erzeuge_ab.py", **daten}
    (ordner / "daten" / f"{pid}.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if svg:
        svg.schreibe(ordner / "grafiken" / f"{pid}_1.svg")


# ------------------------------------------------------------------ Teil A
def a01(con):
    """Bestandsmatrix 2019–2027 in vier Stufen (Christian 24.12.2026): direkt aus dem beschlossenen Dokument, abgeleitet
    (vorhanden, aber aus Entwurf oder Vorjahresspalte), lückenhaft (ein Teil fehlt wirklich), fehlt; dazu „gibt es nicht“."""
    jahre = list(range(2019, 2028))
    ebenen, stellen, kennz = {}, {}, {}
    for j in range(2020, 2027):
        c = sqlite3.connect(ROOT / "db" / f"haushalt_{j}.sqlite")
        ebenen[j] = dict(c.execute("select ebene, count(*) from wert group by ebene").fetchall())
    ebenen[2027] = dict(con.execute("select ebene, count(*) from wert where planjahr=2027 group by ebene").fetchall())
    # Stellen/Kennzahlen: Tabellen „nicht freigegeben“ (Sperre) → Bestand aus den Erfassungsdateien zählen
    for j in range(2020, 2028):
        st = ROOT / "data" / f"hh{j}" / "stellenplan.csv"
        kz = ROOT / "data" / f"hh{j}" / "kennzahlen.csv"
        stellen[j] = len({z["produkt_nr"] for z in lies_csv(st, ",") if z["bereich"] == "Teilplan"}) if st.exists() else 0
        kennz[j] = len(lies_csv(kz, ",")) if kz.exists() else 0
    ja = {int(z["ja_jahr"]) for z in lies_csv(ROOT / "data" / "ja" / "ja_eckwerte.csv")}
    pdf = {p.name for p in (ROOT / "raw" / "pdf").glob("*.pdf")}
    texte = {j for j in jahre if (ROOT / "data" / "texte" / f"texte_{j}.jsonl").exists()}

    def nt(j):
        if j in (2020, 2025, 2026):
            return "voll", "Nachtrag als Änderungsebene"
        if j == 2022:
            return "voll", "Nachtrag ändert nur VE (data/hh2022)"
        return "keiner", "kein Nachtrag (Vorbericht)"

    zeilen = [
        ("Plan Gesamt + Teilhaushalte",
         {j: ("voll", f"{ebenen[j].get('gesamt', 0) + ebenen[j].get('budget', 0)} Werte") if j in ebenen
          else ("fehlt", "nicht geparst") for j in jahre}),
        ("Plan Produkte + Konten",
         {j: ("voll", f"{ebenen[j].get('produkt', 0)} Produktwerte") if ebenen.get(j, {}).get("produkt")
          else ("fehlt", "Teil I ohne Produktpläne bzw. nur Kurzfassung") for j in jahre}),
        ("Stellen je Produkt",
         {j: ("voll", f"{stellen[j]} Produkte (Teilstellenpläne)") if stellen.get(j) else ("fehlt", "–") for j in jahre}),
        ("Kennzahlen und Mengen",
         {j: ("voll", f"{kennz[j]} Werte (nicht unabhängig geprüft)") if kennz.get(j) else ("fehlt", "–") for j in jahre}),
        ("Nachtrag", {j: nt(j) for j in jahre}),
        ("Jahresabschluss (Gesamtzahlen)",
         {j: ("voll", "data/ja") if j in ja else ("fehlt", "JA 2025 beim RPA, unveröffentlicht" if j == 2025
                                                    else "Jahr läuft / noch nicht fällig") for j in jahre}),
        ("Genehmigung Kommunalaufsicht",
         {j: ("voll", "Verfügung liegt vor, als Text ausgewertet") if f"{j}_Genehmigung_LVwA-Verfuegung.pdf" in pdf
          else ("fehlt", "nicht beschafft") for j in jahre}),
        ("Verwaltungstexte", {j: ("voll", "data/texte") if j in texte else ("fehlt", "–") for j in jahre}),
    ]
    # Sonderfälle mit Beleg in den Erfassungsberichten
    zeilen[0][1][2019] = ("fehlt", "nur Ist über JA 2019")
    zeilen[1][1][2021] = ("abgeleitet", "Ansatz 2021 aus dem Entwurf HH 2022 (Σ je Teilhaushalt = Beschluss), "
                                  "vorläufiges Ist 2019 aus dem Entwurf HH 2021")
    zeilen[1][1][2022] = ("abgeleitet", "Ansatz 2022 nur als Vorjahresspalte HH 2023, vorläufiges Ist 2020 aus dem Entwurf HH 2022")
    # Geprüfter Bilddruck gilt als direkt entnommen (Christian 24.12.2026); offen nur Gesamtfinanzplan Z. 28–30 des
    # Finanzplanungsjahrs 2026 (im HH 2026 selbst enthalten)
    zeilen[0][1][2023] = ("voll", "Bilddruck per Texterkennung erfasst und geprüft (data/hh2023)")
    zeilen[3][1][2021] = ("abgeleitet", "Kennzahlen aus dem Entwurf HH 2021 (HH2021_E)")
    zeilen[3][1][2022] = ("abgeleitet", "Kennzahlen aus dem Entwurf HH 2022 (HH2022_E)")
    zeilen[7][1][2024] = ("luecke", "nur Vorbericht-Erläuterungen (data/texte/README_2024.md)")
    zeilen[5][1][2020] = ("luecke", "kein eigener Abschluss: Bilanz 2020 und Rechenschaftsbericht, Anlagen 3–5 nur für 2021 (data/ja/README.md)")
    zeilen[5][1][2024] = ("luecke", "Anlage 5 (übertragene Ermächtigungen) nur unscharf gedruckt, nicht erfasst (data/ja/README.md)")
    zeilen[4][1][2027] = ("keiner", "–")
    zeilen[5][1][2026] = ("keiner", "Jahr läuft")
    zeilen[5][1][2027] = ("keiner", "–")
    zeilen[6][1][2027] = ("keiner", "noch nicht erteilt")
    pruefe("A-01 JA-Jahre", ja == {2019, 2020, 2021, 2022, 2023, 2024}, sorted(ja))
    pruefe("A-01 Produkte 2020/2023", ebenen[2020].get("produkt") and ebenen[2023].get("produkt"), "")
    pruefe("A-01 Stellen und Kennzahlen 2020–2027", all(stellen[j] and kennz[j] for j in range(2020, 2028)),
           {j: (stellen[j], kennz[j]) for j in stellen})

    svg = Svg("Haushalte 2020–2027 erfasst, 2021/2022 je Produkt abgeleitet",
              "Matrix Datenbestand je Haushaltsjahr 2019–2027 und Unterlage: direkt aus dem beschlossenen Dokument, "
              "abgeleitet, lückenhaft, fehlt.",
              760, 466)
    links, oben, zb, zh = 220, 70, 58, 38
    for i, j in enumerate(jahre):
        svg.text(links + i * zb + zb / 2, oben - 10, str(j), 12, INK, "middle", 600)
    farbe = FARBE_STUFE
    for r, (name, werte) in enumerate(zeilen):
        yy = oben + r * zh
        svg.text(links - 10, yy + zh / 2 + 4, name, 12, INK, "end")
        for i, j in enumerate(jahre):
            f, tf, zeichen = farbe[werte[j][0]]
            svg.rect(links + i * zb + 2, yy + 2, zb - 4, zh - 4, f, GRID if f == "#ffffff" else None)
            svg.text(links + i * zb + zb / 2, yy + zh / 2 + 5, zeichen, 11 if len(zeichen) > 1 else 14, tf, "middle", 600)
    ly = oben + len(zeilen) * zh + 24
    x = 20
    for k, lab in [("voll", "direkt"), ("abgeleitet", "abgeleitet"), ("vorl", "vorläufig"), ("luecke", "lückenhaft"),
                   ("fehlt", "fehlt"), ("keiner", "gibt es nicht / noch nicht")]:
        f, tf, z = farbe[k]
        svg.rect(x, ly - 11, 16, 14, f, GRID if f == "#ffffff" else None)
        svg.text(x + 8, ly, "" if len(z) > 1 else z, 11, tf, "middle", 600)
        svg.text(x + 22, ly, lab, 11.5, INK)
        x += 40 + 6.6 * len(lab)
    svg.quelle("Quelle: db/haushalt_2020–2026.sqlite, db/haushalt.sqlite (2027), data/ja/ja_eckwerte.csv, raw/pdf, data/texte;",
               "Erfassungsberichte data/hh2020–hh2023, data/ja/README.md. Stand 21.12.2026.")
    speichere("A_datenlage", "A-01", {"matrix": {n: {str(j): list(w[j]) for j in jahre} for n, w in zeilen},
                                      "werte_je_ebene": {str(j): ebenen[j] for j in ebenen}}, svg)
    return {n: w for n, w in zeilen}


FARBE_STUFE = {"voll": (BLAU, "#ffffff", "✓"), "abgeleitet": (BLAU_H, INK, "abg."), "vorl": (BLAU_H, INK, "vorl."),
               "luecke": (ORANGE_H, ORANGE, "Lücke"), "fehlt": (ORANGE, "#ffffff", "✗"), "keiner": ("#ffffff", MUTED, "–")}


def a00(con, matrix):
    """Kapitelanfang Teil A: vereinfachte Übersicht für den Leser (Plan je Teilhaushalt und Produkt, Ist je Produkt,
    Jahresabschluss), abgeleitet aus der Bestandsmatrix A-01 (Anhang) und dem Ist je Produkt (Ist X im Plan X+2)."""
    jahre = list(range(2019, 2028))
    ist = {}
    for j in range(2018, 2026):
        pj = j + 2
        c = con if pj == 2027 else sqlite3.connect(ROOT / "db" / f"haushalt_{pj}.sqlite")
        zus = " and planjahr=2027" if pj == 2027 else ""
        ist[j] = c.execute(f"select count(*) from wert where art='Ergebnis' and ebene='produkt' and jahr=?{zus}",
                           (j,)).fetchone()[0]
    ohne = [j for j in ist if not ist[j]]
    pruefe("A-00 Ist je Produkt lückenlos 2018–2025", ohne == [], ohne)

    def ist_stufe(j):
        if j >= 2026:
            return ("keiner", "Jahr läuft bzw. noch nicht begonnen")
        if j in (2019, 2020):
            return ("abgeleitet", f"aus dem Entwurf HH {j + 2}")
        if j == 2025:
            return ("vorl", "Ergebnis 2025 im HH 2027, Jahresabschluss 2025 steht aus")
        return ("voll", f"Spalte Ergebnis im HH {j + 2}")

    zeilen = [("Plan je Teilhaushalt", matrix["Plan Gesamt + Teilhaushalte"]),
              ("Plan je Produkt", matrix["Plan Produkte + Konten"]),
              ("Ist je Produkt", {j: ist_stufe(j) for j in jahre}),
              # Hauptteil: Gesamtzahlen 2020/2024 vollständig → Haken; „lückenhaft“ nur im Anhang (A-01)
              ("Jahresabschluss", {j: ("voll", "Gesamtzahlen vollständig, einzelne Anlagen fehlen (A-01)")
                                   if w[0] == "luecke" else w
                                   for j, w in matrix["Jahresabschluss (Gesamtzahlen)"].items()})]
    svg = Svg("Haushalte 2020–2027 und Abschlüsse 2019–2024 liegen vor, der Abschluss 2025 fehlt",
              "Übersicht 2019–2027: Plan je Teilhaushalt und je Produkt, Ist je Produkt, Jahresabschluss; "
              "direkt aus dem beschlossenen Dokument, abgeleitet, vorläufig, fehlt.", 760, 268)
    links, oben, zb, zh = 220, 40, 58, 40
    for i, j in enumerate(jahre):
        svg.text(links + i * zb + zb / 2, oben - 10, str(j), 12, INK, "middle", 600)
    for r, (name, werte) in enumerate(zeilen):
        yy = oben + r * zh
        svg.text(links - 10, yy + zh / 2 + 4, name, 12, INK, "end")
        for i, j in enumerate(jahre):
            f, tf, zeichen = FARBE_STUFE[werte[j][0]]
            svg.rect(links + i * zb + 2, yy + 2, zb - 4, zh - 4, f, GRID if f == "#ffffff" else None)
            svg.text(links + i * zb + zb / 2, yy + zh / 2 + 5, zeichen, 11 if len(zeichen) > 1 else 14, tf, "middle", 600)
    ly = oben + len(zeilen) * zh + 26
    x = 20
    for k, lab in [("voll", "direkt"), ("abgeleitet", "abgeleitet"), ("vorl", "vorläufig"),
                   ("fehlt", "fehlt"), ("keiner", "gibt es noch nicht")]:
        f, tf, z = FARBE_STUFE[k]
        svg.rect(x, ly - 11, 16, 14, f, GRID if f == "#ffffff" else None)
        svg.text(x + 8, ly, "" if len(z) > 1 else z, 11, tf, "middle", 600)
        svg.text(x + 22, ly, lab, 11.5, INK)
        x += 40 + 6.6 * len(lab)
    svg.quelle("Quelle: Bestandsmatrix A-01 (Anhang A); Ist je Produkt aus der Spalte Ergebnis des Plans zwei Jahre später.")
    speichere("A_datenlage", "A-00", {"uebersicht": {n: {str(j): list(w[j]) for j in jahre} for n, w in zeilen},
                                      "ist_produkt_werte": {str(j): ist[j] for j in ist}}, svg)


# ------------------------------------------------------------------ Teil B

def b00():
    """Kapitelanfang Teil B: alle Punkte mit Ampel aus den Köpfen der Kapiteldokumente."""
    farbe = g.AMPEL
    punkte = []
    for f in sorted((GA / "B_gesamtlage").glob("B-[0-9][0-9]_*.md")):
        kopf = dict(re.findall(r"^(id|titel|ampel): *(.+)$", f.read_text(encoding="utf-8").split("\n---", 1)[0], re.M))
        punkte.append(kopf)
    punkte.sort(key=lambda k: (["rot", "gelb", "grün"].index(k["ampel"]), k["id"]))
    anz = collections.Counter(k["ampel"] for k in punkte)
    pruefe("B-00 Punkte", len(punkte) == 11 and anz["rot"] == 6 and anz["gelb"] == 5, dict(anz))

    svg = Svg(f"{anz['rot']} von {len(punkte)} Befunden der Gesamtlage zeigen deutlichen Handlungsbedarf",
              "Liste der Punkte B-01 bis B-11 nach Ampel: rot = deutlicher Handlungsbedarf, gelb = prüfen/nachsteuern.",
              760, 120 + 26 * len(punkte))
    y = 64
    for k in punkte:
        svg.add(f'<circle cx="30" cy="{y - 4}" r="6" fill="{farbe[k["ampel"]]}"/>')
        svg.text(44, y, k["ampel"], 11.5, MUTED)
        svg.text(90, y, k["id"], 12, INK, w=600)
        svg.text(140, y, k["titel"], 12.5, INK)
        y += 26
    svg.text(20, y + 6, "Ampel (DOKUPRAXIS): rot = deutlicher Handlungsbedarf · gelb = prüfen/nachsteuern", 11.5, INK)
    svg.quelle("Quelle: Köpfe der Kapiteldokumente B-01 … B-11 (Feld ampel). Stand 17.12.2026.")
    speichere("B_gesamtlage", "B-00", {"punkte": punkte, "anzahl": dict(anz)}, svg)

def b01(con):
    l1 = {int(z["jahr"]): z for z in lies_csv(T15 / "l1_jahresergebnis.csv")}
    ep = gesamt(con, "Ergebnisplan", 22)
    reihe = [(str(j), float(l1[j]["ergebnis"]), "Ist", f"{l1[j]['dokument_id']} S. {l1[j]['seite']}")
             for j in range(2019, 2026)]
    reihe += [(str(j), ep[j][0], "Plan", f"{DOK} S. {ep[j][1]}") for j in range(2026, 2031)]
    pruefe("B-01 Ist 2025 = DB", abs(float(l1[2025]["ergebnis"]) - ep[2025][0]) < 0.01)
    summe = sum(ep[j][0] for j in range(2027, 2031))
    svg = Svg("Ab 2026 plant der Kreis jedes Jahr 35 bis 48 Mio. EUR Defizit",
              "Jahresergebnis 2019–2025 Ist und 2026–2030 Plan in Mio. EUR.")
    saeulen(svg, [(a, b, c) for a, b, c, _ in reihe], vmin=-60, vmax=40)
    legende_ist_plan(svg, 70, 378)
    svg.quelle("Quelle: Ist 2019–2024 Jahresabschlüsse (T15 L1), 2025 vorläufig HH2027_T1 S. 120; Plan 2026–2030 HH2027_T1 S. 120 (Z. 22).")
    speichere("B_gesamtlage", "B-01", {"jahresergebnis_mio": [dict(jahr=int(a), wert=round(b, 2), art=c, beleg=d)
                                                              for a, b, c, d in reihe],
                                       "fehlbetrag_2027_2030_mio": round(summe, 1)}, svg)
    return ep


def b02(con, ep):
    ruecklage = zahl(con, DOK, 92, r"voraussichtlicher Stand 31\.12\.2026: ([\d.]+,\d) TEUR") / 1000
    hoffnung = zahl(con, DOK, 92, r"Ergebnisverbesserung von ca\. ([\d,]+) Mio\. EUR")
    defizit = -ep[2027][0]
    luecke, luecke_h = defizit - ruecklage, defizit - ruecklage - hoffnung
    pruefe("B-02 Lücke wie T9 A1 (15,4)", round(luecke, 1) == 15.4, luecke)
    svg = Svg("Die Rücklage deckt das Defizit 2027 nur gut zur Hälfte",
              "Defizit 2027 gegen ordentliche Rücklage, erhoffte Verbesserung 2026 und verbleibende Lücke, Mio. EUR.",
              760, 300)
    links, rechts, sk = 230, 720, 490 / 40
    for t in range(0, 41, 10):
        svg.linie(links + t * sk, 55, links + t * sk, 225, GRID)
        svg.text(links + t * sk, 240, de(t, 0), 11, MUTED, "middle")
    svg.text(rechts, 255, "Mio. EUR", 11, MUTED, "end")
    svg.text(links - 10, 92, "Defizit 2027 (Plan)", 12.5, INK, "end", 600)
    svg.rect(links, 72, defizit * sk, 30, ORANGE)
    svg.text(links + defizit * sk + 6, 92, de(defizit), 12, INK)
    svg.text(links - 10, 160, "Deckung", 12.5, INK, "end", 600)
    x = links
    svg.rect(x, 140, ruecklage * sk, 30, BLAU)
    svg.text(x + ruecklage * sk / 2, 160, f"Rücklage {de(ruecklage)}", 11.5, "#ffffff", "middle", 600)
    x += ruecklage * sk + 2
    svg.rect(x, 140, hoffnung * sk, 30, BLAU_H, BLAU, "4 3")
    svg.text(x + hoffnung * sk / 2, 160, f"erhofft 2026: {de(hoffnung)}", 11, INK, "middle")
    x += hoffnung * sk + 2
    svg.rect(x, 140, luecke_h * sk, 30, "#ffffff", ORANGE, "4 3")
    svg.text(x + luecke_h * sk + 6, 160, f"Lücke {de(luecke_h)}", 12, ORANGE, w=600)
    svg.text(links, 205, f"Ohne die erhoffte Verbesserung 2026 fehlen {de(luecke)} Mio. EUR.", 12, INK)
    svg.quelle("Quelle: HH2027_T1 S. 120 (Defizit), S. 92 (Rücklage 31.12.2026, erhoffte Verbesserung ca. 10 Mio.); Lücke [R].")
    speichere("B_gesamtlage", "B-02", {"defizit_2027_mio": round(defizit, 1), "ruecklage_31_12_2026_mio": round(ruecklage, 1),
                                       "verbesserung_2026_erwartet_mio": hoffnung, "luecke_mio": round(luecke, 1),
                                       "luecke_mit_verbesserung_mio": round(luecke_h, 1),
                                       "belege": {"defizit": f"{DOK} S. 120", "ruecklage": f"{DOK} S. 92",
                                                  "verbesserung": f"{DOK} S. 92"}}, svg)


def b03():
    ek = json.loads((T10 / "t10_atlas.json").read_text(encoding="utf-8"))["eigenkapital"]
    werte = next(s for s in ek["serien"] if s["name"].startswith("Eigenkapital"))["werte"]
    pruefe("B-03 EK 2030 wie T10 V4 (−43,5)", any(w["jahr"] == 2030 and w["wert"] == -43.5 for w in werte))
    svg = Svg("Das Eigenkapital ist nach Plan 2030 aufgebraucht: Überschuldung",
              "Eigenkapital zum 31.12., 2021–2025 Ist, 2026–2030 fortgeschrieben mit den geplanten Jahresergebnissen, Mio. EUR.")
    saeulen(svg, [(str(w["jahr"]), w["wert"], "Ist" if w["art"] == "Ist" else "Plan") for w in werte],
            vmin=-60, vmax=180, schritt=40)
    legende_ist_plan(svg, 70, 378, "Ist laut Bilanz bzw. vorläufig", "fortgeschrieben mit Planergebnissen [R]")
    svg.quelle("Quelle: T10 V4 (analysen/verbindlichkeiten_ruecklagen/out/t10_atlas.json): Ist HH2027_T1 S. 22; ab 2026 [R] aus S. 22, 92, 120.")
    speichere("B_gesamtlage", "B-03", {"eigenkapital_mio": werte, "quelle": "analysen/verbindlichkeiten_ruecklagen/out/t10_atlas.json"}, svg)


def b04(con):
    ist = a5("finanzmittelbestand_ist")
    fp = gesamt(con, "Finanzplan", 30)
    einz = gesamt(con, "Finanzplan", 8)
    grenze = {j: -einz[j][0] / 5 for j in range(2027, 2031)}
    pruefe("B-04 Abstand 2030 wie T9 A2 (9,6)", round(fp[2030][0] - grenze[2030], 1) == 9.6, fp[2030][0] - grenze[2030])
    reihe = [(str(j), ist[j], "Ist") for j in range(2021, 2026)] + [(str(j), fp[j][0], "Plan") for j in range(2026, 2031)]
    svg = Svg("Ab 2028 bezahlt der Kreis laufende Ausgaben mit Kassenkrediten",
              "Finanzmittelbestand zum Jahresende 2021–2025 Ist, 2026–2030 Plan, und Genehmigungsgrenze § 110 Abs. 3 KVG LSA, Mio. EUR.")
    y = saeulen(svg, reihe, vmin=-100, vmax=120, schritt=20)
    links, rechts = 70, 740
    breite = (rechts - links) / len(reihe)
    pts = [(links + (j - 2021) * breite + breite / 2, y(grenze[j])) for j in range(2027, 2031)]
    svg.add('<polyline points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) +
            f'" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>')
    svg.text(pts[0][0] - 6, pts[0][1] + 4, "Grenze § 110 Abs. 3 [R]", 11.5, INK, "end")
    legende_ist_plan(svg, 70, 378)
    svg.quelle("Quelle: Ist T9 A5 (Jahresabschlüsse 2021–2024, HH2027_T1 S. 122); Plan HH2027_T1 S. 122 (Z. 30);",
               "Grenze = ein Fünftel der laufenden Einzahlungen (S. 121, Z. 8) [R], wie T9 A2.")
    # Kassenkredit und Zins je Jahr 2026–2032 aus der Saldoanalyse T19 [M] (Zins 3 % auf den ganzen Kassenkredit, Größenordnung)
    # Realszenario nach Methode B0 (Entscheidung 24.12.2026): t19_abschluss_d.json realszenario_b0_jahre; Wachstum 3,5 % mit allen
    # Maßnahmen und gestufter Kreisumlage ab 2028: t19_zielpfad.json eine_zaehlweise (dieselbe Rechnung wie Teil 1, Abschnitt 1.2)
    out_ = ROOT / "analysen" / "szenarien" / "out"
    saldo = json.loads((out_ / "t19_saldo_lfd.json").read_text(encoding="utf-8"))["modell"]
    b0j = json.loads((out_ / "t19_abschluss_d.json").read_text(encoding="utf-8"))["realszenario_b0_jahre"]["jahre"]
    z35 = json.loads((out_ / "t19_zielpfad.json").read_text(encoding="utf-8"))["eine_zaehlweise"]["beginn"]["2028"]["bei_3_5"]
    roh = {"plan": {j: v for j, v in saldo["Plan (HH 2027)"]["kassenkredit"].items()},
           "korrigiert": {j: b0j[j]["kk_jahresende"] if j in b0j else 0.0 for j in saldo["Plan (HH 2027)"]["kassenkredit"]},
           "daempfung": {j: z35["kassenkredit_jahresende"].get(j, 0.0) for j in saldo["Plan (HH 2027)"]["kassenkredit"]}}
    kk = {k: {j: round(v, 1) for j, v in r.items()} for k, r in roh.items()}
    zins = {k: {j: round(0.03 * v, 1) for j, v in r.items()} for k, r in roh.items()}
    zins_summe = {k: round(sum(0.03 * v for v in r.values()), 1) for k, r in roh.items()}
    pruefe("B-04 Kassenkredit 2032 Realszenario B0 (289,3)", kk["korrigiert"]["2032"] == 289.3, kk["korrigiert"]["2032"])
    pruefe("B-04 Kassenkredit Plan 2028 = −Finanzmittelbestand", round(-fp[2028][0], 1) == kk["plan"]["2028"], (fp[2028][0], kk["plan"]["2028"]))
    pruefe("B-04 korrigiert erst 2030 über Grenze § 110 Abs. 3", kk["korrigiert"]["2029"] < -grenze[2029] and kk["korrigiert"]["2030"] > -grenze[2030],
           (kk["korrigiert"]["2029"], grenze[2029], kk["korrigiert"]["2030"], grenze[2030]))
    speichere("B_gesamtlage", "B-04", {"finanzmittelbestand_mio": [dict(jahr=int(a), wert=round(b, 1), art=c) for a, b, c in reihe],
                                       "kassenkredit_ende_jahr_mio": kk, "zins_3_prozent_mio": zins, "zins_summe_2026_2032_mio": zins_summe,
                                       "kassenkredit_herkunft": "Plan: t19_saldo_lfd.json; korrigiert = Realszenario nach B0: t19_abschluss_d.json "
                                                               "realszenario_b0_jahre; daempfung = 3,5 % ab 2028: t19_zielpfad.json eine_zaehlweise [M]",
                                       "grenze_110_mio": {str(j): round(v, 1) for j, v in grenze.items()},
                                       "abstand_2030_mio": round(fp[2030][0] - grenze[2030], 1),
                                       "belege": {"ist": "analysen/hauptbefunde/out/a5_reihen.csv", "plan": f"{DOK} S. 122",
                                                  "einzahlungen": f"{DOK} S. 121"}}, svg)


def b05(con, ep):
    """Zeitleiste: Erwartung der Kommunalaufsicht, Zusage der Verwaltung, Auslöser im Plan."""
    ereignisse = [
        (2026, "LVwA: Pflicht zum Konzept schon für 2026", "LVwA_GEN_HH2026 S. 3–4", ORANGE),
        (2027, "LVwA erwartet Konzept mit Beschluss HH 2027", "LVwA_GEN_HH2026 S. 4", ORANGE),
        (2027, "Defizit 35,0 > Rücklage 19,7: Ausgleich verfehlt", f"{DOK} S. 92, 120", INK),
        (2028, "Verwaltung: Konzept erst mit HH 2028", "Antwort KV 07.12.2026", GRAU),
        (2030, "Eigenkapital aufgebraucht, Grenze § 110 knapp", "T10 V4, T9 A2", INK),
    ]
    svg = Svg("Die Aufsicht erwartet das Konzept ein Jahr früher, als die Verwaltung es liefern will",
              "Zeitleiste 2026–2030: Erwartung der Kommunalaufsicht, Zusage der Verwaltung und Auslöser im Plan.",
              760, 330)
    x0, y0, dy = 70, 70, 44
    svg.linie(x0 + 52, y0 - 6, x0 + 52, y0 + dy * (len(ereignisse) - 1) + 6, GRID, 2)
    vorher = None
    for i, (j, txt, beleg, farbe) in enumerate(ereignisse):
        yy = y0 + i * dy
        if j != vorher:
            svg.text(x0, yy + 5, str(j), 13, INK, "start", 600)
        vorher = j
        svg.add(f'<circle cx="{x0 + 52}" cy="{yy}" r="7" fill="{farbe}" stroke="#ffffff" stroke-width="2"/>')
        svg.text(x0 + 72, yy + 1, txt, 12.5, ORANGE if farbe == ORANGE else INK, "start", 600 if farbe != GRAU else None)
        svg.text(x0 + 72, yy + 16, beleg, 10.5, MUTED)
    svg.quelle("Orange = Erwartung der Kommunalaufsicht · schwarz = Auslöser nach Plan · grau = Zusage der Verwaltung.",
               "Quelle: Genehmigung HH 2026 (LVwA_GEN_HH2026), HH2027_T1, Antwort Amt für Finanzwesen 07.12.2026; T9 A1/A2, T10 V4.")
    speichere("B_gesamtlage", "B-05", {"ereignisse": [dict(jahr=j, text=t, beleg=b) for j, t, b, _ in ereignisse],
                                       "fehlbetraege_2027_2030_mio": round(-sum(ep[j][0] for j in range(2027, 2031)), 1),
                                       "beleg_fehlbetraege": f"{DOK} S. 120"}, svg)


def b06():
    l1 = lies_csv(T15 / "l1_jahresergebnis.csv")
    diffs = [float(z["ergebnis"]) - float(z["plan"]) for z in l1]
    mittel = sum(diffs) / len(diffs)
    pruefe("B-06 Mittel wie T15 (11,7)", round(mittel, 1) == 11.7, mittel)
    svg = Svg("Sieben Jahre in Folge schloss der Kreis besser ab als geplant, im Mittel um 11,7 Mio. EUR",
              "Jahresergebnis 2019–2025: Plan (mit Nachtrag) und Ist, Mio. EUR; Pfeil = Abstand.")
    links, rechts, oben, unten = 70, 740, 60, 330
    vmin, vmax = -20, 30
    y = lambda v: oben + (vmax - v) / (vmax - vmin) * (unten - oben)
    for t in range(vmin, vmax + 1, 10):
        svg.linie(links, y(t), rechts, y(t), GRID if t else MUTED)
        svg.text(links - 8, y(t) + 4, de(t, 0), 11, MUTED, "end")
    svg.text(links - 8, oben - 12, "Mio. EUR", 11, MUTED, "end")
    br = (rechts - links) / len(l1)
    for i, z in enumerate(l1):
        x = links + i * br + br / 2
        p, e = float(z["plan"]), float(z["ergebnis"])
        svg.linie(x, y(p), x, y(e), BLAU, 3)
        svg.add(f'<circle cx="{x:.1f}" cy="{y(p):.1f}" r="6" fill="#ffffff" stroke="{GRAU}" stroke-width="2.5"/>')
        svg.add(f'<circle cx="{x:.1f}" cy="{y(e):.1f}" r="6" fill="{BLAU}" stroke="#ffffff" stroke-width="2"/>')
        svg.text(x + 10, (y(p) + y(e)) / 2 + 4, de(e - p, 1, True), 11, BLAU, w=600)
        svg.text(x, unten + 18, z["jahr"], 11.5, INK, "middle")
    svg.add(f'<circle cx="76" cy="374" r="6" fill="#ffffff" stroke="{GRAU}" stroke-width="2.5"/>')
    svg.text(88, 378, "Plan (Satzung bzw. Nachtrag)", 11.5, INK)
    svg.add(f'<circle cx="296" cy="374" r="6" fill="{BLAU}"/>')
    svg.text(308, 378, "Ist (Jahresabschluss; 2025 vorläufig)", 11.5, INK)
    svg.quelle("Quelle: T15 L1 (analysen/langfristlinien/out/l1_jahresergebnis.csv): Jahresabschlüsse 2019–2024, HH2027_T1 S. 120 (2025).")
    speichere("B_gesamtlage", "B-06", {"plan_ist_mio": [dict(jahr=int(z["jahr"]), plan=float(z["plan"]),
                                                             ist=float(z["ergebnis"]), beleg=f"{z['dokument_id']} S. {z['seite']}")
                                                        for z in l1], "mittel_abstand_mio": round(mittel, 1)}, svg)


def b07():
    w = {q: a5("jahresergebnis_wandernd", q) for q in ["HH 2024", "HH 2025", "HH 2026", "HH 2027"]}
    pruefe("B-07 Erwartung 2027 laut HH 2026", round(w["HH 2026"][2027], 1) == -39.7)
    belege = {"HH 2024": "REG_2024_Beschluss_HH_Plan_Kurzfassung S. 116", "HH 2025": "REG_2025_Beschluss_HH_Plan_Teil_I S. 122",
              "HH 2026": "HH2026_T1 S. 128", "HH 2027": "HH2027_T1 S. 120"}
    reihe = [(q.replace("HH ", "Plan "), w[q][2027], "Plan") for q in w]
    svg = Svg("Dasselbe Jahr 2027 erwarteten vier Pläne mit 16 bis 40 Mio. EUR Defizit",
              "Jahresergebnis 2027 in den Plänen 2024 bis 2027, Mio. EUR.", 760, 380)
    saeulen(svg, reihe, oben=60, unten=290, links=120, rechts=640, vmin=-50, vmax=0, schritt=10)
    svg.quelle("Quelle: T9 A5 Abschnitt 3 (analysen/hauptbefunde/out/a5_reihen.csv): HH 2024 KF S. 116, HH 2025 T1 S. 122,",
               "HH2026_T1 S. 128, HH2027_T1 S. 120.")
    speichere("B_gesamtlage", "B-07", {"erwartung_2027_mio": {q: round(w[q][2027], 1) for q in w},
                                       "erwartung_2028_mio": {q: round(w[q][2028], 1) for q in w if 2028 in w[q]},
                                       "belege": belege}, svg)


def b08():
    l7 = [z for z in lies_csv(T15 / "l7_nachtraege.csv") if z["ebene"] == "gesamt"]
    svg = Svg("Nach jedem Nachtrag schloss das Jahr 14 bis 17 Mio. EUR besser ab als der Nachtrag",
              "Ordentliches Ergebnis gesamt in den Nachtragsjahren 2020, 2025 und 2026: Satzung, Nachtrag, Ist, Mio. EUR.")
    links, rechts, oben, unten = 70, 740, 60, 320
    vmin, vmax = -40, 30
    y = lambda v: oben + (vmax - v) / (vmax - vmin) * (unten - oben)
    for t in range(vmin, vmax + 1, 10):
        svg.linie(links, y(t), rechts, y(t), GRID if t else MUTED)
        svg.text(links - 8, y(t) + 4, de(t, 0), 11, MUTED, "end")
    svg.text(links - 8, oben - 12, "Mio. EUR", 11, MUTED, "end")
    gb = (rechts - links) / len(l7)
    for i, z in enumerate(l7):
        for k, (feld, lab) in enumerate([("satzung", "Satzung"), ("nach_nachtrag", "Nachtrag"), ("ist", "Ist")]):
            if not z[feld]:
                svg.text(links + i * gb + 30 + k * 62 + 25, y(0) - 6, "offen", 11, MUTED, "middle")
                svg.text(links + i * gb + 30 + k * 62 + 25, unten + 16, lab, 11, MUTED, "middle")
                continue
            v = float(z[feld])
            x = links + i * gb + 30 + k * 62
            top, h = (y(v), y(0) - y(v)) if v >= 0 else (y(0), y(v) - y(0))
            col = BLAU if v >= 0 else ORANGE
            if feld == "ist":
                svg.rect(x, top, 50, h, col)
            else:
                svg.rect(x, top, 50, h, BLAU_H if v >= 0 else ORANGE_H, col, None if feld == "satzung" else "4 3")
            svg.text(x + 25, top - 5 if v >= 0 else top + h + 14, de(v), 11, INK, "middle")
            svg.text(x + 25, unten + 16, lab, 11, MUTED, "middle")
        svg.text(links + i * gb + gb / 2, unten + 36, z["jahr_oder_th"], 13, INK, "middle", 600)
    svg.quelle("Quelle: T15 L7a (analysen/langfristlinien/out/l7_nachtraege.csv): HH2020_NT1 S. 66, JA 2020/21 S. 55;",
               "HH2025_T1 S. 122, HH2025_NT1 S. 18, HH2027_T1 S. 120 (vorläufig); HH2026_T1 S. 128, HH2026_NT1 S. 21.")
    speichere("B_gesamtlage", "B-08", {"nachtraege_mio": l7, "quelle": "analysen/langfristlinien/out/l7_nachtraege.csv"}, svg)


def b09():
    weit = [z for z in lies_csv(T9 / "ansaetze_vs_ist.csv", ",")
            if z["richtung"] == "ungünstiger" and z["produkt_nr"] != "61111"]
    pi = {(int(z["jahr"]), z["produkt_nr"]): z for z in lies_csv(T9 / "plan_ist_produkte.csv", ",")}

    def lage(p, j):
        z = pi.get((j, p))
        if not z or z["relevant"] != "True":
            return 0
        return 1 if float(z["abweichung"]) > 0 else -1

    gruppen = {"beide": [], "eins": [], "rest": []}
    for z in weit:
        l = [lage(z["produkt_nr"], j) for j in (2024, 2025)]
        g = "rest" if -1 in l else ("beide" if l == [1, 1] else ("eins" if 1 in l else "rest"))
        gruppen[g].append(z)
    summe = {g: sum(float(z["abstand_2027"]) for z in v) / 1e6 for g, v in gruppen.items()}
    pruefe("B-09 26 Produkte, 41,7", len(weit) == 26 and round(sum(summe.values()), 1) == -41.7, (len(weit), summe))
    pruefe("B-09 Gruppe beide 13 / 17,8", len(gruppen["beide"]) == 13 and round(summe["beide"], 1) == -17.8, summe)
    pruefe("B-09 Gruppe eins 7 / 12,4", len(gruppen["eins"]) == 7 and round(summe["eins"], 1) == -12.4, summe)
    svg = Svg("17,8 der 41,7 Mio. EUR Mehransatz liegen bei Produkten mit zwei guten Jahren",
              "26 Produkte mit Ansatz 2027 weit über dem Ist 2025, gruppiert nach Plan-Ist 2024 und 2025, Mio. EUR.",
              760, 300)
    links, sk = 60, 640 / 42
    x = links
    farben = {"beide": BLAU, "eins": BLAU_H, "rest": ORANGE_H}
    texte = {"beide": "2024 und 2025 besser als Plan", "eins": "in einem Jahr besser",
             "rest": "mind. ein Jahr schlechter"}
    for i, g in enumerate(["beide", "eins", "rest"]):
        w = -summe[g] * sk
        svg.rect(x, 80, w - 2, 44, farben[g], None if g == "beide" else (BLAU if g == "eins" else ORANGE))
        svg.text(x + w / 2, 108, de(-summe[g]), 14, "#ffffff" if g == "beide" else INK, "middle", 600)
        svg.text(x + 2, 150, texte[g], 12, INK)
        svg.text(x + 2, 166, f"{len(gruppen[g])} Produkte", 12, MUTED)
        x += w
    svg.text(links, 64, f"Ansatz 2027 über Ist 2025, 26 Produkte, zusammen {de(-sum(summe.values()))} Mio. EUR", 12.5, INK, w=600)
    svg.quelle("Quelle: T9 A3 (analysen/hauptbefunde/out/ansaetze_vs_ist.csv, plan_ist_produkte.csv), Ergebnis Z. 25;",
               "Ansatz HH2027_T1, Ist 2025 HH2027_T1, Plan-Ist 2024/2025 HH2025_T1/HH2026_T1/HH2027_T1 [R]. Ohne 61111.")
    speichere("B_gesamtlage", "B-09", {"gruppen": {g: {"anzahl": len(v), "abstand_2027_mio": round(summe[g], 1),
                                                       "produkte": [z["produkt_nr"] for z in v]} for g, v in gruppen.items()},
                                       "quelle": "analysen/hauptbefunde/out/ansaetze_vs_ist.csv"}, svg)


FC_KLASSE = {"trifft zu": "trifft zu", "Planjahr getroffen": "trifft zu",
             "trifft nicht zu": "trifft nicht zu", "zu niedrig": "trifft nicht zu", "nicht umgesetzt": "trifft nicht zu",
             "Plan zu hoch": "trifft nicht zu",
             "teilweise": "teilweise", "Richtung ja, Höhe nein": "teilweise", "nur teilweise übernommen": "teilweise",
             "Anlass im Jahr ja, Ergebnis nein": "teilweise", "nur bei Jugend in richtiger Richtung": "teilweise",
             "plausibel, offen": "offen", "plausibel, Risiko steigt": "offen", "offen, nachfragen": "offen"}


def b10():
    text = (ROOT / "analysen" / "langfristlinien" / "BERICHT.md").read_text(encoding="utf-8")
    block = text.split("## Faktencheck: Aussagen der Verwaltung gegen die Zahlen")[1].split("\n## ")[0]
    zeilen = [z for z in block.splitlines() if z.startswith("| ") and not z.startswith("| Aussage")]
    faelle = []
    for z in zeilen:
        teile = [t.strip() for t in z.strip("|").split("|")]
        k = FC_KLASSE.get(teile[2])
        pruefe("B-10 Klasse bekannt", k, teile[2])
        faelle.append(dict(aussage=teile[0], zahlen=teile[1], ergebnis=teile[2], klasse=k))
    n = {k: sum(1 for f in faelle if f["klasse"] == k) for k in ["trifft zu", "teilweise", "trifft nicht zu", "offen"]}
    pruefe("B-10 19 Aussagen", len(faelle) == 19, len(faelle))
    svg = Svg(f"Von {len(faelle)} Aussagen der Vorberichte 2020–2027 trafen {n['trifft zu']} zu, {n['trifft nicht zu']} nicht",
              "Faktencheck T15: Aussagen der Verwaltung gegen spätere Zahlen, Anzahl je Ergebnis.", 760, 280)
    links, sk = 210, 50
    farbe = {"trifft zu": BLAU, "teilweise": BLAU_H, "trifft nicht zu": ORANGE, "offen": GRAU_H}
    for i, (k, v) in enumerate(n.items()):
        yy = 60 + i * 42
        svg.text(links - 10, yy + 21, k, 12.5, INK, "end", 600)
        svg.rect(links, yy + 4, v * sk, 26, farbe[k], GRID if k == "offen" else None)
        svg.text(links + v * sk + 8, yy + 22, str(v), 13, INK, w=600)
    svg.quelle("Quelle: T15 Faktencheck (analysen/langfristlinien/BERICHT.md), Belege BELEGE.md; Gruppierung der Ergebnisse [E] T20.AB.")
    speichere("B_gesamtlage", "B-10", {"anzahl": n, "faelle": faelle, "quelle": "analysen/langfristlinien/BERICHT.md"}, svg)


def b11():
    text = (T15 / "TABELLEN.md").read_text(encoding="utf-8")
    block = text.split("## L6 Stellenplan")[1].split("\n## ")[0]
    reihe = []
    for z in block.splitlines():
        m = re.match(r"\| (\d{4}) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| (.*) \|", z)
        if m:
            f = lambda s: float(s.replace(",", "."))
            reihe.append(dict(jahr=int(m.group(1)), dauerstellen=f(m.group(2)), besetzt=f(m.group(3)),
                              befristet=f(m.group(4)), beleg=m.group(5)))
    r = {x["jahr"]: x for x in reihe}
    zuwachs = r[2027]["dauerstellen"] - r[2021]["dauerstellen"]
    pruefe("B-11 Zuwachs Dauerstellen 2021–2027 (115,5)", abs(zuwachs - 115.5) < 0.05, zuwachs)
    jahre = list(range(2020, 2028))
    svg = Svg("Angekündigt waren Abbau und Untersuchung, gewachsen sind die Stellen um 115 VZÄ",
              "Dauerstellen und befristete haushaltsfinanzierte Stellen 2020–2027 (VZÄ) mit Ankündigungen der Vorberichte.",
              760, 420)
    links, rechts, oben, unten = 70, 740, 90, 320
    vmin, vmax = 850, 1050
    y = lambda v: oben + (vmax - v) / (vmax - vmin) * (unten - oben)
    for t in range(vmin, vmax + 1, 50):
        svg.linie(links, y(t), rechts, y(t), GRID)
        svg.text(links - 8, y(t) + 4, de(t, 0), 11, MUTED, "end")
    svg.text(links - 8, oben - 12, "Dauerstellen (VZÄ)", 11, MUTED, "start")
    br = (rechts - links) / len(jahre)
    xs = {j: links + i * br + br / 2 for i, j in enumerate(jahre)}
    svg.add('<polyline points="' + " ".join(f"{xs[j]:.1f},{y(r[j]['dauerstellen']):.1f}" for j in jahre) +
            f'" fill="none" stroke="{ORANGE}" stroke-width="2.5"/>')
    for j in jahre:
        svg.add(f'<circle cx="{xs[j]:.1f}" cy="{y(r[j]["dauerstellen"]):.1f}" r="4.5" fill="{ORANGE}" stroke="#fff" stroke-width="1.5"/>')
        svg.text(xs[j], unten + 18, str(j), 11.5, INK, "middle")
        svg.text(xs[j], unten + 36, f"befr. {de(r[j]['befristet'])}", 10.5, MUTED, "middle")
    for j in (2021, 2027):
        svg.text(xs[j], y(r[j]["dauerstellen"]) - 10, de(r[j]["dauerstellen"]), 11.5, INK, "middle", 600)
    for j, txt in [(2020, "2020: Personalaufwand „rückläufig“"), (2023, "2023: Abbau befristeter Stellen"),
                   (2025, "2025–27: Organisationsuntersuchung")]:
        ty = 66 if j == 2023 else 50
        svg.linie(xs[j], ty + 4, xs[j], unten, GRAU, 1, "3 3")
        svg.text(xs[j] + 4, ty, txt, 11, INK, "start", 600)
    svg.quelle("Quelle: T15 L6 (Stellen aus T4; HH2025_T1 S. 33/35, HH2026_T1 S. 34/36, HH2027_T1 S. 38/40); Ankündigungen HH2020_HP S. 65,",
               "HH2023_HP S. 35, HH2026_T1 S. 43, HH2027_T1 S. 93 (T15 BELEGE.md). befr. = befristet haushaltsfinanziert (VZÄ).")
    speichere("B_gesamtlage", "B-11", {"stellen": reihe, "quelle": "analysen/langfristlinien/out/TABELLEN.md (L6)"}, svg)


def main():
    con = db()
    a00(con, a01(con))
    ep = b01(con)
    b02(con, ep)
    b03()
    b04(con)
    b05(con, ep)
    b06()
    b07()
    b08()
    b09()
    b10()
    b11()
    b00()
    if FEHLER:
        print("Gegenproben gescheitert:\n  " + "\n  ".join(FEHLER))
        sys.exit(1)
    print("T20.AB: Daten und Grafiken A-00, A-01, B-00, B-01 … B-11 erzeugt, alle Gegenproben bestanden.")


if __name__ == "__main__":
    main()
