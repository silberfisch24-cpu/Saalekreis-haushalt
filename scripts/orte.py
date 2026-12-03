"""Geografie (E-010): Gemeinde/Ort je Maßnahme (Anlagenzeile) und Standort je Produkt.

Regeln (Fakt, keine Einstufung):
- Gemeinden = die 20 Gemeinden der Anl. 3 Anh. 2 BV (Tabelle gemeinde_wert).
- Ortsteile aus data/orte/ortsteile.csv (Quelle je Eintrag); ein Ortsname, der in mehreren Gemeinden vorkommt,
  bleibt „Ort offen“ (mehrdeutig).
- Mehrdeutiger Ortsname: aufgelöst nur, wenn in derselben Anlagenzeile (Kopf/Bezeichnung) genau eine der möglichen
  Gemeinden anderweitig eindeutig genannt ist (Nachbarorte im Straßenzug); Hinweis nennt die Herleitung.
- Abweichende Schreibweise im Druck (ALIAS) wird dem Verzeichnisnamen zugeordnet, Hinweis nennt die Druckform.
- Gesucht wird in Objektüberschrift (kontext) und Bezeichnung (Rang 1), danach in der Bemerkung (Rang 2).
  Weitere Ortsnamen ohne Eintrag im Verzeichnis werden in Kreisstraßen-Köpfen („K 2139 … Zwintschöna - Kleinkugel“)
  als „Ort offen“ erfasst, damit sie sichtbar bleiben.
- Produktstandort (Rang 3): Produktbezeichnung und Objektzeilen der Anlagen 2–4 (ohne Bemerkung, ohne Anl. 1)
  nennen genau eine Gemeinde – typisch für Schulen, Museen, Hallen. Mehrere Gemeinden → kein Standort.
- Ohne Ortsangabe: „kreisweit“ (Sicht v_wert_gemeinde).
"""
import csv, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORTSTEILE = ROOT / "data" / "orte" / "ortsteile.csv"

# Textstellen, in denen ein Gemeindename nicht den Ort der Maßnahme bezeichnet
AUSSCHLUSS = [
    r"Halle-Saalekreis", r"Landkreis(es)? Saalekreis", r"Leader-AG[^\n]*", r"LEADER-Management[^\n]*",
    r"Montanregion[^\n]*", r"Unteres Saaletal-Petersberg", r"Saale-Unstrut-Triasland", r"Stadt Halle",
    r"LK-Grenze[^-]*", r"KG MSH", r"Kreisgrenze MSH", r"Grenze MSH[^)]*\)?",
]
ADJ = {"Merseburger": "Merseburg", "Querfurter": "Querfurt", "Loderslebener": "Lodersleben"}  # Adjektiv → Ort
ALIAS = {"Möhstinsdorf": "Mösthinsdorf",  # Druckform → Ortsteilverzeichnis (HH2027_T1 S. 110, K 2065)
         "Zachswitzsch": "Zaschwitz"}   # HH2027_T1 S. 110, K 2127; Zuordnung auf Weisung Christian 03.12.2026
STRASSENKOPF = re.compile(r"\bK ?\d{4}\b")
KEIN_ORT = set("""Allee Alleebaumpflanzung Ausbau Bach Brücke Deckensanierung Dammsicherung Decke Erneuerung FS OD BW BA
Fahrbahn Fahrbahndecke Flutgraben Grenze Hocheinbau Kreisel Kreisgrenze Kreuzungsvereinbarung LK LSBB Planung Radweg
Richtung Riede Sanierung Straßenbegleitgrün Teilinstandsetzung Unterhaltung Verbreiterung Wartung Werk Ende Engstelle
Ortsausgang Friedhof Freibad Gemarkungsgrenze Strecke Anteil Zuwendungen Zuschuss Grund Boden Infrastrukturvermögens
Immaterielles Vermögen Zufahrt Knotenumbau Neubau Ersatzneubau Pumpwerk Lückenbepflanzung Stück Abwasserbetrieb
Pflege Entwicklungspflege Erhaltungspflege Unterhaltungspflege Ausgleichspflanzung Kanal Bau Stationäre DOW BAB VE
Gesamtkosten Leistungsvertrag Straßenmeisterei Vermögen Jährl Touristische Wegweisung Hinweisschilder
Str Beseitigung Echo Kanalbau Luppe Auegraben Baumschulden Höhe Nähe Unfallschwerpunkt Schwarzeiche""".split())
STRASSENNAME = re.compile(r"\s*(Str\b|Straße|Weg\b|Allee|Ring\b|Platz)")
KEIN_ORT_ENDUNG = re.compile(r"(straße|weg|graben|platz)$")


def _norm(t):
    t = t or ""
    for rx in AUSSCHLUSS:
        t = re.sub(rx, " ", t)
    return t


def verzeichnis(con):
    gem = [g for g, in con.execute("SELECT gemeinde FROM gemeinde ORDER BY length(gemeinde) DESC")]
    ot = {}
    for ort, g in con.execute("SELECT ort, gemeinde FROM ortsteil"):
        ot.setdefault(ort, set()).add(g)
    return gem, ot


def finde(text, gem, ot, strasse=False):
    """Liefert [(ort, gemeinde|None, art, hinweis)] für einen Text."""
    t = _norm(text)
    out, belegt = [], []
    for g in gem:  # Gemeindenamen (längste zuerst, z. B. „Nemsdorf-Göhrendorf“ vor Teilwörtern)
        for m in re.finditer(rf"(?<![\wäöüß-]){re.escape(g)}(?![\wäöüß])", t):
            out.append((g, g, "Gemeinde genannt", None)); belegt.append(m.span())
    for adj, o in ADJ.items():
        for m in re.finditer(rf"\b{adj}\b", t):
            belegt.append(m.span())
            if STRASSENNAME.match(t, m.end()):
                continue  # „Merseburger Str.“ in Leuna: Straßenname, kein Ort der Maßnahme
            if o in gem:
                out.append((adj, o, "Gemeinde genannt", "Adjektiv"))
            elif len(ot.get(o, ())) == 1:
                out.append((adj, next(iter(ot[o])), "Ortsteil genannt", f"Adjektiv zu {o}"))
    for druck, o in ALIAS.items():
        for m in re.finditer(rf"(?<![\wäöüß-]){druck}(?![\wäöüß-])", t):
            if len(ot.get(o, ())) == 1:
                out.append((o, next(iter(ot[o])), "Ortsteil genannt", f"Druckform „{druck}“"))
                belegt.append(m.span())
    for ort, gs in ot.items():
        for m in re.finditer(rf"(?<![\wäöüß-]){re.escape(ort)}(?![\wäöüß-])", t):
            if any(a <= m.start() < b for a, b in belegt):
                continue
            if len(gs) == 1:
                out.append((ort, next(iter(gs)), "Ortsteil genannt", None))
            else:
                out.append((ort, None, "Ort offen", "mehrdeutig: " + "/".join(sorted(gs))))
            belegt.append(m.span())
    if strasse and STRASSENKOPF.search(t):
        # übrige Ortsnamen im Kopf einer Kreisstraßen-Maßnahme sichtbar machen (Gemeinde offen)
        for m in re.finditer(r"(?<![\wäöüß-])([A-ZÄÖÜ][a-zäöüß]+(?:-[A-ZÄÖÜ][a-zäöüß]+)?)(?![\wäöüß])", t):
            w = m.group(1)
            if w in KEIN_ORT or KEIN_ORT_ENDUNG.search(w) or any(a <= m.start() < b for a, b in belegt) or w in gem or w in ot:
                continue
            out.append((w, None, "Ort offen", "nicht im Ortsteilverzeichnis"))
    seen, res = set(), []
    for x in out:
        if (x[0], x[1]) not in seen:
            seen.add((x[0], x[1])); res.append(x)
    return res


def load_orte(con):
    con.execute("""INSERT INTO gemeinde (gemeinde, dokument_id, seite)
                   SELECT gemeinde, MIN(dokument_id), MIN(seite) FROM gemeinde_wert GROUP BY gemeinde""")
    if ORTSTEILE.exists():
        with open(ORTSTEILE, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                # nur Gemeinden, die im Planjahr belegt sind (HH 2025: kein Gemeindeverzeichnis aus Anl. 3 Anh. 2)
                con.execute("""INSERT OR IGNORE INTO ortsteil SELECT ?,?,?,? WHERE EXISTS
                               (SELECT 1 FROM gemeinde WHERE gemeinde = ?)""",
                            (r["ort"], r["gemeinde"], r.get("ortschaft") or None, r["quelle"], r["gemeinde"]))
    gem, ot = verzeichnis(con)
    ins = lambda *a: con.execute("INSERT INTO ort_zuordnung VALUES (?,?,?,?,?,?,?,?,?,?)", a)
    zeilen = con.execute("""SELECT zeile_id, anlage, seite, dokument_id, kontext, bezeichnung, bemerkung, produkt_nr
                            FROM anlage_zeile WHERE anlage IN ('Anl1_Zuschuesse','Anl2_Erhaltung','Anl3_Investitionen',
                            'Anl4_BeweglichesAV')""").fetchall()
    standort = {}
    for zid, anl, seite, dok, kon, bez, bem, pr in zeilen:
        strasse = anl in ("Anl2_Erhaltung", "Anl3_Investitionen")
        treffer = [(feld, text, rang, finde(text, gem, ot, strasse and feld != "bemerkung"))
                   for feld, text, rang in (("kontext", kon, 1), ("bezeichnung", bez, 1), ("bemerkung", bem, 2))]
        genannt = {g for _, _, rang, fs in treffer if rang == 1 for _, g, _, _ in fs if g}
        for feld, text, rang, fs in treffer:
            for ort, g, art, hw in fs:
                if g is None and hw and hw.startswith("mehrdeutig"):
                    kand = set(hw.split(": ", 1)[1].split("/")) & genannt
                    if len(kand) == 1:
                        g, art = kand.pop(), "Ortsteil genannt"
                        hw += f"; aufgelöst über weitere Orte derselben Zeile in {g}"
                ins("anlage_zeile", str(zid), ort, g, art, feld, rang, hw, dok, seite)
                if pr and g and rang == 1 and anl != "Anl1_Zuschuesse" and not (strasse and STRASSENKOPF.search(text)):
                    standort.setdefault(pr, {}).setdefault(g, set()).add((ort, f"{dok} S. {seite}"))
    for pr, bez, dok, s in con.execute("SELECT produkt_nr, bezeichnung, dokument_id, seite_von FROM produkt").fetchall():
        for ort, g, art, hw in finde(bez, gem, ot):
            if g:
                standort.setdefault(pr, {}).setdefault(g, set()).add((ort, f"{dok} S. {s} (Produktbezeichnung)"))
    for pr, gs in standort.items():
        if len(gs) != 1:
            continue  # mehrere Gemeinden: Produkt ohne einheitlichen Standort, Zuordnung nur je Zeile
        (g, belege), = gs.items()
        orte = sorted({o for o, _ in belege})
        ins("produkt", pr, ", ".join(orte), g, "Produktstandort", "anlagen", 3,
            "; ".join(sorted({b for _, b in belege}))[:400], None, None)
