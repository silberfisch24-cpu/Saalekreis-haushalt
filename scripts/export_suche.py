"""Export der Datenbank für die Suchoberfläche (statische Seite ohne Kommandozeile).

Schreibt zwei JSON-Dateien in <outdir>:
  daten.json   Struktur und Zahlen: Teilhaushalte, Ämter, Produkte (inkl. Produktinfos), Planzeilen mit
               Zeitreihe 2025–2030 und VE, Anlagenzeilen, Stellen, Kennzahlen, Änderungen zum Entwurf, Prüfungen
               sowie (nur lesend aus analysen/) Personal je Amt/Produkt (Auswertung T4), Schwerpunkt Jugendhilfe (Auswertung T3)
               Wirkungsmodell Leuna/Kreisumlage (Auswertung T7) freiwillige Leistungen (Einstufung T5) Textbausteine je Ebene (T8), Hauptbefunde (T9) und Faktencheck-Blöcke
               der Berichte Personal (T4) und Jugendhilfe (T3)
  seiten.json  Seitentexte (Textebene der PDFs, ohne OCR-Hilfsfassung) für die Volltextsuche

Jede Zahl behält ihren Beleg (dokument_id, seite).
Aufruf (Repo-Root, nach build_db.py): python3 -I scripts/export_suche.py <outdir>
"""
import csv, json, pathlib, re, sqlite3, sys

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
    return dict(amt=lies("amt_2027.csv"), produkt=lies("produkt_2027.csv"), aend=lies("stellen_aenderungen_2027.csv"),
                befristet=lies("befristet_projekt_2027.csv"))


def jugendhilfe():
    """Auswertung T3 (analysen/jugendhilfe/out/jugendhilfe_atlas.json), unverändert übernommen."""
    f = ROOT / "analysen" / "jugendhilfe" / "out" / "jugendhilfe_atlas.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def leuna():
    """Auswertung T7 (analysen/leuna_kreisumlage): Wirkungsmodell und Belegliste; nichts davon geht in die Faktentabellen."""
    d = ROOT / "analysen" / "leuna_kreisumlage"
    if not (d / "wirkungsmodell.json").exists():
        return None
    m = json.loads((d / "wirkungsmodell.json").read_text(encoding="utf-8"))
    m["belege"] = {r["nr"]: dict(r, wert=_zahl(r["wert"]), seite=int(r["seite"]) if r["seite"].isdigit() else r["seite"])  # Normzitat (z. B. „§ 11 Abs. 3“) statt Seite
                   for r in csv.DictReader(open(d / "belege.csv", encoding="utf-8"))}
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
    return dict(faktencheck=fc, zusatz=lies(d / "freiwillig" / "analyse_zusatz.csv", "|"), kultur=kultur,
                verteilung=dict(gemeinden=gem, nachweis=nachweis),
                # Zeitreihe Leistungen an/für Gemeinden (T5): Summen nur über zeitreihe=ja und zaehlt_in_summe=ja
                transfer=lang("gemeinde_transfer.csv"), gemeinde_jahr=lang("gemeinde_jahr.csv"),
                ausreisser=lang("gemeinde_ausreisser.csv"))


def bericht():
    """Textbausteine T8 je Ebene (analysen/gesamtbericht/out/bericht_atlas.json), unverändert übernommen."""
    f = ROOT / "analysen" / "gesamtbericht" / "out" / "bericht_atlas.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def hauptbefunde():
    """Hauptbefund-Analysen T9 (analysen/hauptbefunde/out/hauptbefunde_atlas.json), unverändert übernommen."""
    f = ROOT / "analysen" / "hauptbefunde" / "out" / "hauptbefunde_atlas.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def schulden_sv():
    """Analysen T10 Verbindlichkeiten, Rücklagen, Sondervermögen (analysen/verbindlichkeiten_ruecklagen/out/t10_atlas.json),
    unverändert übernommen; dazu die Berichte V1/V2 als Markdown für den eigenen Bereich „Schulden & Rücklagen“."""
    d = ROOT / "analysen" / "verbindlichkeiten_ruecklagen"
    f = d / "out" / "t10_atlas.json"
    if not f.exists():
        return None
    out = json.loads(f.read_text(encoding="utf-8"))
    out["berichte"] = {k: (d / n).read_text(encoding="utf-8") for k, n in
                       (("v1", "V1_VERBINDLICHKEITEN_RUECKLAGEN.md"), ("v2", "V2_SONDERVERMOEGEN.md")) if (d / n).exists()}
    return out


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
    daten = dict(stand="Vorlage BV 062/2026 (Kreistag 09.12.2026)", jahre=JAHRE, dokumente=dokumente,
                 budgets=budgets, produkte=produkte, zeilen=zeilen, anlagen=anlagen, stellen=stellen,
                 kennzahlen=list(kennzahlen.values()), aenderungen=aenderungen, gemeinden=gemeinden, pruefung=pruefung,
                 aufgaben=aufgaben, personal=personal(), jugend=jugendhilfe(), leuna=leuna(), freiwillig=freiwillig(), freiwillig_zusatz=freiwillig_zusatz(), bericht=bericht(), hauptbefunde=hauptbefunde(), schulden=schulden_sv(),
                 faktencheck=dict(personal=faktencheck_bericht("analysen/personal/BERICHT.md", "Stellenplan und Personal (T4)"),
                                  jugendhilfe=faktencheck_bericht("analysen/jugendhilfe/BERICHT.md", "Jugendhilfe (T3)")))
    (out / "daten.json").write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
    seiten = q("""SELECT dokument_id, seite, text FROM seite WHERE verfahren='pdfplumber' AND length(trim(text)) > 0
                  ORDER BY dokument_id, seite""")
    (out / "seiten.json").write_text(json.dumps(seiten, ensure_ascii=False, separators=(",", ":")))
    for f in ("daten.json", "seiten.json"):
        print(f, round((out / f).stat().st_size / 1e6, 2), "MB")
    print(f"{len(zeilen)} Planzeilen, {len(anlagen)} Anlagenzeilen, {len(stellen)} Stellenzeilen, {len(kennzahlen)} Kennzahlen")


if __name__ == "__main__":
    main(sys.argv[1])
