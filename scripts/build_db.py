"""Baut db/haushalt.sqlite (Schema 0.2) aus den Extrakten in data/hh2027/ und den Original-PDFs.

Aufruf (Repo-Root): python3 -I scripts/build_db.py
Voraussetzung: python3 -I scripts/extract_2027.py (erzeugt data/hh2027/*)

Inhalt:
  - Dokumente zu BV 062/2026 (HH 2027) vollständig; alle übrigen Quellen aus raw/pdf und raw/text werden nur
    REGISTRIERT (geladen = 0). Eine Datenaufnahme der Vorjahre erfolgt erst nach Freigabe durch Christian.
  - Seitentexte aller 2027er PDFs (+ OCR-Hilfsfassung für Scan-Seiten, falls vorhanden)
  - Werte (Ergebnis-/Finanzpläne, VE, Anlagen), Stellenplan, Kennzahlen, Produktinfos, Gemeindedaten,
    Änderungsliste Entwurf → Beschlussvorlage (Anl. 2) inkl. abgeleiteter Entwurfswerte
  - Ergebnis der Plausibilitätsprüfungen (tests/test_plausibilitaet.py) in Tabelle pruefung

Der Prototyp 0.1 (Vorbericht-Teiltexte aus Drive) ist in scripts/build_db_v01_prototyp.py archiviert.
"""
import csv, json, pathlib, re, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from hhlib import page_texts, sha256  # noqa: E402

DB = ROOT / "db" / "haushalt.sqlite"
D = ROOT / "data" / "hh2027"
PLANJAHR, PLANSTAND = 2027, "Beschlussvorlage"


def rows(name):
    with open(D / name, newline="") as fh:
        yield from csv.DictReader(fh)


def n(x):
    return None if x in (None, "") else x


def f(x):
    return None if x in (None, "") else float(x)


def load_dokumente(con):
    for r in csv.DictReader(open(ROOT / "data" / "dokumente_2027.csv")):
        p = ROOT / r["datei"]
        texts = page_texts(p)
        leer = sum(1 for t in texts if len(t.strip()) < 30)
        ebene = "scan" if leer == len(texts) else ("teilweise" if leer > 0 else "pdf")
        con.execute("""INSERT INTO dokument (dokument_id,haushaltsjahr,stand,dokumentart,titel,vorlage_nr,sitzung,quelle_url,
                       datei,sha256,seiten,textebene,vollstaendig,geladen,hinweis) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1,1,?)""",
                    (r["dokument_id"], int(r["haushaltsjahr"]), r["stand"], r["dokumentart"], r["titel"], r["vorlage_nr"],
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
    known = {r["datei"] for r in csv.DictReader(open(ROOT / "data" / "dokumente_2027.csv"))}
    for sub, mf in (("pdf", ROOT / "raw" / "pdf" / "MANIFEST.csv"), ("text", ROOT / "raw" / "text" / "MANIFEST.csv")):
        if not mf.exists():
            continue
        for r in csv.DictReader(open(mf)):
            datei = f"raw/{sub}/{r['datei']}"
            if datei in known:
                continue
            st = r.get("stand", "")
            stand = next((s for s in ("Nachtrag1", "Nachtrag2", "Entwurf", "Beschluss") if s in st), "Sonstiges")
            if "Beschlussvorlage" in st:
                stand = "Beschlussvorlage"
            did = "REG_" + re.sub(r"\W+", "_", pathlib.Path(r["datei"]).stem)
            seiten = re.match(r"\d+", r.get("seiten", "") or "")
            con.execute("""INSERT OR IGNORE INTO dokument (dokument_id,haushaltsjahr,stand,dokumentart,titel,vorlage_nr,datei,
                           sha256,seiten,textebene,vollstaendig,geladen,hinweis) VALUES (?,?,?,?,?,?,?,?,?,?,1,0,?)""",
                        (did, int(r["haushaltsjahr"]), stand, "Textfassung" if sub == "text" else "PDF",
                         r.get("dokument") or r["datei"], r.get("vorlage") or None, datei, r["sha256"],
                         int(seiten.group()) if seiten else None, "text" if sub == "text" else None,
                         "nur registriert – Datenaufnahme Vorjahre noch nicht freigegeben"))


def load_struktur(con):
    prods = list(rows("produkte.csv"))
    info = [json.loads(l) for l in open(D / "produktinfo.jsonl")]
    by = {}
    for x in info:
        by.setdefault((x["produkt_nr"], x["abschnitt"]), x)
    budgets = {}
    for p in prods:
        budgets.setdefault(p["budget_kz"], (p["budget_bez"], int(p["seite_von"])))
    for kz, (bez, s) in budgets.items():
        con.execute("INSERT INTO budget (budget_kz,haushaltsjahr,bezeichnung,art,dokument_id,seite) VALUES (?,?,?,?,?,?)",
                    (kz, PLANJAHR, bez, "Fachbudget", "HH2027_T1", s))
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
                     re.sub(r"\s+", " ", rb["text"]) if rb else None, "HH2027_T1", int(p["seite_von"]), int(p["seite_bis"])))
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
    for r in rows("plaene.csv"):
        e = r["ebene"]
        schl = {"gesamt": "gesamt", "budget": r["budget_kz"], "produkt": r["produkt_nr"],
                "konto": f"{r['produkt_nr']}.{r['sachkonto']}"}[e]
        if e == "konto":
            konten.setdefault(r["sachkonto"], r["position"])
        con.execute("""INSERT INTO wert (dokument_id,seite,planjahr,planstand,ebene,schluessel,budget_kz,produkt_nr,sachkonto,
                       plan,bereich,zeile_nr,position,jahr,art,betrag_eur) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND, e, schl, n(r["budget_kz"]), n(r["produkt_nr"]),
                     n(r["sachkonto"]), r["plan"], n(r["bereich"]), int(r["zeile_nr"]) if r["zeile_nr"] else None,
                     r["position"], int(r["jahr"]), r["art"], float(r["betrag_eur"])))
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
    # Anlage 2: Änderungsliste + abgeleitete Entwurfswerte (nur geänderte Konten des Ergebnisplans)
    aend = {}
    for r in rows("aenderungen_entwurf.csv"):
        con.execute("""INSERT INTO planaenderung VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, "Entwurf", PLANSTAND, r["abschnitt"], r["teil"],
                     n(r["budget_kz"]), n(r["produkt_nr"]), n(r["sachkonto"]), n(r["massnahme_nr"]), n(r["erlaeuterung"]),
                     float(r["planentwurf"]), float(r["plan_neu"]), float(r["differenz"]), r["zeilentyp"]))
        if r["zeilentyp"] == "Detail" and r["abschnitt"].startswith("Ergebnisplan") and \
                re.fullmatch(r"\d{5}", r["produkt_nr"] or "") and re.fullmatch(r"\d{6}", r["sachkonto"] or ""):
            aend.setdefault((r["produkt_nr"], r["sachkonto"]), []).append(r)
    # Entwurf je Sachkonto = Ansatz 2027 der Vorlage − Σ Änderungen lt. Anl. 2. Anl. 2 nennt Maßnahmebeträge, nicht
    # Kontosummen; deshalb wird der Kontowert abgeleitet. Investitions-/Finanzierungs-/VE-Änderungen bleiben nur in
    # planaenderung (der Teilfinanzplan hat keine Sachkontenebene, eine Kontosumme ist dort nicht ableitbar).
    for (pr, sk), rs in sorted(aend.items()):
        v = con.execute("""SELECT betrag_eur, seite, budget_kz, position FROM wert WHERE planstand=? AND plan='Ergebnisplan'
                           AND ebene='konto' AND anlage_zeile_id IS NULL AND produkt_nr=? AND sachkonto=? AND jahr=?
                           AND art='Ansatz'""",
                        (PLANSTAND, pr, sk, PLANJAHR)).fetchall()
        if len(v) != 1:
            print(f"Entwurf {pr}.{sk}: Konto im Teilergebnisplan der Vorlage nicht gefunden ({len(v)}) – nicht abgeleitet")
            continue
        vorlage, s_v, bkz, pos = v[0]
        diff = sum(float(r["differenz"]) for r in rs)
        mn = ", ".join(sorted({r["massnahme_nr"] for r in rs if r["massnahme_nr"]}))
        con.execute("""INSERT INTO wert (dokument_id,seite,planjahr,planstand,ebene,schluessel,budget_kz,produkt_nr,sachkonto,
                       massnahme_nr,plan,bereich,position,jahr,art,betrag_eur,hinweis) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (rs[0]["dokument_id"], int(rs[0]["seite"]), PLANJAHR, "Entwurf", "konto", f"{pr}.{sk}", bkz, pr, sk, None,
                     "Ergebnisplan", None, pos, PLANJAHR, "Ansatz", round(vorlage - diff, 2),
                     f"abgeleitet: Ansatz Vorlage {vorlage:.2f} (HH2027_T1 S. {s_v}) − Σ Änderungen Anl. 2 {diff:.2f} "
                     f"({len(rs)} Position(en), S. {', '.join(sorted({r['seite'] for r in rs}))}"
                     + (f"; Maßnahmen {mn}" if mn else "") + ")"))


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
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND, r["produkt_nr"], r["tabelle"], int(r["spalte"]),
                     r["kennzahl"], int(r["jahr"]), r["art"], float(r["wert"]), n(r["einheit"]), r["roh"]))
    for r in rows("vorbericht_zeitreihen.csv"):
        con.execute("INSERT INTO kennzahl VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (r["dokument_id"], int(r["seite"]), PLANJAHR, PLANSTAND, None, r["tabelle"], None,
                     r["kennzahl"], int(r["jahr"]), "Vorbericht", float(r["wert"]), r["einheit"], r["roh"]))
    for r in rows("gemeinden_saldo.csv"):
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
    con.execute("INSERT INTO seitensuche(seitensuche) VALUES ('rebuild')")
    con.execute("INSERT INTO textsuche(textsuche) VALUES ('rebuild')")
    con.commit()
    import test_plausibilitaet as T
    ergebnisse = T.alle_pruefungen(con)
    for e in ergebnisse:
        con.execute("INSERT INTO pruefung (pruef_art,bezug,dokument_id,seite,befund,ergebnis,status) VALUES (?,?,?,?,?,?,?)",
                    (e["art"], e["bezug"], e.get("dokument_id"), e.get("seite"), e["befund"], e["ergebnis"],
                     "geklaert" if e["ergebnis"] == "ok" else "offen"))
    con.commit()
    con.execute("VACUUM")
    for t in ("dokument", "seite", "produkt", "konto", "wert", "anlage_zeile", "stelle", "kennzahl", "gemeinde_wert",
              "planaenderung", "textabschnitt", "budget", "budget_produkt", "suchobjekt", "pruefung"):
        print(f"{t:15s}", con.execute(f"SELECT count(*) FROM {t}").fetchone()[0])
    ok = sum(1 for e in ergebnisse if e["ergebnis"] == "ok")
    print(f"Prüfungen: {ok} ok, {len(ergebnisse) - ok} Abweichungen/Befunde")
    con.close()


if __name__ == "__main__":
    main()
