"""Baut db/haushalt.sqlite (Schema 0.2) aus den Extrakten in data/hh2027/ und den Original-PDFs.

Aufruf (Repo-Root): python3 -I scripts/build_db.py
Voraussetzung: python3 -I scripts/extract_2027.py (erzeugt data/hh2027/*)

Inhalt:
  - Dokumente zu BV 062/2026 (HH 2027) vollständig; alle übrigen Quellen aus raw/pdf und raw/text werden nur
    REGISTRIERT (geladen = 0). Eine Datenaufnahme der Vorjahre erfolgt erst nach Freigabe durch Christian.
  - Seitentexte aller 2027er PDFs (+ OCR-Hilfsfassung für Scan-Seiten, falls vorhanden)
  - Werte (Ergebnis-/Finanzpläne, VE, Anlagen), Stellenplan, Kennzahlen, Produktinfos, Gemeindedaten,
    Änderungsliste Anl. 2 als Differenzposten zur Vorlage (E-013)
  - Ergebnis der Plausibilitätsprüfungen (tests/test_plausibilitaet.py) in Tabelle pruefung

Der Prototyp 0.1 (Vorbericht-Teiltexte aus Drive) ist in scripts/build_db_v01_prototyp.py archiviert.
"""
import csv, itertools, json, pathlib, re, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from orte import load_orte  # noqa: E402
from hhlib import page_texts, sha256  # noqa: E402

# Je Haushaltsjahr eine eigene DB (gleiches Schema), damit bestehende Auswertungen ohne planjahr-Filter
# unverändert bleiben. 2027 = Vorlage BV 062/2026 (E-013); 2026 = Beschluss BV 871/2025, Nachtrag 1 als planaenderung.
JAHRE = {2027: dict(db="haushalt.sqlite", stand="Vorlage", t1="HH2027_T1"),
         2026: dict(db="haushalt_2026.sqlite", stand="Beschluss", t1="HH2026_T1"),
         2025: dict(db="haushalt_2025.sqlite", stand="Beschluss", t1="HH2025_T1"),
         2024: dict(db="haushalt_2024.sqlite", stand="Beschluss", t1="HH2024_HP"),  # vollständiger Plan seit 21.12.2026 (T29 #360), vorher Kurzfassung
         # Vorjahre 2020/2021 (Freigabe Christian 16.12.2026): Gesamt- und Budgetebene; 2020 zusätzlich Produkte/Konten,
         # 1. Nachtrag 2020 als Änderungsebene (nachtrag_plaene.csv). Extraktion: scripts/extract_vorjahre.py
         # Vorjahr 2022 (Freigabe Christian 16.12.2026): Gesamt- und Budgetebene (Teil I enthält keine Produktpläne);
         # 1. Nachtrag 2022 ändert nur die VE (§ 3) → nachtrag_plaene.csv. Extraktion: scripts/extract_vorjahre.py
         2022: dict(db="haushalt_2022.sqlite", stand="Beschluss", t1="HH2022_HP"),
         2021: dict(db="haushalt_2021.sqlite", stand="Beschluss", t1="HH2021_T1"),
         2020: dict(db="haushalt_2020.sqlite", stand="Beschluss", t1="HH2020_HP"),
         # 2023: Gesamt-/Teilpläne nur als Bild gedruckt; Ergebnisplan Budget/Gesamt = Σ Produkte (hinweis), Finanzpläne per
         # geprüfter Texterkennung (scripts/ocr_*_2023.py, data/hh2023/BERICHT_HH2023.md)
         2023: dict(db="haushalt_2023.sqlite", stand="Beschluss", t1="HH2023_HP")}
# Freigabestand je Tabelle und Planjahr; ohne Angabe „nicht freigegeben“. Tabellen, deren Inhalt noch nicht geprüft ist (Hinweis P, 03.12.2026): als Prüfzeile
# „nicht freigegeben“ in pruefung, damit kein Thread sie ungeprüft verwendet. Werte (wert, Ergebnis-/Finanzplan) sind geprüft.
NICHT_FREI = {
    # Stellenplan 2025/2026 freigegeben durch P (24.12.2026) nach Korrektur der Zuordnung (#485): Detailzeilen = Summenzeilen,
    # Projekt-/Einarbeitungs-/befristete Stellen = Vorbericht; verbleibende Abweichungen sind Quellbefunde (Druck)
    2026: {"stelle": ("freigegeben mit Einschränkung",
                      "Geprüft 24.12.2026 (P). Quellbefund: Σ Teilstellenpläne Beamte Soll 2026 138,5 ≠ Gesamtstellenplan 138,0"),
           "anlage_zeile": "Anl. 1–4 des Vorberichts: Summenprüfungen offen (Druckbild 2026)",
           "kennzahl": "Kennzahlen der Produktblätter nicht unabhängig geprüft"},
    2025: {"stelle": ("freigegeben mit Einschränkung",
                      "Geprüft 24.12.2026 (P). Quellbefunde: Spalte Vorjahr Arbeitnehmer Σ Zeilen 824,010 ≠ gedruckt 823,996; "
                      "Σ Teilstellenpläne Arbeitnehmer Ist-Besetzung 2024 731,878 ≠ Gesamtstellenplan 730,112"),
           "anlage_zeile": "Anl. 1–4 des Vorberichts: Summenprüfungen offen (Druckbild 2025)",
           "kennzahl": "Kennzahlen der Produktblätter nicht unabhängig geprüft"},
    2024: {"wert": ("freigegeben mit Einschränkung",
                    "Vollständiger Plan (HH2024_HP). Teilergebnisplan Budget 10 S. 764–765 nur als Grafik ohne Textebene: "
                    "Budgetebene 10 fehlt, Budget 10 über die Produkte 61111/61211 belegt (Gesamt = Σ Budgets 01–09 + Produkte)"),
           "stelle": ("freigegeben mit Einschränkung",
                      "Geprüft 24.12.2026 (P), Vorbericht-Abgleich über die Abschrift S. 33/35. Quellbefund: Σ Teilstellenpläne "
                      "Arbeitnehmer Soll 2023 798,2 ≠ Gesamtstellenplan 798,146 (Druckrundung)"),
           "anlage_zeile": "Anl. 1–4 des Vorberichts: Summenprüfungen offen (Druckbild 2024)",
           "kennzahl": "Kennzahlen der Produktblätter nicht unabhängig geprüft"},
    # Kennzahlen/Mengen der Vorjahre (Freigabe 21.12.2026): Produktblätter HH 2020, Entwurf HH 2021 (HH2021_E,
    # planstand Entwurf), HH 2023 – wie 2024–2026 nicht unabhängig geprüft
    # Stellen je Produkt der Vorjahre (Teilstellenpläne „Anlage zum Teilplan“, nur bereich Teilplan; Gesamtstellenplan
    # siehe T25): Folgejahresabgleich und Summen in data/zeitreihe/BERICHT_VERGLEICHBARKEIT.md
    2023: {"stelle": "Teilstellenpläne je Produkt: Parser wie 2024, Σ = Gesamtstellenplan ±0,003; nicht unabhängig geprüft",
           "kennzahl": "Kennzahlen der Produktblätter nicht unabhängig geprüft"},
    2022: {"stelle": "Teilstellenpläne je Produkt: Parser wie 2024, Σ = Gesamtstellenplan; nicht unabhängig geprüft",
           "kennzahl": "Kennzahlen der Produktblätter (Entwurf HH 2022, HH2022_E) nicht unabhängig geprüft"},
    2021: {"stelle": "Teilstellenpläne je Produkt: Σ 909,69 ≠ Gesamtstellenplan 906,141 (Quellbefund); nicht unabhängig geprüft",
           "kennzahl": "Kennzahlen der Produktblätter (Entwurf HH 2021, HH2021_E) nicht unabhängig geprüft"},
    2020: {"stelle": "Teilstellenpläne je Produkt: S. 151 ohne Produktkopf (Brandschutz/Leitstelle) nicht zugeordnet, "
                     "121/122 Produkte = T25 (Textfassung); nicht unabhängig geprüft",
           "kennzahl": "Kennzahlen der Produktblätter nicht unabhängig geprüft"},
}
PLANJAHR = int(sys.argv[1]) if len(sys.argv) > 1 else 2027
CFG = JAHRE[PLANJAHR]
DB = ROOT / "db" / CFG["db"]
D = ROOT / "data" / f"hh{PLANJAHR}"
DOKS = ROOT / "data" / f"dokumente_{PLANJAHR}.csv"
STAND = {"Beschlussvorlage": "Vorlage"}  # E-013
PLANSTAND, T1 = CFG["stand"], CFG["t1"]


def rows(name):
    if not (D / name).exists():  # HH 2024 Kurzfassung: nur Gesamt- und Teilpläne der Budgets
        return
    with open(D / name, newline="") as fh:
        yield from csv.DictReader(fh)


def n(x):
    return None if x in (None, "") else x


def f(x):
    return None if x in (None, "") else float(x)


def load_dokumente(con):
    for r in csv.DictReader(open(DOKS)):
        p = ROOT / r["datei"]
        texts = page_texts(p)
        leer = sum(1 for t in texts if len(t.strip()) < 30)
        ebene = "scan" if leer == len(texts) else ("teilweise" if leer > 0 else "pdf")
        con.execute("""INSERT INTO dokument (dokument_id,haushaltsjahr,stand,dokumentart,titel,vorlage_nr,sitzung,quelle_url,
                       datei,sha256,seiten,textebene,vollstaendig,geladen,hinweis) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1,1,?)""",
                    (r["dokument_id"], int(r["haushaltsjahr"]), STAND.get(r["stand"], r["stand"]), r["dokumentart"], r["titel"], r["vorlage_nr"],
                     r["sitzung"], r["quelle_url"], r["datei"], sha256(p), len(texts), ebene,
                     f"{leer} Seite(n) ohne Textebene" if leer else None))
        for i, t in enumerate(texts, 1):
            con.execute("INSERT INTO seite (dokument_id,seite,verfahren,text) VALUES (?,?,?,?)", (r["dokument_id"], i, "pdfplumber", t))
        ocr = D / "ocr" / (p.stem + ".jsonl")
        if ocr.exists():
            for line in ocr.open():
                o = json.loads(line)
                if o["text"].strip():
                    con.execute("INSERT OR REPLACE INTO seite (dokument_id,seite,verfahren,text) VALUES (?,?,?,?)",
                                (r["dokument_id"], o["seite"], "ocr-tesseract", o["text"]))
    # Übrige Quellen nur registrieren (keine Datenaufnahme der Vorjahre)
    known = {r["datei"] for r in csv.DictReader(open(DOKS))}
    for sub, mf in (("pdf", ROOT / "raw" / "pdf" / "MANIFEST.csv"), ("text", ROOT / "raw" / "text" / "MANIFEST.csv")):
        if not mf.exists():
            continue
        for r in csv.DictReader(open(mf)):
            datei = f"raw/{sub}/{r['datei']}"
            if datei in known:
                continue
            st = r.get("stand", "")
            stand = next((s for s in ("Nachtrag1", "Nachtrag2", "Entwurf", "Beschluss") if s in st), "Sonstiges")
            if "Beschlussvorlage" in st or "Vorlage" in st:
                stand = "Vorlage"
            did = "REG_" + re.sub(r"\W+", "_", pathlib.Path(r["datei"]).stem)
            seiten = re.match(r"\d+", r.get("seiten", "") or "")
            con.execute("""INSERT OR IGNORE INTO dokument (dokument_id,haushaltsjahr,stand,dokumentart,titel,vorlage_nr,datei,
                           sha256,seiten,textebene,vollstaendig,geladen,hinweis) VALUES (?,?,?,?,?,?,?,?,?,?,1,0,?)""",
                        (did, int(re.findall(r"\d{4}", r["haushaltsjahr"])[-1]), stand,  # Zeitraum „2019-2021“: letztes Jahr
           "Textfassung" if sub == "text" else "PDF",
                         r.get("dokument") or r["datei"], r.get("vorlage") or None, datei, r["sha256"],
                         int(seiten.group()) if seiten else None, "text" if sub == "text" else None,
                         "nur registriert – Datenaufnahme Vorjahre noch nicht freigegeben"))


def load_struktur(con):
    prods = list(rows("produkte.csv"))
    info = [json.loads(l) for l in open(D / "produktinfo.jsonl")] if (D / "produktinfo.jsonl").exists() else []
    by = {}
    for x in info:
        by.setdefault((x["produkt_nr"], x["abschnitt"]), x)
    budgets = {}
    for p in prods:
        budgets.setdefault(p["budget_kz"], (p["budget_bez"], int(p["seite_von"])))
    for kz, (bez, s) in budgets.items():
        con.execute("INSERT INTO budget (budget_kz,haushaltsjahr,bezeichnung,art,dokument_id,seite) VALUES (?,?,?,?,?,?)",
                    (kz, PLANJAHR, bez, "Fachbudget", T1, s))
    for p in prods:
        rb = by.get((p["produkt_nr"], "Rechtsbindungsgrad"))
        pv = by.get((p["produkt_nr"], "Produktverantwortung"))
        pe = by.get((p["produkt_nr"], "Personaleinsatz"))
        vbe = None
        if pe:
            m = re.search(r"(\d+(?:,\d+)?)\s*VbE", pe["text"])
            vbe = float(m.group(1).replace(",", ".")) if m else None
        con.execute("""INSERT INTO produkt (produkt_nr,haushaltsjahr,bezeichnung,budget_kz,verantwortung,personaleinsatz_vbe,
                       rechtsbindungsgrad,dokument_id,seite_von,seite_bis) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (p["produkt_nr"], PLANJAHR, p["bezeichnung"], p["budget_kz"], pv["text"] if pv else None, vbe,
                     re.sub(r"\s+", " ", rb["text"]) if rb else None, T1, int(p["seite_von"]), int(p["seite_bis"])))
    # Ämter/Stabsstellen (Berechtigungsbudgets) und Querbudgets mit Produktzuordnung
    for r in rows("aemter.csv"):
        con.execute("INSERT INTO budget (budget_kz,haushaltsjahr,bezeichnung,art,zuordnung_roh,dokument_id,seite) VALUES (?,?,?,?,?,?,?)",
                    (r["budget_kz"], PLANJAHR, r["bezeichnung"], r["art"], r["zuordnung_roh"], r["dokument_id"], int(r["seite"])))
    for r in rows("amt_produkt.csv"):
        con.execute("INSERT INTO budget_produkt VALUES (?,?,?,?,?,?,?)",
                    (r["budget_kz"], PLANJAHR, r["produkt_nr"], r["muster"], r["dokument_id"], int(r["seite"]), n(r["hinweis"])))
    for x in info:
        cur = con.execute("INSERT INTO textabschnitt (dokument_id,seite_von,seite_bis,art,titel,text) VALUES (?,?,?,?,?,?)",
                          (x["dokument_id"], x["seite_von"], x["seite_bis"], "Produktinfo", x["abschnitt"], x["text"]))
        con.execute("INSERT INTO textabschnitt_bezug VALUES (?,?,?)", (cur.lastrowid, "produkt", x["produkt_nr"]))


def load_werte(con):
    konten = {}
    # plaene_entwurf.csv (nur 2021): Ist 2019 je Budget/Produkt/Konto aus dem Entwurf HH 2021, eigener Planstand „Entwurf“
    for r in itertools.chain(rows("plaene.csv"), rows("plaene_entwurf.csv")):
        e = r["ebene"]
        schl = {"gesamt": "gesamt", "budget": r["budget_kz"], "produkt": r["produkt_nr"],
                "konto": f"{r['produkt_nr']}.{r['sachkonto']}"}[e]
        if e == "konto":
            konten.setdefault(r["sachkonto"], r["position"])
        con.execute("""INSERT INTO wert (dokument_id,seite,planjahr,planstand,ebene,schluessel,budget_kz,produkt_nr,sachkonto,
                       plan,bereich,zeile_nr,position,jahr,art,betrag_eur,hinweis) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, r.get("planstand") or PLANSTAND, e, schl, n(r["budget_kz"]), n(r["produkt_nr"]),
                     n(r["sachkonto"]), r["plan"], n(r["bereich"]), int(r["zeile_nr"]) if r["zeile_nr"] else None,
                     r["position"], int(r["jahr"]), r["art"], float(r["betrag_eur"]), n(r.get("hinweis"))))
    for k, b in konten.items():
        con.execute("INSERT INTO konto VALUES (?,?,?)", (k, PLANJAHR, b))
    # Anlagen
    for r in rows("anlagen_zeilen.csv"):
        typ = "Nachrichtlich" if r["bezeichnung"].startswith("Nachrichtlich") else r["zeilentyp"]
        con.execute("INSERT INTO anlage_zeile VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (int(r["zeile_id"]), r["dokument_id"], int(r["seite"]), r["anlage"], n(r["kontext"]), r["bezeichnung"],
                     n(r["bemerkung"]), n(r["produkt_nr"]), n(r["sachkonto"]), n(r["massnahme_nr"]), typ))
    z = {r["zeile_id"]: r for r in rows("anlagen_zeilen.csv")}
    for r in rows("anlagen_werte.csv"):
        a = z[r["zeile_id"]]
        ebene = "massnahme" if a["massnahme_nr"] else ("konto" if a["sachkonto"] else "massnahme")
        schl = a["massnahme_nr"] or (f"{a['produkt_nr'] or ''}.{a['sachkonto']}" if a["sachkonto"] else f"{r['anlage']}#{r['zeile_id']}")
        con.execute("""INSERT INTO wert (dokument_id,seite,planjahr,planstand,ebene,schluessel,produkt_nr,sachkonto,massnahme_nr,plan,
                       position,jahr,art,betrag_eur,anlage_zeile_id,hinweis) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND, ebene, schl, n(a["produkt_nr"]), n(a["sachkonto"]),
                     n(a["massnahme_nr"]), r["plan"], a["bezeichnung"][:200], int(r["jahr"]), r["art"], float(r["betrag_eur"]),
                     int(r["zeile_id"]), f"{r['anlage']}, Druckbild {r['roh']}"))
    # Anlage 2: Änderungsliste als Differenzposten zur Vorlage (E-013: kein eigener Planstand „Entwurf“ in wert;
    # Gegenüberstellung je Position in der Sicht v_aenderung_vorlage)
    for r in (rows("aenderungen_entwurf.csv") if (D / "aenderungen_entwurf.csv").exists() else []):
        con.execute("""INSERT INTO planaenderung VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, "Entwurf", PLANSTAND, r["abschnitt"], r["teil"],
                     n(r["budget_kz"]), n(r["produkt_nr"]), n(r["sachkonto"]), n(r["massnahme_nr"]), n(r["erlaeuterung"]),
                     float(r["planentwurf"]), float(r["plan_neu"]), float(r["differenz"]), r["zeilentyp"]))
    # Nachtrag (2026: 1. Nachtrag BV 973/2026) als Änderungsebene über dem Beschluss; je Zeile getrennt nach
    # Ertrag/Einzahlung und Aufwand/Auszahlung. Plan nach Nachtrag je Konto: Sicht v_nachtrag_konto.
    # Vorjahre (2020): Nachtrag auf Gesamt-/Budgetebene je Planzeile (scripts/extract_nachtrag_vorjahre.py)
    for r in rows("nachtrag_plaene.csv"):
        if r["betrag_alt"] in ("", None) and r["betrag_neu"] in ("", None):
            continue
        nr, pos = int(r["zeile_nr"]), r["position"]
        if r["plan"] == "Ergebnisplan":
            teil = "Erträge" if nr <= 9 else ("Aufwendungen" if nr <= 17 else "Saldo")
        else:
            teil = "Einzahlungen" if "Einzahlung" in pos else ("Auszahlungen" if "Auszahlung" in pos else "Saldo")
        ea = lambda x: float(x) if x not in ("", None) else None
        alt, neu = ea(r["betrag_alt"]), ea(r["betrag_neu"])
        diff = (neu - alt) if alt is not None and neu is not None else None
        hinw = f"{r['plan']} {r['ebene']}{(' ' + r['bereich']) if r['bereich'] else ''} Zeile {nr}: {pos}"
        if r.get("beschluss"):
            hinw += f" | Ansatz lt. Beschluss-Druck: {float(r['beschluss']):.2f}"
        con.execute("""INSERT INTO planaenderung VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND, "Nachtrag1", r["plan"], teil,
                     n(r["budget_kz"]), None, None, None, hinw, alt, neu, diff, "Planzeile"))
    if (D / "nachtrag_aenderungen.csv").exists():
        f = lambda x: float(x) if x not in ("", None) else None
        for r in rows("nachtrag_aenderungen.csv"):
            te, ta = TEILE_NT[r["abschnitt"]]
            if r["zeilentyp"] == "Summe" and not r["erlaeuterung"].startswith("Veränderung durch Nachtrag"):
                continue
            for teil, neu, diff in ((te, f(r["neu_e"]), f(r["diff_e"])), (ta, f(r["neu_a"]), f(r["diff_a"]))):
                if not (neu or diff):
                    continue
                alt = None if r["zeilentyp"] == "Summe" else (f(r["plan_alt"]) or 0.0)
                con.execute("""INSERT INTO planaenderung VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND, "Nachtrag1", r["abschnitt"], teil,
                             n(r["budget_kz"]), n(r["produkt_nr"]), n(r["sachkonto"]), n(r["massnahme_nr"]),
                             n(r["erlaeuterung"]), alt, neu, diff, r["zeilentyp"]))


TEILE_NT = {"Ergebnisplan": ("Erträge", "Aufwendungen"), "Investitionsplan": ("Einzahlungen", "Auszahlungen"),
            "Finanzierungstätigkeit": ("Einzahlungen", "Auszahlungen")}


def load_stellen(con):
    for r in rows("stellenplan.csv"):
        base = (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND)
        for jahr, art, col, stichtag in ((PLANJAHR, "Soll", "soll_planjahr", None),
                                         (PLANJAHR - 1, "Soll", "soll_vorjahr", None),
                                         (PLANJAHR - 1, "Ist-Besetzung", "besetzt", r["stichtag_besetzt"])):
            if r[col] in ("", None):
                continue
            con.execute("""INSERT INTO stelle (dokument_id,seite,planjahr,planstand,jahr,art,stichtag,bereich,stellenart,organisation,
                           organisation_bez,gruppe,funktion,besoldung_eg,anzahl,befristet_bis,zeilentyp,hinweis)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (*base, jahr, art, n(stichtag), r["bereich"], r["teil"], n(r["produkt_nr"]), n(r["produkt_bez"]),
                         n(r["gruppe"]), r["funktion"], n(r["besoldung_eg"]), float(r[col]), n(r["befristet_bis"]),
                         r["zeilentyp"], n(r["erlaeuterung"])))


def load_kennzahlen(con):
    for r in rows("kennzahlen.csv"):
        con.execute("INSERT INTO kennzahl VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, r.get("planstand") or PLANSTAND, r["produkt_nr"], r["tabelle"], int(r["spalte"]),
                     r["kennzahl"], int(r["jahr"]), r["art"], float(r["wert"]), n(r["einheit"]), r["roh"]))
    for r in rows("vorbericht_zeitreihen.csv"):
        con.execute("INSERT INTO kennzahl VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND, None, r["tabelle"], None,
                     r["kennzahl"], int(r["jahr"]), "Vorbericht", float(r["wert"]), r["einheit"], r["roh"]))
    for r in (rows("gemeinden_saldo.csv") if (D / "gemeinden_saldo.csv").exists() else []):
        con.execute("INSERT INTO gemeinde_wert VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (r["dokument_id"], int(r["seite"]), r["gemeinde"], r["merkmal"], int(r["jahr"]), r["art"],
                     float(r["wert_teur"]), "TEUR", r["roh"], n(r["hinweis"])))


def load_suchindex(con):
    """Suchobjekte: Produkte (inkl. Verantwortung, Amt), Sachkonten, Ämter/Budgets, Maßnahmen, Anlagenzeilen."""
    ins = lambda *a: con.execute("""INSERT INTO suchobjekt (haushaltsjahr,typ,schluessel,bezeichnung,text,dokument_id,seite)
                                    VALUES (?,?,?,?,?,?,?)""", (PLANJAHR, *a))
    for kz, bez, art, roh, dok, s in con.execute("SELECT budget_kz,bezeichnung,art,zuordnung_roh,dokument_id,seite FROM budget"):
        typ = {"Fachbudget": "Teilhaushalt", "Berechtigungsbudget": "Amt"}.get(art, art)
        ins(typ, kz, bez, roh, dok, s)
    for p, bez, kz, ver, rb, dok, s, aemter in con.execute("""
            SELECT p.produkt_nr, p.bezeichnung, p.budget_kz, p.verantwortung, p.rechtsbindungsgrad, p.dokument_id, p.seite_von,
                   (SELECT group_concat(b.budget_kz || ' ' || b.bezeichnung, '; ') FROM budget_produkt bp
                    JOIN budget b ON b.budget_kz=bp.budget_kz AND b.haushaltsjahr=bp.haushaltsjahr
                    WHERE bp.produkt_nr=p.produkt_nr AND b.art='Berechtigungsbudget')
            FROM produkt p"""):
        ins("Produkt", p, bez, " | ".join(x for x in (f"Teilhaushalt {kz}", aemter, ver, rb) if x), dok, s)
    for kto, bez, n_, dok, s in con.execute("""SELECT sachkonto, MIN(position), COUNT(DISTINCT produkt_nr), MIN(dokument_id), MIN(seite)
                                               FROM wert WHERE ebene='konto' GROUP BY sachkonto"""):
        ins("Sachkonto", kto, bez, f"in {n_} Produkten gebucht", dok, s)
    for m, bez, dok, s in con.execute("""SELECT massnahme_nr, MIN(bezeichnung), MIN(dokument_id), MIN(seite) FROM anlage_zeile
                                         WHERE massnahme_nr IS NOT NULL GROUP BY massnahme_nr"""):
        ins("Maßnahme", m, bez, None, dok, s)
    for zid, anl, bez, bem, dok, s in con.execute("""SELECT zeile_id, anlage, bezeichnung, bemerkung, dokument_id, seite
                                                     FROM anlage_zeile WHERE zeilentyp='Detail'"""):
        ins("Anlagenzeile", f"{anl}#{zid}", bez, bem, dok, s)
    con.execute("INSERT INTO objektsuche(objektsuche) VALUES ('rebuild')")


def load_aufgabenart(con):
    """Einstufung Pflicht/freiwillig (T5, E-003/E-010) aus data/aufgabenart.csv – Einstufung, kein Fakt der Quelle."""
    f = ROOT / "data" / "aufgabenart.csv"
    if not f.exists():
        return
    with open(f, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            q = r.get("querschnitt")
            con.execute("""INSERT INTO aufgabenart (ebene,schluessel,gueltig_ab,kategorie,rechtsgrundlage,begruendung,quelle,
                           spielraum,querschnitt,sicherheit,block,kennzeichnung,in_summe_gestaltbar,anlage_zeile_id)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (r["ebene"], r["schluessel"], int(r.get("gueltig_ab") or 2000), r["kategorie"], n(r.get("rechtsgrundlage")),
                         n(r.get("begruendung")), n(r.get("quelle")), n(r.get("spielraum")),
                         int(q) if q not in (None, "") else None, n(r.get("sicherheit")), n(r.get("block")),
                         n(r.get("kennzeichnung")), n(r.get("in_summe_gestaltbar")),
                         int(r["anlage_zeile_id"]) if r.get("anlage_zeile_id") else None))


def main():
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "db" / "schema.sql").read_text())
    load_dokumente(con)
    load_struktur(con)
    load_werte(con)
    load_stellen(con)
    load_kennzahlen(con)
    load_suchindex(con)
    load_orte(con)
    if PLANJAHR == 2027:
        load_aufgabenart(con)  # Einstufung T5 gilt bisher nur für 2027
    con.execute("INSERT INTO seitensuche(seitensuche) VALUES ('rebuild')")
    con.execute("INSERT INTO textsuche(textsuche) VALUES ('rebuild')")
    con.commit()
    import test_plausibilitaet as T
    ergebnisse = T.alle_pruefungen(con)
    for e in ergebnisse:
        con.execute("INSERT INTO pruefung (pruef_art,bezug,dokument_id,seite,befund,ergebnis,status) VALUES (?,?,?,?,?,?,?)",
                    (e["art"], e["bezug"], e.get("dokument_id"), e.get("seite"), e["befund"], e["ergebnis"],
                     "geklaert" if e["ergebnis"] == "ok" else "offen"))
    for tab, grund in NICHT_FREI.get(PLANJAHR, {}).items():
        erg, grund = grund if isinstance(grund, tuple) else ("nicht freigegeben", grund)
        con.execute("INSERT INTO pruefung (pruef_art,bezug,dokument_id,seite,befund,ergebnis,status) VALUES (?,?,?,?,?,?,?)",
                    ("Freigabe", f"Tabelle {tab} (Planjahr {PLANJAHR})", T1, None, grund, erg,
                     "geklaert" if erg.startswith("freigegeben") else "offen"))
    con.commit()
    con.execute("VACUUM")
    for t in ("dokument", "seite", "produkt", "konto", "wert", "anlage_zeile", "stelle", "kennzahl", "gemeinde_wert",
              "planaenderung", "textabschnitt", "budget", "budget_produkt", "suchobjekt", "gemeinde", "ortsteil",
              "ort_zuordnung", "aufgabenart", "pruefung"):
        print(f"{t:15s}", con.execute(f"SELECT count(*) FROM {t}").fetchone()[0])
    ok = sum(1 for e in ergebnisse if e["ergebnis"] == "ok")
    print(f"Prüfungen: {ok} ok, {len(ergebnisse) - ok} Abweichungen/Befunde")
    con.close()


if __name__ == "__main__":
    main()
