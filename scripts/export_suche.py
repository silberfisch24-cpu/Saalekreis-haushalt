"""Export der Datenbank für die Suchoberfläche (statische Seite ohne Kommandozeile).

Schreibt zwei JSON-Dateien in <outdir>:
  daten.json   Struktur und Zahlen: Teilhaushalte, Ämter, Produkte (inkl. Produktinfos), Planzeilen mit
               Zeitreihe 2025–2030 und VE, Anlagenzeilen, Stellen, Kennzahlen, Änderungen zum Entwurf, Prüfungen
               sowie (nur lesend aus analysen/) Personal je Amt/Produkt (Auswertung T4), Schwerpunkt Jugendhilfe (Auswertung T3)
               Wirkungsmodell Leuna/Kreisumlage (Auswertung T7) freiwillige Leistungen (Einstufung T5) Textbausteine je Ebene (T8), Hauptbefunde (T9) und Faktencheck-Blöcke
               der Berichte Personal (T4) und Jugendhilfe (T3)
  seiten.json  Seitentexte (Textebene der PDFs, ohne OCR-Hilfsfassung) für die Volltextsuche

Außerdem index.html (Kopie von dashboard/index.html mit automatischer Datenversion DV, QA M5).
Jede Zahl behält ihren Beleg (dokument_id, seite).
Aufruf (Repo-Root, nach build_db.py): python3 -I scripts/export_suche.py <outdir>
"""
import csv, datetime, json, os, pathlib, re, sqlite3, sys, zoneinfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "haushalt.sqlite"
JAHRE = [2025, 2026, 2027, 2028, 2029, 2030]


def _zahl(v):
    try:
        return float(v) if v not in ("", None) else None
    except ValueError:
        return v


def personal():
    """Auswertung T4 (analysen/personal/ergebnis_2027): Fakten mit Beleg, Spalten einst_* sind Einstufung T4."""
    d = ROOT / "analysen" / "personal" / "ergebnis_2027"
    text = {"amt_kz", "amt", "produkte", "produkt_nr", "produkt", "dokument_id", "belege", "stellenart", "laufbahngruppe",
            "funktion", "besoldung_eg", "erlaeuterung_sp6", "kategorie", "entgelt", "befristet_bis", "erlaeuterung"}
    lies = lambda f: [{k: (v if k in text or k.startswith("einst_") and not k.startswith("einst_p") else _zahl(v))
                       for k, v in r.items()} for r in csv.DictReader(open(d / f, encoding="utf-8"), delimiter=";")]
    if not (d / "amt_2027.csv").exists():
        return None
    z = ROOT / "analysen" / "personal" / "zeitreihe" / "ergebnis"
    lz = lambda f: [{k: (v if k in text or k.startswith("dokument_id") else _zahl(v)) for k, v in r.items()}
                    for r in csv.DictReader(open(z / f, encoding="utf-8"), delimiter=";")] if (z / f).exists() else []
    keintext = lambda k: k.startswith(("jahr", "dauer", "ist_", "quote", "neue_", "beamte", "beschaeft", "befristet_h", "einarb", "projekt",
                                       "betrag", "seite", "zieljahr", "personal", "ansatz", "ergebnis", "soll", "besetzt", "einst_", "pa_"))
    lt = lambda f: [{k: (_zahl(v) if keintext(k) and not k.startswith("beleg") and k != "seite_oder_zeile" else v) for k, v in r.items()}
                    for r in csv.DictReader(open(z / f, encoding="utf-8"), delimiter=";")] if (z / f).exists() else []
    return dict(amt=lies("amt_2027.csv"), produkt=lies("produkt_2027.csv"), aend=lies("stellen_aenderungen_2027.csv"),
                befristet=lies("befristet_projekt_2027.csv"),
                zr=dict(gesamt=lz("stellen_gesamt_zeitreihe.csv"), amt=lz("stellen_amt_zeitreihe.csv"),
                        produkt=lz("stellen_produkt_zeitreihe.csv")),
                lang=dict(gesamt=lt("stellen_gesamt_lang.csv"), budget=lt("personalbudget_lang.csv"),  # T4 #111, 2017/2018–2027
                          fpw=lt("finanzplanung_wandernd.csv"), deckung=lt("deckung_soll.csv"), amt=lt("stellen_amt_lang.csv")))


def jugendhilfe():
    """Auswertung T3 (analysen/jugendhilfe/out/jugendhilfe_atlas.json), unverändert übernommen."""
    f = ROOT / "analysen" / "jugendhilfe" / "out" / "jugendhilfe_atlas.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    je = f.parent / "je_einwohner.csv"  # T3 #117: Hilfen und Zuschuss TB 07 je Einwohner 2016–2027 [R]
    if je.exists():
        d["je_einwohner"] = [{k: (v if k.endswith(("_art", "_beleg")) else _zahl(v)) for k, v in r.items()}
                             for r in csv.DictReader(open(je, encoding="utf-8"))]
    pl = f.parent / "plausibilitaet_je_fall.csv"  # T3: Plausibilisierung Aufwand je Fall 2016/2020/2025, Einstufung T3
    if pl.exists():
        d["plausi"] = [{k: (v if k in ("kuerzel", "hilfeart", "einheit", "befunde", "einstufung") or k.startswith("beleg") else _zahl(v))
                        for k, v in r.items()} for r in csv.DictReader(open(pl, encoding="utf-8"))]
    return d


def leuna():
    """Auswertung T7 (analysen/leuna_kreisumlage): Wirkungsmodell und Belegliste; nichts davon geht in die Faktentabellen."""
    d = ROOT / "analysen" / "leuna_kreisumlage"
    if not (d / "wirkungsmodell.json").exists():
        return None
    m = json.loads((d / "wirkungsmodell.json").read_text(encoding="utf-8"))
    m["belege"] = {r["nr"]: dict(r, wert=_zahl(r["wert"]), seite=int(r["seite"]) if r["seite"].isdigit() else r["seite"])  # Normzitat (z. B. „§ 11 Abs. 3“) statt Seite
                   for r in csv.DictReader(open(d / "belege.csv", encoding="utf-8"))}
    zr = d / "zeitreihe_kreisumlage.json"  # Langfristreihe 2019–2027 (T7, PR #103)
    if zr.exists():
        z = json.loads(zr.read_text(encoding="utf-8"))
        gem = {}
        for r in csv.DictReader(open(d / "zeitreihe_kreisumlage_gemeinden.csv", encoding="utf-8")):
            gem.setdefault(r["gemeinde"], {})[int(r["jahr"])] = [_zahl(r["kreisumlage_eur"]), f"{r['dokument_id']} S. {r['seite']}"]
        m["langfrist"] = dict(reihe=z["reihe"], pruefungen=z.get("pruefungen", []), gemeinden=gem)
        je = d / "kreisumlage_je_einwohner.json"  # T7 #115: Kreisumlage je Einwohner [R], Einwohner mit Beleg
        if je.exists():
            ew = {}
            for r in csv.DictReader(open(d / "kreisumlage_je_einwohner.csv", encoding="utf-8")):
                ew.setdefault(r["gemeinde"], {})[int(r["jahr"])] = [_zahl(r["einwohner"]), _zahl(r["kreisumlage_je_einwohner_eur"]),
                                                                     f"{r['einwohner_dokument_id']} S. {r['einwohner_seite']}", r["einwohner_stichtag"]]
            m["langfrist"]["je_ew"] = dict(json.loads(je.read_text(encoding="utf-8")), gemeinden=ew)
    return m


def freiwillig():
    """Detailauswertung freiwilliger Leistungen (Einstufung T5, analysen/aufgabenart/freiwillig/kennzahlen.csv)."""
    f = ROOT / "analysen" / "aufgabenart" / "freiwillig" / "kennzahlen.csv"
    if not f.exists():
        return None
    text = {"nr", "gruppe", "titel", "typ", "schluessel", "in_summe", "teil_von", "dokument_id", "auffaelligkeiten"}
    return [{k: (v if k in text else _zahl(v)) for k, v in r.items()}
            for r in csv.DictReader(open(f, encoding="utf-8"), delimiter=";")]


FC_BEW = ("bestätigt", "teilweise", "widersprüchlich", "nicht belegt", "keine Aussage")


def transfer_orte():
    """Vollständigkeitsabgleich Transferkonten (PR #217): Einstufung je Konto (Gemeinde, kreisweit, außerhalb, offen), 2025–2030.
    Grundlage der Spalte „Zuschüsse“ und der Sammelzeilen in der Gemeindeansicht."""
    f = ROOT / "analysen" / "abgleich_transfers" / "transferkonten_einstufung.csv"
    if not f.exists():
        return []
    out = []
    for r in csv.DictReader(open(f, encoding="utf-8"), delimiter=";"):
        out.append(dict(block=r["block"][:1], key=r["schluessel"], pr=r["produkt"], prb=r["produkt_bez"], kto=r["konto"],
                        bez=r["bezeichnung"], e=r["einstufung"], g=r["gemeinde"], grund=r["grund"], beleg=r["beleg"], q=r["quelle"],
                        w={j: float(r[j]) for j in ("2025", "2026", "2027", "2028", "2029", "2030") if r.get(j) not in (None, "")}))
    return out


def einrichtungen():
    """Eigene Einrichtungen mit Standort (analysen/abgleich_standorte): laufender Betrieb, Erträge, Ergebnis je Produkt 2025–2030."""
    f = ROOT / "analysen" / "abgleich_standorte" / "einrichtungen.csv"
    if not f.exists():
        return []
    J = ("2025", "2026", "2027", "2028", "2029", "2030")
    return [dict(pr=r["produkt"], bez=r["bezeichnung"], ber=r["bereich"], e=r["einstufung"], g=r["gemeinde"], grund=r["grund"],
                 beleg=r["beleg"], q=r["quelle"], w={j: float(r[f"betrieb_{j}"]) for j in J},
                 er={j: float(r[f"ertrag_{j}"]) for j in J}, zb={j: -float(r[f"ergebnis_{j}"]) for j in J})
            for r in csv.DictReader(open(f, encoding="utf-8"), delimiter=";")]


def freiwillig_zusatz():
    """Ergänzungen T5 (PR #43): Faktencheck und Analysesätze je Objekt, Kultur-Fundstellen, Verteilung auf Gemeinden."""
    d = ROOT / "analysen" / "aufgabenart"
    lies = lambda f, sep: list(csv.DictReader(open(f, encoding="utf-8"), delimiter=sep)) if f.exists() else []
    fc = []
    for r in lies(d / "freiwillig" / "faktencheck.csv", "|"):
        if r["bewertung"] not in FC_BEW:  # Zeile mit „;“ statt „|“ vor der Bewertung (26311): Felder zurechtrücken
            z, _, b = r["zahlen"].rpartition(";")
            if b in FC_BEW:
                r = dict(r, zahlen=z, bewertung=b, begruendung="; ".join(x.strip() for x in (r["bewertung"], r["begruendung"]) if x.strip()))
        fc.append({k: r[k] for k in ("schluessel", "aussage", "seite", "zahlen", "bewertung", "begruendung")})
    kultur = [{k: (_zahl(v) if k.startswith("w_") else v) for k, v in r.items()}
              for r in lies(d / "freiwillig" / "kultur_fundstellen.csv", ";")]
    gem = [{k: (v if k in ("gemeinde", "beleg_einwohner", "beleg_kreisumlage") else _zahl(v)) for k, v in r.items()}
           for r in lies(d / "verteilung" / "verteilung_2027.csv", ";")]
    nachweis = [{k: (_zahl(v) if k in ("betrag_eur", "invest_eigenanteil_eur", "seite_betrag", "beleg_ort_seite", "planjahr") else v)
                 for k, v in r.items()} for r in lies(d / "verteilung" / "verteilung_2027_nachweis.csv", ";")]
    num = {"planjahr", "haushaltsjahr", "betrag_eur", "seite", "einwohner", "kreisumlage_eur", "seite_ew", "seite_ku",
           "median_eur", "abweichung_proz"}
    lang = lambda name: [{k: (_zahl(v) if k in num else v) for k, v in r.items()} for r in lies(d / "verteilung" / name, ";")]
    # Abschnitt „1a. Kosten je Nutzer“ (T5, PR #180) als eigener Block auf der Seite: Text bis „Weitere Details“, Grafiken als data-URI
    import base64
    def bilder(t, basis):
        def b(m):
            g = basis / m.group(2)
            return (f"![{m.group(1)}](data:image/svg+xml;base64,{base64.b64encode(g.read_bytes()).decode()})"
                    if g.suffix == ".svg" and g.exists() else m.group(0))
        return re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", b, t)
    je_nutzer = main_finding = datenlage = burg = None
    aus = d / "freiwillig" / "AUSWERTUNG.md"
    if aus.exists():
        m = re.search(r"^## (1a\. [^\n]+)\n(.*?)(?=^### Weitere Details|^## )", aus.read_text(encoding="utf-8"), re.M | re.S)
        if m:
            je_nutzer = dict(titel=m.group(1), text=bilder(m.group(2).strip(), aus.parent))
        # Sichtbare Befund-Absätze (T5, PR #188): „Datenlage Kultur“ in Abschnitt 1 (bis „Weitere Details“) und der Kopf von 2.1
        # bis einschließlich „Investitionen geprüft“; Text unverändert, Grafiken als data-URI
        t = aus.read_text(encoding="utf-8")
        m = re.search(r"^(\*\*Datenlage Kultur.*?)(?=^### |^## )", t, re.M | re.S)
        datenlage = bilder(m.group(1).strip(), aus.parent) if m else None
        m = re.search(r"^### 2\.1 [^\n]*\n(.*?\*\*Investitionen geprüft.*?)(?:\n\s*\n|\Z)", t, re.M | re.S)
        burg = bilder(m.group(1).strip(), aus.parent) if m else None
    # Main Finding Kultur (T5, PR #186): Titel, sichtbarer Teil bis „### Weitere Details“, Rest eingeklappt
    mf = d / "freiwillig" / "MAIN_FINDING_KULTUR.md"
    if mf.exists():
        t = mf.read_text(encoding="utf-8")
        kopf, _, rest = t.partition("\n### Weitere Details")
        titel, _, sichtbar = kopf.partition("\n")
        main_finding = dict(titel=titel.lstrip("# ").strip(), datei=str(mf.relative_to(ROOT)),
                            text=bilder(sichtbar.strip(), mf.parent), details=bilder(rest.strip(), mf.parent))
    # Kapitel Musikschulen (T14): sichtbarer Teil = „Worum es geht“, „Kernaussage“ und Abschnitt „Zeitreihe“ (bis „## 1.“),
    # Rest ab „## 1.“ eingeklappt; Zeitreihe je Schule 2021–2030 aus musikschulen_reihe.csv (erzeuge_musikschulen.py)
    musikschulen = None
    ms = d / "freiwillig" / "MUSIKSCHULEN.md"
    if ms.exists():
        t = ms.read_text(encoding="utf-8")
        i, k = t.find("## Worum es geht"), t.find("\n## 1. ")
        ab = lambda x: re.sub(r"^## (Worum es geht|Kernaussage)\s*\n+", r"**\1:** ", x.strip(), flags=re.M)
        teile = re.split(r"\n(?=## )", t[i:k])
        musikschulen = dict(titel="Musikschulen", datei=str(ms.relative_to(ROOT)),
                            text="\n\n".join(ab(x) for x in teile if re.match(r"## (Worum es geht|Kernaussage)", x)),
                            zeitreihe="\n\n".join(re.sub(r"^## [^\n]*\n+", "", x.strip()) for x in teile if x.startswith("## Zeitreihe")),
                            details=t[k:].strip(),
                            reihe=[{c: (v if c in ("schule", "wertart", "stellen_beleg", "dokument_id") else _zahl(v)) for c, v in r.items()}
                                   for r in lies(d / "freiwillig" / "musikschulen_reihe.csv", ";")])
    return dict(faktencheck=fc, zusatz=lies(d / "freiwillig" / "analyse_zusatz.csv", "|"), kultur=kultur, je_nutzer=je_nutzer, main_finding=main_finding, datenlage_kultur=datenlage, burg_befund=burg,
                musikschulen=musikschulen,
                verteilung=dict(gemeinden=gem, nachweis=nachweis),
                # Zeitreihe Leistungen an/für Gemeinden (T5): Summen nur über zeitreihe=ja und zaehlt_in_summe=ja
                transfer=lang("gemeinde_transfer.csv"), gemeinde_jahr=lang("gemeinde_jahr.csv"),
                ausreisser=lang("gemeinde_ausreisser.csv"),
                normierung=[{k: (v if k in ("produkt", "objekt", "wertart", "einheit", "dokument_id") else _zahl(v)) for k, v in r.items()}
                            for r in lies(d / "freiwillig" / "normierung.csv", ";")])  # Zuschuss je Nutzer (T5)


def bericht():
    """Textbausteine T8 je Ebene (analysen/gesamtbericht/out/bericht_atlas.json), unverändert übernommen."""
    f = ROOT / "analysen" / "gesamtbericht" / "out" / "bericht_atlas.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def hauptbefunde():
    """Hauptbefund-Analysen T9 (analysen/hauptbefunde/out/hauptbefunde_atlas.json), unverändert übernommen."""
    f = ROOT / "analysen" / "hauptbefunde" / "out" / "hauptbefunde_atlas.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    # A4 Mittelabfluss (PR #97) steht nicht in der JSON: Kernaussage, Tabelle und Grafik aus den T9-Dateien übernehmen
    a4, out = ROOT / "analysen" / "hauptbefunde" / "A4_MITTELABFLUSS.md", ROOT / "analysen" / "hauptbefunde" / "out"
    H = d.setdefault("gesamt", {}).setdefault("hauptbefunde", [])
    if a4.exists() and not any(str(h.get("id", "")).startswith("A4") for h in H):
        t = a4.read_text(encoding="utf-8")
        kern = t.split("## Kernaussage", 1)[1].split("\n## ", 1)[0].strip()
        import base64
        svg = out / "a4_mittelabfluss.svg"
        tab = [{k: (v if k.startswith("beleg") or k == "jahr" else _zahl(v)) for k, v in r.items()}
               for r in csv.DictReader(open(out / "a4_mittelabfluss.csv", encoding="utf-8"), delimiter=";")]
        H.append(dict(id="A4", titel="A4 – " + t.splitlines()[0].split("–", 1)[1].strip(), datei="analysen/hauptbefunde/A4_MITTELABFLUSS.md",
                      kernaussage=kern, tabelle=tab,
                      grafik="data:image/svg+xml;base64," + base64.b64encode(svg.read_bytes()).decode() if svg.exists() else None))
    # A5 Treffsicherheit (PR #112) ebenso: Kernaussage und beide Grafiken aus den T9-Dateien, solange die JSON keinen A5-Eintrag hat
    a5 = ROOT / "analysen" / "hauptbefunde" / "A5_TREFFSICHERHEIT.md"
    if a5.exists() and not any(str(h.get("id", "")).startswith("A5") for h in H):
        import base64
        t = a5.read_text(encoding="utf-8")
        kern = t.split("## Kernaussage", 1)[1].split("\n## ", 1)[0].strip()
        gr = [dict(src="data:image/svg+xml;base64," + base64.b64encode((out / f).read_bytes()).decode(), alt=alt)
              for f, alt in (("a5_ergebnis.svg", "Jahresergebnis: Plan gegen Ist 2019–2025"),
                             ("a5_liquiditaet.svg", "Finanzmittelbestand: Prognosen der Pläne gegen den tatsächlichen Bestand"))
              if (out / f).exists()]
        H.append(dict(id="A5", titel="A5 – " + t.splitlines()[0].split("–", 1)[1].strip(), datei="analysen/hauptbefunde/A5_TREFFSICHERHEIT.md",
                      kernaussage=kern, grafiken=gr))
    return d


def schulden_sv():
    """Analysen T10 Verbindlichkeiten, Rücklagen, Sondervermögen (analysen/verbindlichkeiten_ruecklagen/out/t10_atlas.json),
    unverändert übernommen; dazu die Berichte V1–V4 als Markdown für den eigenen Bereich „Schulden & Rücklagen“."""
    d = ROOT / "analysen" / "verbindlichkeiten_ruecklagen"
    f = d / "out" / "t10_atlas.json"
    if not f.exists():
        return None
    out = json.loads(f.read_text(encoding="utf-8"))
    out["berichte"] = {k: (d / n).read_text(encoding="utf-8") for k, n in
                       (("v1", "V1_VERBINDLICHKEITEN_RUECKLAGEN.md"), ("v2", "V2_SONDERVERMOEGEN.md"),
                        ("v3", "V3_SCHULDENDIENST_VE.md"), ("v4", "V4_EIGENKAPITAL.md")) if (d / n).exists()}
    return out


def konnexitaet():
    """Auswertung T12 Konnexität (analysen/konnexitaet/out/konnexitaet_atlas.json), unverändert übernommen;
    Abschnitt A6 der Haushaltslage."""
    f = ROOT / "analysen" / "konnexitaet" / "out" / "konnexitaet_atlas.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def faktencheck_bericht(rel, titel):
    """Faktencheck-Blöcke (Abgleich mit dem Vorbericht) aus einem Bericht in analysen/ – Überblickstabelle und Einzelblöcke
    je Abschnitt; Text unverändert (Markdown)."""
    f = ROOT / rel
    if not f.exists():
        return None
    zeilen = f.read_text(encoding="utf-8").splitlines()
    bloecke, uebersicht, abschnitt, haupt, i = [], None, "", "", 0
    while i < len(zeilen):
        z = zeilen[i]
        if z.startswith("### "):
            abschnitt = haupt + " – " + z[4:].strip()
        if z.startswith("## "):
            abschnitt = haupt = z[3:].strip()
            if "Faktencheck im Überblick" in z:
                j = i + 1
                while j < len(zeilen) and not zeilen[j].startswith("## "):
                    j += 1
                uebersicht = "\n".join(zeilen[i + 1:j]).strip()
                i = j
                continue
        if re.match(r"^\*\*Faktencheck\*\*", z):
            j, teil = i + 1, []
            while j < len(zeilen) and (not zeilen[j].strip() or zeilen[j].startswith(("- ", "  "))):
                teil.append(zeilen[j])
                j += 1
            bloecke.append(dict(abschnitt=abschnitt, md="\n".join(teil).strip()))
            i = j
            continue
        i += 1
    return dict(titel=titel, datei=rel, uebersicht=uebersicht, bloecke=bloecke)


def vorjahr(con27):
    """Jahresvergleich 2026/2027 aus db/haushalt_2026.sqlite (Beschluss + 1. Nachtrag) und der 2027-DB.
    Ergebnisplan: Gesamtzeilen 9/17/18/22 und Produkt-Ergebnis (Zeile 25). Stellenplan und Anl. 2–4 2026 sind
    noch nicht geprüft und werden nicht exportiert."""
    f26 = ROOT / "db" / "haushalt_2026.sqlite"
    if not f26.exists():
        return None, {}, []
    c26 = sqlite3.connect(f26)
    def werte(con, ebene, zeilen):
        out = {}
        for key, z, pos, j, art, v, dok, s in con.execute(f"""
                SELECT {"produkt_nr" if ebene == "produkt" else "'gesamt'"}, zeile_nr, position, jahr, art, betrag_eur,
                       dokument_id, seite FROM wert
                WHERE ebene=? AND plan='Ergebnisplan' AND anlage_zeile_id IS NULL AND sachkonto IS NULL
                  AND zeile_nr IN ({",".join("?" * len(zeilen))})""", (ebene, *zeilen)):
            e = out.setdefault((key, z), dict(pos=pos.split(" (")[0].split(" Produkt :")[0]))
            e.setdefault(f"{j} {art}", (v, dok, s))
        return out
    nt = {}
    for ab, teil, pr, d in c26.execute("""SELECT abschnitt, teil, produkt_nr, differenz FROM planaenderung
                                          WHERE stand_neu='Nachtrag1' AND zeilentyp='Detail' AND abschnitt='Ergebnisplan'"""):
        nt[pr] = nt.get(pr, 0) + (d if teil == "Erträge" else -d)
    nt_ges = {9: sum(r[0] for r in c26.execute("SELECT differenz FROM planaenderung WHERE stand_neu='Nachtrag1' AND zeilentyp='Summe' AND teil='Erträge'")),
              17: sum(r[0] for r in c26.execute("SELECT differenz FROM planaenderung WHERE stand_neu='Nachtrag1' AND zeilentyp='Summe' AND teil='Aufwendungen'"))}
    nt_ges[18] = nt_ges[22] = nt_ges[9] - nt_ges[17]
    def zeile(key, z, w26, w27, d):
        g = lambda w, k: w.get(k, (None, None, None))
        e24, b26, f27 = g(w26, "2024 Ergebnis"), g(w26, "2026 Ansatz"), g(w26, "2027 Finanzplanung")
        v26, p27 = g(w27, "2026 Ansatz"), g(w27, "2027 Ansatz")
        nn = None if b26[0] is None else round(b26[0] + (d or 0), 2)
        return dict(key=key, z=z, pos=(w26 or w27).get("pos"), e24=e24[0], b26=b26[0], nt=d, n26=nn, v26=v26[0],
                    f27=f27[0], p27=p27[0], ok=None if nn is None or v26[0] is None else abs(nn - v26[0]) < 0.5,
                    b=[b26[1], b26[2]], b27=[p27[1], p27[2]])
    g26, g27 = werte(c26, "gesamt", (9, 17, 18, 22)), werte(con27, "gesamt", (9, 17, 18, 22))
    gesamt = [zeile("gesamt", z, g26.get(("gesamt", z), {}), g27.get(("gesamt", z), {}), nt_ges[z]) for z in (9, 17, 18, 22)]
    p26, p27 = werte(c26, "produkt", (25,)), werte(con27, "produkt", (25,))
    prod = [zeile(pr, 25, p26.get((pr, 25), {}), p27.get((pr, 25), {}), nt.get(pr))
            for pr in sorted({k[0] for k in p26} | {k[0] for k in p27})]
    nach = [dict(ab=a, teil=t, bkz=b, pr=p, kto=k, m=m, txt=e, alt=x, neu=y, diff=d, s=s) for a, t, b, p, k, m, e, x, y, d, s in
            c26.execute("""SELECT abschnitt, teil, budget_kz, produkt_nr, sachkonto, massnahme_nr, erlaeuterung, betrag_alt,
                                  betrag_neu, differenz, seite FROM planaenderung WHERE stand_neu='Nachtrag1' AND zeilentyp='Detail'
                           ORDER BY rowid""")]
    doks = {d: dict(titel=t, url=u, seiten=s, stand=st) for d, t, u, s, st in
            c26.execute("SELECT dokument_id, titel, quelle_url, seiten, stand FROM dokument WHERE dokument_id IN ('HH2026_T1','HH2026_NT1')")}
    zit = {("HH2026_T1", r["b"][1]) for r in gesamt + prod if r["b"][1]} | {("HH2026_NT1", n["s"]) for n in nach}
    z = ROOT / "analysen" / "personal" / "zeitreihe" / "ergebnis"  # zitierte 2026-Seiten der Stellen-Zeitreihe (T4)
    for f, d, sp in (("stellen_gesamt_zeitreihe.csv", "dokument_id", "seite"), ("stellen_produkt_zeitreihe.csv", "dokument_id_2026", "seite_tsp_2026")):
        if (z / f).exists():
            for r in csv.DictReader(open(z / f, encoding="utf-8"), delimiter=";"):
                for col in (sp, "seite_tep_2026"):
                    if r[d] == "HH2026_T1" and r.get(col):
                        zit.add((r[d], int(r[col])))
    seiten = [r for r in c26.execute("SELECT dokument_id, seite, text FROM seite WHERE verfahren='pdfplumber' AND dokument_id IN ('HH2026_T1','HH2026_NT1') ORDER BY 1,2")
              if (r[0], r[1]) in zit]
    return dict(gesamt=gesamt, produkte=prod, nachtrag=nach), doks, seiten


def langfrist():
    """Langfristige Gesamtreihen (H4–H6): Plan-Ist und wandernde Finanzplanung der Gesamtzeilen 9/17/18/22
    (data/zeitreihe, scripts/zeitreihe.py) und Eckwerte der Jahresabschlüsse 2023/2024 (data/ja, scripts/extract_ja.py).
    Zitierte Seiten der Pläne 2024–2026 werden mit exportiert, damit die Belege im Atlas aufgehen."""
    zd, jf = ROOT / "data" / "zeitreihe", ROOT / "data" / "ja" / "ja_eckwerte.csv"
    if not (zd / "plan_ist.csv").exists():
        return None, {}, []
    lies = lambda f: list(csv.DictReader(open(f, encoding="utf-8"), delimiter=";")) if f.exists() else []
    bel = lambda t: (lambda m: [m.group(1), int(m.group(2))] if m else None)(re.match(r"(\S+) S\. (\d+)$", t or ""))
    zz = ("9", "17", "18", "22")
    pi = [dict(z=int(r["zeile_nr"]), pos=r["position"], j=int(r["jahr"]), a0=_zahl(r["ansatz_planjahr"]), b0=bel(r["beleg_ansatz_planjahr"]),
               a1=_zahl(r["ansatz_lt_folgeplan"]), b1=bel(r["beleg_ansatz_folgeplan"]), e=_zahl(r["ergebnis_lt_plan"]),
               be=bel(r["beleg_ergebnis"]), ja=_zahl(r["ist_lt_jahresabschluss"]), bja=r["beleg_jahresabschluss"] or None)
          for r in lies(zd / "plan_ist.csv") if r["ebene"] == "gesamt" and r["zeile_nr"] in zz]
    fp = []
    for r in lies(zd / "fp_wandernd.csv"):
        if r["plan"] == "Ergebnisplan" and r["ebene"] == "gesamt" and r["zeile_nr"] in zz:
            w = [[int(k[5:]), _zahl(v), bel(r["beleg_hh" + k[5:]])] for k, v in r.items() if k.startswith("lt_hh") and v != ""]
            fp.append(dict(z=int(r["zeile_nr"]), pos=r["position"], ziel=int(r["zieljahr"]), w=w))
    ja = [dict(j=int(r["ja_jahr"]), rw=r["rechenwerk"], ab=r["abschnitt"], pos=r["position"], sp=r["spalte"], v=_zahl(r["betrag_eur"]),
               b=f"{r['dokument_id']} S. {r['seite']}") for r in lies(jf)]
    zit = {tuple(b) for r in pi for b in (r["b0"], r["b1"], r["be"]) if b} | {tuple(x[2]) for r in fp for x in r["w"] if x[2]}
    t4 = ROOT / "analysen" / "personal" / "zeitreihe" / "ergebnis"  # T4-Langreihe (#111): zitierte Planseiten
    for r in lies(t4 / "stellen_gesamt_lang.csv"):
        zit |= {tuple(b) for k, v in r.items() if k.startswith("beleg_") and (b := bel(v))}
    zit |= {(r["quelle"], int(r["seite_oder_zeile"])) for r in lies(t4 / "personalbudget_lang.csv") if r["beleg_art"] == "Seite" and r["quelle"].startswith("HH")}
    zit |= {(r["plan"], int(r["seite"])) for r in lies(t4 / "finanzplanung_wandernd.csv")}
    jz = ROOT / "analysen" / "jugendhilfe" / "out" / "jugendhilfe_atlas.json"  # T3: zitierte Planseiten der Zeitreihen
    if jz.exists():
        for h in json.loads(jz.read_text(encoding="utf-8")).get("zeitreihen", {}).get("hilfearten", []):
            zit |= {(p["dok"], int(p["seite"])) for p in h.get("punkte", []) if str(p.get("seite", "")).isdigit()}
    for r in csv.DictReader(open(ROOT / "analysen" / "jugendhilfe" / "out" / "je_einwohner.csv", encoding="utf-8")) if (ROOT / "analysen" / "jugendhilfe" / "out" / "je_einwohner.csv").exists() else []:
        zit |= {tuple(b) for k in ("einwohner_beleg", "zuschuss07_beleg") if (b := bel(r[k]))}
    pl = ROOT / "analysen" / "jugendhilfe" / "out" / "plausibilitaet_je_fall.csv"
    for r in csv.DictReader(open(pl, encoding="utf-8")) if pl.exists() else []:
        zit |= {tuple(b) for k in ("beleg_2016", "beleg_2020", "beleg_2025") if (b := bel(r[k]))}
    for r in lies(ROOT / "analysen" / "aufgabenart" / "freiwillig" / "normierung.csv"):  # T5 Normierung: zitierte Planseiten
        zit |= {(r["dokument_id"], int(r[k])) for k in ("seite_menge", "seite_zuschuss") if r[k].isdigit()}
    doks, seiten = {}, []
    for f in sorted((ROOT / "db").glob("haushalt_20*.sqlite")):
        c = sqlite3.connect(f)
        ids = {d for d, _ in zit} & {r[0] for r in c.execute("SELECT dokument_id FROM dokument WHERE geladen=1")}  # nur Dokumente mit Seitentext
        if not ids:
            continue
        ph = ",".join("?" * len(ids))
        doks.update({d: dict(titel=t, url=u, seiten=s, stand=st) for d, t, u, s, st in
                     c.execute(f"SELECT dokument_id, titel, quelle_url, seiten, stand FROM dokument WHERE dokument_id IN ({ph})", tuple(ids))})
        seiten += [r for r in c.execute(f"SELECT dokument_id, seite, text FROM seite WHERE verfahren='pdfplumber' AND dokument_id IN ({ph}) ORDER BY 1,2",
                                        tuple(ids)) if (r[0], r[1]) in zit]
    return dict(plan_ist=pi, fp=fp, ja=ja), doks, seiten


def berichte_md():
    """Berichte der Analyse-Threads als Markdown (analysen/**/*.md, docs/06_RECHTSGRUNDLAGEN.md), unverändert; eingebundene
    SVG-Grafiken als data-URI. Der Atlas zeigt sie als eigene Seite (#b-<Pfad>) statt auf GitHub zu verweisen."""
    import base64
    out = {}
    for f in sorted(list((ROOT / "analysen").rglob("*.md")) + [ROOT / "docs" / "06_RECHTSGRUNDLAGEN.md"]):
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        def bild(m):
            g = (f.parent / m.group(2)).resolve()
            if g.suffix == ".svg" and g.exists() and ROOT in g.parents:
                return f"![{m.group(1)}](data:image/svg+xml;base64,{base64.b64encode(g.read_bytes()).decode()})"
            return m.group(0)
        out[str(f.relative_to(ROOT))] = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", bild, t)
    return out


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    q = lambda sql, *a: con.execute(sql, a).fetchall()

    dokumente = {d: dict(titel=t, url=u, seiten=s, stand=st) for d, t, u, s, st in
                 q("SELECT dokument_id, titel, quelle_url, seiten, stand FROM dokument WHERE geladen=1")}
    budgets = [dict(kz=k, bez=b, art=a, roh=r, seite=s) for k, b, a, r, s in
               q("SELECT budget_kz, bezeichnung, art, zuordnung_roh, seite FROM budget ORDER BY art, budget_kz")]
    amt_prod = {}
    for k, p in q("""SELECT bp.budget_kz, bp.produkt_nr FROM budget_produkt bp ORDER BY bp.produkt_nr"""):
        amt_prod.setdefault(k, []).append(p)
    for b in budgets:
        if b["art"] != "Fachbudget":
            b["produkte"] = amt_prod.get(b["kz"], [])

    info = {}
    for nr, titel, text, s1, s2 in q("""SELECT b.schluessel, t.titel, t.text, t.seite_von, t.seite_bis FROM textabschnitt t
                                        JOIN textabschnitt_bezug b ON b.abschnitt_id=t.abschnitt_id WHERE b.ebene='produkt'
                                        ORDER BY t.abschnitt_id"""):
        info.setdefault(nr, []).append([titel, text, s1])
    produkte = [dict(nr=p, bez=b, th=t, ver=v, vbe=e, rbg=r, s1=s1, s2=s2, info=info.get(p, []))
                for p, b, t, v, e, r, s1, s2 in
                q("""SELECT produkt_nr, bezeichnung, budget_kz, verantwortung, personaleinsatz_vbe, rechtsbindungsgrad,
                            seite_von, seite_bis FROM produkt ORDER BY produkt_nr""")]

    # Planzeilen: eine Druckzeile = ein Datensatz mit Werten je Jahr
    zeilen, idx = [], {}
    for plan, ebene, th, pr, kto, ber, znr, pos, dok, s, j, art, v in q("""
            SELECT plan, ebene, budget_kz, produkt_nr, sachkonto, bereich, zeile_nr, position, dokument_id, seite,
                   jahr, art, betrag_eur FROM wert
            WHERE anlage_zeile_id IS NULL AND planstand='Vorlage'
            ORDER BY dokument_id, seite, wert_id"""):
        key = (plan if plan != "VE" else "Finanzplan", ebene, th, pr, kto, ber, znr, dok, s)
        if key not in idx:
            idx[key] = len(zeilen)
            zeilen.append(dict(plan=key[0], ebene=ebene, th=th, pr=pr, kto=kto, ber=ber, z=znr, pos=pos, dok=dok, s=s, w={}))
        z = zeilen[idx[key]]
        if plan == "VE":
            z.setdefault("ve", {})[str(j) if art == "Fälligkeit" else "VE"] = v
        else:
            z["w"][str(j)] = v

    anlagen = []
    werte = {}
    for zid, j, art, v in q("SELECT anlage_zeile_id, jahr, art, betrag_eur FROM wert WHERE anlage_zeile_id IS NOT NULL"):
        werte.setdefault(zid, {})[str(j)] = v
    # E-010: Gemeinde je Anlagenzeile (beste Fundstelle) und Standort je Produkt
    ort = {i: dict(g=g, o=o) for i, g, o in q("SELECT objekt_id, gemeinde, orte FROM v_ort_objekt WHERE objekt_typ='anlage_zeile'")}
    standort = {i: g for i, g in q("SELECT objekt_id, gemeinde FROM v_ort_objekt WHERE objekt_typ='produkt'")}
    for zid, anl, kon, bez, bem, pr, kto, m, typ, dok, s in q("""
            SELECT zeile_id, anlage, kontext, bezeichnung, bemerkung, produkt_nr, sachkonto, massnahme_nr, zeilentyp,
                   dokument_id, seite FROM anlage_zeile ORDER BY zeile_id"""):
        anlagen.append(dict(id=zid, anl=anl, kon=kon, bez=bez, bem=bem, pr=pr, kto=kto, m=m, typ=typ, dok=dok, s=s,
                            w=werte.get(zid, {}), ort=ort.get(str(zid))))

    stellen = []
    st = {}
    for sid, dok, s, ber, art_st, org, orgb, grp, fkt, eg, j, art, n, typ, hw in q("""
            SELECT stelle_id, dokument_id, seite, bereich, stellenart, organisation, organisation_bez, gruppe, funktion,
                   besoldung_eg, jahr, art, anzahl, zeilentyp, hinweis FROM stelle ORDER BY stelle_id"""):
        # die drei Spalten einer Druckzeile wieder zusammenführen
        # (aufeinanderfolgende stelle_id; gleich lautende Druckzeilen bleiben getrennt)
        key, spalte = (dok, s, ber, art_st, org, grp, fkt, eg, typ, hw), f"{art} {j}"
        if not stellen or st.get("key") != key or spalte in stellen[-1]["w"]:
            st["key"] = key
            stellen.append(dict(dok=dok, s=s, ber=ber, art=art_st, pr=org, grp=grp, f=fkt, eg=eg, typ=typ, hw=hw, w={}))
        stellen[-1]["w"][spalte] = n

    kennzahlen = {}
    for dok, s, pr, tab, k, j, art, v, ein, roh in q("""SELECT dokument_id, seite, produkt_nr, tabelle, kennzahl, jahr, art, wert,
                                                           einheit, roh FROM kennzahl ORDER BY rowid"""):
        key = (pr or "", tab, k, s)
        e = kennzahlen.setdefault(key, dict(pr=pr, tab=tab, k=k, ein=ein, dok=dok, s=s, w={}))
        e["w"].setdefault(str(j), v)

    aenderungen = [dict(ab=a, teil=t, pr=p, kto=k, m=m, txt=e, alt=x, neu=y, diff=d, typ=z, s=s) for a, t, p, k, m, e, x, y, d, z, s in
                   q("""SELECT abschnitt, teil, produkt_nr, sachkonto, massnahme_nr, erlaeuterung, betrag_alt, betrag_neu,
                               differenz, zeilentyp, seite FROM planaenderung ORDER BY rowid""")]
    gemeinden = [dict(g=g, m=m, j=j, art=a, v=v, s=s) for g, m, j, a, v, s in
                 q("SELECT gemeinde, merkmal, jahr, art, wert, seite FROM gemeinde_wert")]
    pruefung = [dict(art=a, bezug=b, befund=f, erg=e, dok=d, s=s) for a, b, f, e, d, s in
                q("SELECT pruef_art, bezug, befund, ergebnis, dokument_id, seite FROM pruefung")]

    for pr in produkte:
        pr["ort"] = standort.get(pr["nr"])
    # Einstufung Pflicht/freiwillig (T5) – Einstufung, kein Fakt der Quelle; Beträge rechnet die Seite aus den Planzeilen
    aufgaben = [dict(eb=e, key=k, kat=ka, rg=rg, bg=bg, q=qu, sp=sp, qs=qs, si=si, block=bl, kz=kz, sum=su, zid=zid)
                for e, k, ka, rg, bg, qu, sp, qs, si, bl, kz, su, zid in
                q("""SELECT ebene, schluessel, kategorie, rechtsgrundlage, begruendung, quelle, spielraum, querschnitt,
                            sicherheit, block, kennzeichnung, in_summe_gestaltbar, anlage_zeile_id FROM aufgabenart
                     ORDER BY block, ebene DESC, schluessel""")]
    vj, doks26, seiten26 = vorjahr(con)
    dokumente.update(doks26)
    lf, doks_lf, seiten_lf = langfrist()
    for d, v in doks_lf.items():
        dokumente.setdefault(d, v)
    seiten26 = seiten26 + [r for r in seiten_lf if (r[0], r[1]) not in {(x[0], x[1]) for x in seiten26}]
    daten = dict(vorjahr=vj, langfrist=lf, stand="Vorlage BV 062/2026 (Kreistag 09.12.2026)", jahre=JAHRE, dokumente=dokumente,
                 budgets=budgets, produkte=produkte, zeilen=zeilen, anlagen=anlagen, stellen=stellen,
                 kennzahlen=list(kennzahlen.values()), aenderungen=aenderungen, gemeinden=gemeinden, pruefung=pruefung,
                 aufgaben=aufgaben, personal=personal(), jugend=jugendhilfe(), leuna=leuna(), freiwillig=freiwillig(), freiwillig_zusatz=freiwillig_zusatz(), bericht=bericht(), hauptbefunde=hauptbefunde(), schulden=schulden_sv(), konnex=konnexitaet(), transfer_orte=transfer_orte(), einrichtungen=einrichtungen(),
                 faktencheck=dict(personal=faktencheck_bericht("analysen/personal/BERICHT.md", "Stellenplan und Personal (T4)"),
                                  jugendhilfe=faktencheck_bericht("analysen/jugendhilfe/BERICHT.md", "Jugendhilfe (T3)")))
    (out / "daten.json").write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
    seiten = q("""SELECT dokument_id, seite, text FROM seite WHERE verfahren='pdfplumber' AND length(trim(text)) > 0
                  ORDER BY dokument_id, seite""") + seiten26
    ber = berichte_md()
    (out / "berichte.json").write_text(json.dumps(ber, ensure_ascii=False, separators=(",", ":")))
    daten["berichte_pfade"] = sorted(ber)  # Atlas verlinkt nur Berichte, die es auch zeigt (Hinweis P zu #131)
    (out / "daten.json").write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
    (out / "seiten.json").write_text(json.dumps(seiten, ensure_ascii=False, separators=(",", ":")))
    # Datenversion automatisch (QA M5): index.html aus dashboard/ mit frischer DV daneben schreiben, damit der Browser
    # daten.json/seiten.json/berichte.json neu lädt. DV aus Umgebung DV= oder Zeitstempel Berlin JJJJ-MM-TT-HHMM.
    # Der veröffentlichte Stand ist dashboard/index.html bis auf die Zeile const DV.
    dv = os.environ.get("DV") or datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Berlin")).strftime("%Y-%m-%d-%H%M")
    html, n = re.subn(r'const DV="[^"]*";', f'const DV="{dv}";', (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8"), count=1)
    if n != 1:
        raise SystemExit("dashboard/index.html: Zeile const DV=… nicht gefunden")
    (out / "index.html").write_text(html, encoding="utf-8")
    print("index.html mit Datenversion", dv)
    for f in ("daten.json", "seiten.json"):
        print(f, round((out / f).stat().st_size / 1e6, 2), "MB")
    print(f"{len(zeilen)} Planzeilen, {len(anlagen)} Anlagenzeilen, {len(stellen)} Stellenzeilen, {len(kennzahlen)} Kennzahlen")


if __name__ == "__main__":
    main(sys.argv[1])
