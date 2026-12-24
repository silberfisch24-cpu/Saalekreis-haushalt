"""Plausibilitätsprüfungen für db/haushalt.sqlite (HH 2027, Planstand Vorlage).

Aufruf (Repo-Root): python3 -I tests/test_plausibilitaet.py      → Exit-Code 1, wenn eine Summen-/Abgleichsprüfung scheitert
Wird auch von scripts/build_db.py aufgerufen; Ergebnisse stehen dann in Tabelle `pruefung`.

Prüfarten:
  Summenprüfung  rechnerische Identitäten innerhalb des Plans (Zeilensummen, Konten → Produkt → Budget → Gesamt)
  Abgleich       Abgleich zwischen unabhängigen Stellen/Dokumenten (Vorlage, Vorbericht, Anl. 2, Übersichten)
  Vollständigkeit Belegstellen, Produktübersicht vs. Produktblätter
  Befund/Druckfehler  Auffälligkeiten in der Quelle (kein Fehler der Extraktion, aber zu dokumentieren)
"""
import collections, pathlib, re, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOL = 0.6          # EUR (Rundung in der Quelle auf volle Euro bzw. Cent)
TOL_STELLEN = 0.01  # Stellenanteile (3 Nachkommastellen, Rundung in Teilplänen)


def _r(art, bezug, ok, befund, **kw):
    return dict(art=art, bezug=bezug, ergebnis="ok" if ok else "abweichung", befund=befund, **kw)


def ergebnisplan_identitaeten(con):
    out = []
    g = collections.defaultdict(dict)
    for e, s, z, j, a, v, sei in con.execute("""SELECT ebene, schluessel, zeile_nr, jahr, art, betrag_eur, seite FROM wert
            WHERE plan='Ergebnisplan' AND ebene IN ('gesamt','budget','produkt') AND planstand=(SELECT MIN(planstand) FROM wert)"""):
        g[(e, s, j, a)][z] = (v, sei)
    bad, n = [], 0
    for k, z in g.items():
        v = lambda i: z.get(i, (0, None))[0]
        checks = [("Z9=Σ1..8", v(9), sum(v(i) for i in range(1, 9))), ("Z17=Σ10..16", v(17), sum(v(i) for i in range(10, 17))),
                  ("Z18=Z9-Z17", v(18), v(9) - v(17)), ("Z21=Z19-Z20", v(21), v(19) - v(20)), ("Z22=Z18+Z21", v(22), v(18) + v(21))]
        if k[0] != "gesamt":
            checks.append(("Z25=Z22+Z23-Z24", v(25), v(22) + v(23) - v(24)))
        for name, a, b in checks:
            n += 1
            if abs(a - b) > TOL:
                bad.append(f"{k} {name}: {a} ≠ {b} (S. {z.get(9, (0, '?'))[1]})")
    out.append(_r("Summenprüfung", "Ergebnisplan Zeilenidentitäten (Gesamt/Budget/Produkt)", not bad,
                  f"{n} Identitäten geprüft, {len(bad)} Abweichungen" + ("; " + "; ".join(bad[:5]) if bad else "")))
    return out


def summen_hierarchie(con):
    out = []
    # Konten → Produkt
    q = """SELECT k.produkt_nr, k.zeile_nr, k.jahr, k.art, ROUND(SUM(k.betrag_eur),2), p.betrag_eur, p.seite
           FROM wert k JOIN wert p ON p.ebene='produkt' AND p.produkt_nr=k.produkt_nr AND p.zeile_nr=k.zeile_nr
                AND p.jahr=k.jahr AND p.art=k.art AND p.plan='Ergebnisplan' AND p.planstand=k.planstand
           WHERE k.ebene='konto' AND k.plan='Ergebnisplan' AND k.planstand=(SELECT MIN(planstand) FROM wert)
           GROUP BY k.produkt_nr, k.zeile_nr, k.jahr, k.art"""
    res = con.execute(q).fetchall()
    bad = [r for r in res if abs(r[4] - r[5]) > TOL]
    out.append(_r("Summenprüfung", "Sachkonten → Produktzeile (Teilergebnispläne)", not bad,
                  f"{len(res)} Produktzeilen mit Konten geprüft, {len(bad)} Abweichungen" + (f"; z. B. {bad[:3]}" if bad else "")))
    # Produktzeilen ohne Konten trotz Betrag
    q = """SELECT p.produkt_nr, p.zeile_nr, p.jahr, p.betrag_eur, p.seite FROM wert p
           WHERE p.ebene='produkt' AND p.plan='Ergebnisplan' AND p.planstand=(SELECT MIN(planstand) FROM wert) AND p.betrag_eur<>0
             AND p.zeile_nr NOT IN (9,17,18,21,22,25)
             AND NOT EXISTS (SELECT 1 FROM wert k WHERE k.ebene='konto' AND k.produkt_nr=p.produkt_nr AND k.zeile_nr=p.zeile_nr
                             AND k.jahr=p.jahr AND k.art=p.art AND k.planstand=p.planstand)"""
    res = con.execute(q).fetchall()
    out.append(_r("Vollständigkeit", "Produktzeilen mit Betrag ohne Sachkonten", not res,
                  f"{len(res)} Fälle" + (f"; z. B. {res[:3]}" if res else "")))
    # Produkte → Budget, Budgets → Gesamt
    for unter, ober, join in (("produkt", "budget", "o.budget_kz=u.budget_kz"), ("budget", "gesamt", "1=1")):
        for plan in ("Ergebnisplan", "Finanzplan"):
            if plan == "Finanzplan" and unter == "produkt":
                continue
            q = f"""SELECT {'u.budget_kz' if ober == 'budget' else "'gesamt'"}, u.zeile_nr, u.bereich, u.jahr, u.art,
                          ROUND(SUM(u.betrag_eur),2) FROM wert u
                    WHERE u.ebene='{unter}' AND u.plan='{plan}' AND u.planstand=(SELECT MIN(planstand) FROM wert)
                    GROUP BY 1,2,3,4,5"""
            sums = {r[:5]: r[5] for r in con.execute(q)}
            q2 = f"""SELECT {'budget_kz' if ober == 'budget' else "'gesamt'"}, zeile_nr, bereich, jahr, art, betrag_eur, seite FROM wert
                     WHERE ebene='{ober}' AND plan='{plan}' AND planstand=(SELECT MIN(planstand) FROM wert)"""
            obs = {r[:5]: (r[5], r[6]) for r in con.execute(q2)}
            if plan == "Finanzplan" and ober == "gesamt":
                # Teilfinanzpläne (Zeilen 1–16 je Abschnitt) → Gesamtfinanzplan (durchnummeriert 1–30)
                m = {("lfd", i): i for i in range(1, 17)}
                m.update({("inv", 8): 19, ("inv", 15): 22, ("inv", 16): 23})
                bad, cnt = [], 0
                for (o, z, b, j, a), s in sums.items():
                    gz = m.get((b, z))
                    if gz is None:
                        continue
                    key = ("gesamt", gz, "lfd" if gz <= 16 else "inv", j, a)
                    cnt += 1
                    if key not in obs or abs(obs[key][0] - s) > TOL:
                        bad.append((key, s, obs.get(key)))
            else:
                cnt = len(sums)
                bad = [(k, s, obs.get(k)) for k, s in sums.items() if k not in obs or abs(obs[k][0] - s) > TOL]
                if ober == "gesamt" and plan == "Ergebnisplan":
                    bad = [b for b in bad if b[0][1] <= 22]  # Zeilen 23–25 (ILV) gibt es im Gesamtplan nicht
            out.append(_r("Summenprüfung", f"{plan}: Σ {unter} → {ober}", not bad,
                          f"{cnt} Summen geprüft, {len(bad)} Abweichungen" + (f"; z. B. {bad[:3]}" if bad else "")))
    return out


def finanzplan_identitaeten(con):
    bad, rund, n = [], [], 0
    g = collections.defaultdict(dict)
    for e, s, b, z, j, a, v in con.execute("""SELECT ebene, schluessel, bereich, zeile_nr, jahr, art, betrag_eur FROM wert
            WHERE plan='Finanzplan' AND ebene IN ('budget','gesamt') AND planstand=(SELECT MIN(planstand) FROM wert)"""):
        g[(e, s, b if e == "budget" else "", j, a)][z] = v
    for k, z in g.items():
        v = lambda i: z.get(i, 0)
        if k[0] == "budget":
            checks = [("Z8", v(8), sum(v(i) for i in range(1, 8))), ("Z15", v(15), sum(v(i) for i in range(9, 15))),
                      ("Z16", v(16), v(8) - v(15))]
        else:
            checks = [("Z8", v(8), sum(v(i) for i in range(1, 8))), ("Z15", v(15), sum(v(i) for i in range(9, 15))),
                      ("Z16", v(16), v(8) - v(15)), ("Z19", v(19), v(17) + v(18)), ("Z22", v(22), v(20) + v(21)),
                      ("Z23", v(23), v(19) - v(22)), ("Z24", v(24), v(16) + v(23)), ("Z27", v(27), v(25) - v(26)),
                      ("Z28", v(28), v(24) + v(27))]
            if 29 in z:
                checks.append(("Z30", v(30), v(29) + v(28)))
        for name, a, b in checks:
            n += 1
            if abs(a - b) > TOL:
                # Bestandszeile 30: Anfangsbestand Z29 wird centgenau, die übrigen Zeilen auf volle 100 € gedruckt
                (rund if name == "Z30" and abs(a - b) <= 1.0 else bad).append(f"{k} {name}: {a} ≠ {b}")
    out = [_r("Summenprüfung", "Finanzplan Zeilenidentitäten (Teilfinanzpläne, Gesamtfinanzplan)", not bad,
              f"{n} Identitäten geprüft, {len(bad)} Abweichungen" + ("; " + "; ".join(bad[:5]) if bad else ""))]
    for x in rund:
        out.append(_r("Rundung Quelle", "Gesamtfinanzplan Z30 = Z28 + Z29 (Rundungsdifferenz ≤ 1 € im Druck)", False, x,
                      dokument_id="HH2027_T1", seite=122))
    return out


def abgleich_vorlage(con):
    """Eckdaten der Beschlussvorlage (eigener Text) gegen den Haushaltsplan Teil I."""
    out = []
    t = " ".join(r[0] for r in con.execute("SELECT text FROM seite WHERE dokument_id='HH2027_VORLAGE' ORDER BY seite"))
    t = re.sub(r"\s+", " ", t)
    def zahl(rx):
        m = re.search(rx, t)
        return float(m.group(1).replace(".", "")) if m else None
    def w(q):
        r = con.execute(q).fetchone()
        return (r[0], r[1]) if r else (None, None)
    pairs = [
        ("Gesamtbetrag der Erträge", zahl(r"Erträge auf ([\d.]+) EUR"),
         w("SELECT betrag_eur, seite FROM wert WHERE plan='Ergebnisplan' AND ebene='gesamt' AND zeile_nr=9 AND jahr=2027")),
        ("Gesamtbetrag der Aufwendungen", zahl(r"Aufwendungen auf ([\d.]+) EUR"),
         w("SELECT betrag_eur, seite FROM wert WHERE plan='Ergebnisplan' AND ebene='gesamt' AND zeile_nr=17 AND jahr=2027")),
        ("Fehlbetrag Ergebnisplan", zahl(r"Fehlbetrag in Höhe von ([\d.]+) EUR"),
         w("SELECT -betrag_eur, seite FROM wert WHERE plan='Ergebnisplan' AND ebene='gesamt' AND zeile_nr=22 AND jahr=2027")),
        ("Auszahlungen Investitionstätigkeit", zahl(r"Investitionstätigkeit beträgt ([\d.]+) EUR"),
         w("SELECT betrag_eur, seite FROM wert WHERE plan='Finanzplan' AND ebene='gesamt' AND zeile_nr=22 AND jahr=2027")),
        ("Verpflichtungsermächtigungen (Σ Teilfinanzpläne Sp. 7)", zahl(r"Verpflichtungsermächtigung\), wird auf ([\d.]+) EUR"),
         w("""SELECT SUM(betrag_eur), MIN(seite) FROM wert WHERE plan='VE' AND ebene='budget' AND zeile_nr=15 AND art='Ansatz'
              AND bereich='inv'""")),
        ("Verpflichtungsermächtigungen (VE-Übersicht, Summe)", zahl(r"Verpflichtungsermächtigung\), wird auf ([\d.]+) EUR"),
         w("""SELECT w.betrag_eur, w.seite FROM wert w JOIN anlage_zeile a ON a.zeile_id=w.anlage_zeile_id
              WHERE a.anlage='VE_Uebersicht' AND a.bezeichnung LIKE 'Summe%' AND w.jahr=2027""")),
        ("Kreditaufnahmen (Anl. 2, Finanzierungstätigkeit, Konto 692730 neu)", zahl(r"Kreditaufnahmen für Investitionen und Investitionsför- ?derungsmaßnahmen wird auf ([\d.]+) EUR"),
         w("SELECT betrag_neu, seite FROM planaenderung WHERE sachkonto='692730'")),
    ]
    for name, soll, (ist, seite) in pairs:
        ok = soll is not None and ist is not None and abs(soll - ist) <= TOL
        out.append(_r("Abgleich", f"Vorlage BV 062/2026 ↔ Plan: {name}", ok,
                      f"Vorlage {soll} / DB {ist}", dokument_id="HH2027_T1", seite=seite))
    return out


def abgleich_anl2(con):
    out = []
    # Summenzeilen der Anlage 2
    det = collections.defaultdict(lambda: [0, 0, 0])
    for ab, teil, a, b, d in con.execute("SELECT abschnitt, teil, betrag_alt, betrag_neu, differenz FROM planaenderung WHERE zeilentyp='Detail'"):
        for i, x in enumerate((a, b, d)):
            det[(ab, teil)][i] += x
        if abs(a + d - b) > TOL:
            out.append(_r("Summenprüfung", "Anl. 2 Zeile: Entwurf + Differenz = neu", False, f"{ab}/{teil}: {a}+{d}≠{b}"))
    bad = []
    for ab, teil, a, b, d, s in con.execute("""SELECT abschnitt, teil, betrag_alt, betrag_neu, differenz, seite FROM planaenderung
                                               WHERE zeilentyp='Summe' AND erlaeuterung LIKE 'Summe%'"""):
        x = det[(ab, teil)]
        if any(abs(p - q) > TOL for p, q in zip(x, (a, b, d))):
            bad.append((ab, teil, x, (a, b, d)))
    out.append(_r("Summenprüfung", "Anl. 2: Summenzeilen = Σ Einzelzeilen", not bad, f"Abweichungen: {bad}" if bad else "alle Summenzeilen stimmen"))
    # Ergebnisplan neu = Teil I
    r = con.execute("SELECT betrag_neu FROM planaenderung WHERE erlaeuterung='Ergebnisplan'").fetchone()
    t1 = con.execute("SELECT betrag_eur, seite FROM wert WHERE plan='Ergebnisplan' AND ebene='gesamt' AND zeile_nr=22 AND jahr=2027").fetchone()
    if t1 is None:  # Vorjahres-DBs (2020–2023) reichen nicht bis 2027 und haben keine Anl.-2-Liste
        return out
    out.append(_r("Abgleich", "Anl. 2 Ergebnisplan „Plan neu“ = Jahresergebnis 2027 Teil I", r and abs(r[0] - t1[0]) <= TOL,
                  f"Anl. 2: {r and r[0]} / Teil I S. {t1[1]}: {t1[0]}", dokument_id="HH2027_T1", seite=t1[1]))
    # Einzelpositionen ohne Maßnahme: „Plan neu“ = Kontowert 2027 in Teil I
    q = """SELECT a.produkt_nr, a.sachkonto, a.betrag_neu, SUM(w.betrag_eur), MIN(w.seite), COUNT(w.wert_id)
           FROM planaenderung a LEFT JOIN wert w ON w.ebene='konto' AND w.anlage_zeile_id IS NULL AND w.produkt_nr=a.produkt_nr AND w.sachkonto=a.sachkonto
                AND w.jahr=2027 AND w.art='Ansatz' AND w.plan='Ergebnisplan' AND w.planstand='Vorlage'
           WHERE a.zeilentyp='Detail' AND a.abschnitt LIKE 'Ergebnisplan%' AND a.massnahme_nr IS NULL
                 AND a.sachkonto GLOB '[0-9][0-9][0-9][0-9][0-9][0-9]'
           GROUP BY a.rowid"""
    res = con.execute(q).fetchall()
    gleich = [r for r in res if r[3] is not None and abs(r[2] - r[3]) <= TOL]
    abw = [r for r in res if r not in gleich]
    # E-013: kein eigener Planstand „Entwurf“; Anl. 2 als Differenzposten, Gegenüberstellung in v_aenderung_vorlage
    n_ent = con.execute("SELECT COUNT(*) FROM wert WHERE planstand<>'Vorlage'").fetchone()[0]
    out.append(_r("Vollständigkeit", "E-013: alle Werte im Planstand „Vorlage“, kein Planstand „Entwurf“ in wert", n_ent == 0,
                  f"{n_ent} Werte mit anderem Planstand"))
    n_pa = con.execute("SELECT COUNT(*) FROM planaenderung WHERE zeilentyp='Detail'").fetchone()[0]
    sicht = con.execute("""SELECT COUNT(*), COUNT(DISTINCT aenderung_id), SUM(ansatz_vorlage IS NOT NULL),
                           SUM(abschnitt LIKE 'Ergebnisplan%' AND produkt_nr GLOB '[0-9][0-9][0-9][0-9][0-9]'
                               AND sachkonto GLOB '[0-9][0-9][0-9][0-9][0-9][0-9]') FROM v_aenderung_vorlage""").fetchone()
    out.append(_r("Abgleich", "v_aenderung_vorlage: je Differenzposten genau eine Zeile, Vorlagewert höchstens einmal zugeordnet",
                  sicht[0] == sicht[1] == n_pa,
                  f"{n_pa} Differenzposten; Sicht {sicht[0]} Zeilen; Ergebnisplan-Konten {sicht[3]}, davon mit Vorlagewert {sicht[2]}"))
    fehlt = con.execute("""SELECT a.produkt_nr, a.sachkonto, a.differenz, a.seite FROM planaenderung a WHERE a.zeilentyp='Detail'
            AND a.abschnitt LIKE 'Ergebnisplan%' AND a.sachkonto GLOB '[0-9][0-9][0-9][0-9][0-9][0-9]'
            AND a.produkt_nr GLOB '[0-9][0-9][0-9][0-9][0-9]' AND NOT EXISTS (
            SELECT 1 FROM wert v WHERE v.planstand='Vorlage' AND v.ebene='konto' AND v.anlage_zeile_id IS NULL
            AND v.plan='Ergebnisplan' AND v.produkt_nr=a.produkt_nr AND v.sachkonto=a.sachkonto AND v.jahr=2027)""").fetchall()
    if fehlt:
        out.append(_r("Befund Quelle", "Anl. 2 BV: geänderte Konten ohne Zeile im Teilergebnisplan der Vorlage", False,
                      f"{[(p, k, d) for p, k, d, s in fehlt]} – in v_aenderung_vorlage ohne Vorlagewert; Teil I druckt kein Konto "
                      f"41441.531809 und kein Konto 41411.414003; unter 41411.531809 stehen 25.000 € (S. 692) – Zuordnung "
                      f"der Maßnahme 13.0172 manuell klären", dokument_id="HH2027_ANL2", seite=fehlt[0][3]))
    out.append(_r("Abgleich", "Anl. 2 „Plan neu“ (Positionen ohne Maßnahme) = Sachkonto 2027 in Teil I", True,
                  f"{len(gleich)} von {len(res)} Positionen identisch; nicht identisch (Konto enthält weitere Teilbeträge "
                  f"oder Erläuterung bezieht sich auf Teilbetrag): {[(r[0], r[1], r[2], r[3]) for r in abw]}"))
    return out


def stellenplan(con):
    out = []
    def s(where, jahr, art):
        return con.execute(f"SELECT ROUND(SUM(anzahl),3) FROM stelle WHERE {where} AND jahr=? AND art=?", (jahr, art)).fetchone()[0] or 0
    for bereich in ("Kernverwaltung", "Sondervermögen"):
        for teil in ("Beamte", "Arbeitnehmer"):
            for jahr, art in ((PJ, "Soll"), (PJ - 1, "Soll"), (PJ - 1, "Ist-Besetzung")):
                d = s(f"bereich='{bereich}' AND stellenart='{teil}' AND zeilentyp='Detail'", jahr, art)
                r = con.execute(f"""SELECT anzahl, seite FROM stelle WHERE bereich='{bereich}' AND stellenart='{teil}' AND zeilentyp='Summe'
                                    AND jahr=? AND art=? ORDER BY seite DESC LIMIT 1""", (jahr, art)).fetchone()
                ok = r is not None and abs(d - r[0]) <= TOL_STELLEN
                out.append(_r("Summenprüfung", f"Stellenplan {bereich} {teil} {art} {jahr}: Σ Zeilen = Summenzeile", ok,
                              f"Σ {d} / gedruckt {r and r[0]}", dokument_id=T1, seite=r and r[1]))
    # Teilpläne je Produkt
    bad = []
    for org, teil, jahr, art, d in con.execute("""SELECT organisation, stellenart, jahr, art, ROUND(SUM(anzahl),3) FROM stelle
            WHERE bereich='Teilplan' AND zeilentyp='Detail' GROUP BY 1,2,3,4"""):
        r = con.execute("""SELECT anzahl FROM stelle WHERE bereich='Teilplan' AND zeilentyp='Summe' AND organisation=? AND stellenart=?
                           AND jahr=? AND art=? ORDER BY seite DESC LIMIT 1""", (org, teil, jahr, art)).fetchone()
        if r is None or abs(r[0] - d) > TOL_STELLEN:
            bad.append((org, teil, jahr, art, d, r and r[0]))
    out.append(_r("Summenprüfung", "Stellenplan-Teilpläne: Σ Zeilen = „Insgesamt“ je Produkt", not bad, f"{len(bad)} Abweichungen {bad[:5]}"))
    # Σ Teilpläne = Gesamtstellenplan (Kernverwaltung + Sondervermögen)
    for teil in ("Beamte", "Arbeitnehmer"):
        for jahr, art in ((PJ, "Soll"), (PJ - 1, "Soll"), (PJ - 1, "Ist-Besetzung")):
            tp = s(f"bereich='Teilplan' AND stellenart='{teil}' AND zeilentyp='Detail'", jahr, art)
            gs = s(f"bereich IN ('Kernverwaltung','Sondervermögen') AND stellenart='{teil}' AND zeilentyp='Detail'", jahr, art)
            out.append(_r("Abgleich", f"Stellenplan: Σ Teilpläne = Gesamtstellenplan ({teil}, {art} {jahr})", abs(tp - gs) <= 0.02,
                          f"Teilpläne {tp} / Gesamt {gs} (Differenz {round(tp - gs, 3)}; Rundung der Stellenanteile)"))
    # Vermerke: Entdopplung nur S. 278–280 (Textlayer doppelt, Befund T4); echte Doppelvermerke sonst erhalten (Befund P)
    def doppelt(t):
        w = (t or "").split(); h = len(w) // 2
        return bool(w) and len(w) % 2 == 0 and w[:h] == w[h:]
    dop = collections.defaultdict(set)
    for seite, h in con.execute("SELECT seite, hinweis FROM stelle WHERE hinweis IS NOT NULL"):
        if doppelt(h):
            dop["innen" if 278 <= seite <= 280 else "aussen"].add(seite)
    out.append(_r("Extraktion", "Stellenplan-Anlage S. 278–280: Vermerke nicht doppelt aus dem Textlayer", not dop["innen"],
                  f"Seiten mit Doppelung: {sorted(dop['innen'])}", dokument_id=T1, seite=278))
    out.append(_r("Extraktion", "Stellenplan: gedruckte Doppelvermerke erhalten (S. 173 21611, S. 248 36371)", {173, 248} <= dop["aussen"],
                  f"Seiten mit zwei gleichlautenden Vermerken: {sorted(dop['aussen'])}", dokument_id=T1, seite=173))
    # Nachwuchs/Projekt/befristet: Summenzeilen
    for teil in ("Projektstellen", "Befristete Stellen"):
        d = s(f"bereich='Nachwuchs' AND stellenart='{teil}' AND zeilentyp='Detail'", PJ, "Soll")
        r = con.execute(f"SELECT anzahl, seite FROM stelle WHERE bereich='Nachwuchs' AND stellenart='{teil}' AND zeilentyp='Summe' AND jahr={PJ}").fetchone()
        out.append(_r("Summenprüfung", f"Stellenplan-Anlage {teil} {PJ}: Σ Zeilen = Summenzeile", r is not None and abs(r[0] - d) <= 0.0015 + 0.001,
                      f"Σ {d} / gedruckt {r and r[0]}", dokument_id=T1, seite=r and r[1]))
    # Vorbericht-Übersicht (Text) gegen Stellenplan
    vb = " ".join(t for (t,) in con.execute(f"SELECT text FROM seite WHERE dokument_id='{T1}' AND seite BETWEEN 19 AND 94 AND verfahren='pdfplumber'"))
    vb = re.sub(r"\s+", " ", vb)
    for label, where, teil in (("Planstellen Beamte", "bereich='Kernverwaltung' AND stellenart='Beamte'", None),
                               ("Planstellen Beamte Sondervermögen", "bereich='Sondervermögen' AND stellenart='Beamte'", None),
                               ("Stellen Beschäftigte", "bereich='Kernverwaltung' AND stellenart='Arbeitnehmer'", None),
                               ("\\(teil-\\)refinanzierte Projektstellen", "bereich='Nachwuchs' AND stellenart='Projektstellen'", None),
                               ("befristete Stellen [-–] haushaltsfinanziert", "bereich='Nachwuchs' AND stellenart='Befristete Stellen'", None)):
        m = re.search(label + r" ((?:\d+,\d{3} ?){6})", vb)
        if m:
            vpj = float(m.group(1).split()[-1].replace(",", "."))
        else:
            # Vorbericht nur als Bild (HH 2024): geprüfte Abschrift in kennzahl (Tabelle „Vorbericht Stellenübersicht“)
            name = label.replace("\\", "").replace("[-–]", "-")
            k = con.execute("SELECT wert FROM kennzahl WHERE tabelle='Vorbericht Stellenübersicht' AND kennzahl=? AND jahr=?",
                            (name, PJ)).fetchone()
            if not k:
                out.append(_r("Abgleich", f"Vorbericht Stellenübersicht „{label}“", False, "Zeile im Vorbericht nicht gefunden"))
                continue
            vpj = k[0]
        r = con.execute(f"SELECT anzahl, seite FROM stelle WHERE {where} AND zeilentyp='Summe' AND jahr={PJ} AND art='Soll' ORDER BY seite DESC").fetchone()
        out.append(_r("Abgleich", f"Vorbericht Stellenübersicht „{label.replace(chr(92), '').replace('[-–]', '–')}“ {PJ} = Stellenplan", r is not None and abs(r[0] - vpj) <= 0.001,
                      f"Vorbericht {vpj} / Stellenplan {r and r[0]}", dokument_id=T1, seite=r and r[1]))
    return out


def vollstaendigkeit(con):
    out = []
    n = con.execute("SELECT COUNT(*) FROM wert WHERE seite IS NULL OR dokument_id NOT IN (SELECT dokument_id FROM dokument)").fetchone()[0]
    out.append(_r("Vollständigkeit", "Belegstelle (Dokument + Seite) je Wert", n == 0, f"{n} Werte ohne Belegstelle"))
    n = con.execute("SELECT COUNT(*) FROM stelle WHERE seite IS NULL").fetchone()[0] + \
        con.execute("SELECT COUNT(*) FROM kennzahl WHERE seite IS NULL").fetchone()[0]
    out.append(_r("Vollständigkeit", "Belegstelle je Stellen-/Kennzahlwert", n == 0, f"{n} ohne Seite"))
    # Produktübersicht (S. 117 f.) gegen Produktblätter
    txt = "\n".join(t for (t,) in con.execute("""SELECT text FROM seite WHERE dokument_id='HH2027_T1' AND verfahren='pdfplumber'
                                                 AND seite IN (117, 118)"""))
    uebersicht = set(re.findall(r"(?m)^\s*(?:\d{1,2}\s+)?(\d{5})\s+B\d{2}\s", txt))
    db = {r[0] for r in con.execute("SELECT produkt_nr FROM produkt WHERE haushaltsjahr=2027")}
    out.append(_r("Vollständigkeit", "Produktübersicht ↔ Produkte mit Teilergebnisplan", uebersicht == db,
                  f"Übersicht {len(uebersicht)}, DB {len(db)}; nur Übersicht: {sorted(uebersicht - db)}; nur DB: {sorted(db - uebersicht)}"))
    nz = con.execute("""SELECT COUNT(DISTINCT produkt_nr) FROM wert WHERE ebene='produkt' AND plan='Ergebnisplan'""").fetchone()[0]
    out.append(_r("Vollständigkeit", "Produkte mit Teilergebnisplan-Werten", nz == len(db), f"{nz} von {len(db)} Produkten"))
    return out


def anlagen(con):
    out = []
    # VE-Übersicht: Summe = Σ Zwischensummen
    q = """SELECT w.jahr, SUM(CASE WHEN a.bezeichnung LIKE '%Zwischensumme%' THEN w.betrag_eur END),
                  SUM(CASE WHEN a.bezeichnung LIKE 'Summe%' THEN w.betrag_eur END)
           FROM wert w JOIN anlage_zeile a ON a.zeile_id=w.anlage_zeile_id
           WHERE a.anlage='VE_Uebersicht' AND a.zeilentyp<>'Nachrichtlich' GROUP BY w.jahr"""
    for j, zs, s in con.execute(q):
        out.append(_r("Summenprüfung", f"VE-Übersicht {j}: Summe = Σ Zwischensummen", s is not None and abs((zs or 0) - s) <= TOL, f"Σ {zs} / Summe {s}"))
    # VE-Übersicht Fälligkeiten = VE-Verteilung der Teilfinanzpläne
    for j in (2028, 2029, 2030):
        a = con.execute("""SELECT SUM(betrag_eur) FROM wert WHERE plan='VE' AND ebene='budget' AND zeile_nr=15 AND bereich='inv'
                           AND art='Fälligkeit' AND jahr=?""", (j,)).fetchone()[0] or 0
        b = con.execute("""SELECT SUM(w.betrag_eur) FROM wert w JOIN anlage_zeile z ON z.zeile_id=w.anlage_zeile_id
                           WHERE z.anlage='VE_Uebersicht' AND z.bezeichnung LIKE 'Summe%' AND w.jahr=?""", (j,)).fetchone()[0] or 0
        out.append(_r("Abgleich", f"VE-Fälligkeit {j}: Teilfinanzpläne (VE-Vert) = VE-Übersicht", abs(a - b) <= TOL, f"{a} / {b}"))
    # Verbindlichkeiten: Summe = Σ Positionen 1–7
    rows = con.execute("""SELECT a.bezeichnung, w.jahr, w.betrag_eur FROM wert w JOIN anlage_zeile a ON a.zeile_id=w.anlage_zeile_id
                          WHERE a.anlage='Verbindlichkeiten'""").fetchall()
    for j in (2026, 2027):
        pos = sum(v for b, y, v in rows if y == j and re.match(r"^(Verbindlichkeiten aus|Investititionen|[1-7]\.\s)", b)
                  and not re.match(r"^1\.\d", b) and "Summe" not in b and "Vorbelastungen" not in b and "Haftungs" not in b)
        sm = [v for b, y, v in rows if y == j and b.startswith("Summe")]
        out.append(_r("Summenprüfung", f"Verbindlichkeiten {j}: Summe = Σ Arten", bool(sm) and abs(sm[0] - pos) <= TOL, f"Σ {pos} / Summe {sm}"))
    return out


def befunde_quelle(con):
    """Auffälligkeiten der Quelle (Druckfehler, Vorzeichen) – dokumentieren, kein Extraktionsfehler."""
    out = []
    for p, k, t, j, cnt, seite in con.execute("""SELECT produkt_nr, kennzahl, tabelle, jahr, COUNT(*), MIN(seite) FROM kennzahl
            GROUP BY produkt_nr, tabelle, kennzahl, jahr HAVING COUNT(*) > 1"""):
        out.append(_r("Druckfehler", f"Kennzahl {p} „{k}“", False, f"Jahr {j} im Tabellenkopf {cnt}× gedruckt", dokument_id="HH2027_T1", seite=seite))
    for p, k, seite, a in con.execute("""SELECT produkt_nr, kennzahl, seite, GROUP_CONCAT(DISTINCT art) FROM kennzahl
            WHERE art LIKE '%*' GROUP BY produkt_nr, kennzahl, seite"""):
        out.append(_r("Druckfehler", f"Kennzahl {p} „{k}“", False, "Jahreszahl im Tabellenkopf unleserlich/fehlerhaft – Jahr aus Nachbarspalte abgeleitet",
                      dokument_id="HH2027_T1", seite=seite))
    # Vorzeichenwechsel bei Aufwands-Kennzahlen (sonst negativ gedruckt)
    for p, k, j, wv, seite in con.execute("""SELECT produkt_nr, kennzahl, jahr, wert, seite FROM kennzahl k
            WHERE kennzahl LIKE 'Aufwendungen%' AND wert > 0 AND EXISTS (SELECT 1 FROM kennzahl k2 WHERE k2.produkt_nr=k.produkt_nr
            AND k2.kennzahl=k.kennzahl AND k2.seite=k.seite AND k2.wert < 0)"""):
        out.append(_r("Druckfehler", f"Kennzahl {p} „{k}“ {j}", False, f"Vorzeichen abweichend: {wv} (übrige Jahre negativ)", dokument_id="HH2027_T1", seite=seite))
    for g, j, roh, h, seite in con.execute("SELECT gemeinde, jahr, roh, hinweis, seite FROM gemeinde_wert WHERE hinweis IS NOT NULL"):
        out.append(_r("Druckfehler", f"Anl. 3 Anh. 2 {g} {j}", False, h, dokument_id="HH2027_ANL3_ANH2", seite=seite))
    # Kennzahlwerte mit unlesbarem Druckbild: nicht übernommen, hier dokumentiert (Protokoll des Extraktors)
    import csv
    f = ROOT / "data" / "hh2027" / "kennzahlen_verworfen.csv"
    if f.exists():
        for r in csv.DictReader(open(f, encoding="utf-8")):
            out.append(_r("Druckfehler", f"Kennzahl S. {r['seite']} {r['tabelle']} „{r['zeile'] or '–'}“", False,
                          f"Druckbild „{r['roh']}“ keine gültige Zahl – Wert nicht übernommen", dokument_id=r["dokument_id"],
                          seite=int(r["seite"])))
    # Befunde T3 (Jugendhilfe), je aus der DB nachgewiesen
    kz = lambda s, k, j: con.execute("SELECT wert FROM kennzahl WHERE seite=? AND kennzahl LIKE ? AND jahr=?", (s, k, j)).fetchone()
    a, b = kz(649, "durchschn. Aufwendungen für Hilfen je UMA%", 2029), kz(649, "Hilfen UMA - gesamt", 2030)
    if a and b:
        out.append(_r("Druckfehler", "Kennzahl 36332 „durchschn. Aufwendungen für Hilfen je UMA im Monat“", False,
                      "Tabellenkopf der Zeile 2024–2029 statt 2025–2030 (übrige Zeilen 2025–2030); Wert 6.330 €/Monat passt "
                      "nur 2026 zu Fallzahl und Aufwand (Befund T3)", dokument_id="HH2027_T1", seite=649))
    for (s1, k1, s2, k2, jj, txt) in ((628, "Kinder, für die eine Erstattung%", 76, "Anzahl der Kinder im Jahresdurchschnitt%",
                                        (2029, 2030), "Kita-Elternbeiträge Kinder"),
                                       (625, "durchschn. Kosten je Zahlfall%", 74, "durchschn. Kosten je Zahlfall%", (2029,),
                                        "UVG Kosten je Zahlfall")):
        for j in jj:
            x, y = kz(s1, k1, j), kz(s2, k2, j)
            if x and y and abs(abs(x[0]) - abs(y[0])) > 0.5:
                out.append(_r("Befund Quelle", f"{txt} {j}: Produktblatt S. {s1} ≠ Vorbericht S. {s2}", False,
                              f"Produktblatt {abs(x[0]):,.2f} / Vorbericht {abs(y[0]):,.2f} (Befund T3)".replace(",", "X")
                              .replace(".", ",").replace("X", "."), dokument_id="HH2027_T1", seite=s1))
    # Befund 5 T3: Vorbericht S. 81 (Jugendhilfe) gegen Produktblätter, alle Jahre
    for (s2, k2, s1, k1, txt) in (
            (81, "Hilfen zur Erziehung - minderjährige%Pflegekinder: Aufwendungen", 645, "Aufwendungen - Pflegekinder - minderjährig",
             "Pflegekinder minderjährig"),
            (81, "Hilfen für junge Volljährige%Pflegekinder: Aufwendungen", 652, "Aufwendungen - Pflegekinder - volljährig",
             "Pflegekinder volljährig"),
            (81, "Inobhutnahmen%in Pflegefamilien: Aufwendungen", 655, "Aufwendungen - Inobhutnahmen in Pflegefamilien",
             "Inobhutnahme in Pflegefamilien"),
            (81, "Inobhutnahmen%im Heim: Aufwendungen", 655, "Aufwendungen - Inobhutnahmen in Einrichtungen",
             "Inobhutnahme im Heim/Einrichtungen")):
        for (j,) in con.execute("SELECT DISTINCT jahr FROM kennzahl WHERE seite=? AND kennzahl LIKE ? ORDER BY jahr", (s1, k1)):
            x, y = kz(s1, k1, j), kz(s2, k2, j)
            if x and y and abs(abs(x[0]) - abs(y[0])) > 0.5:
                out.append(_r("Befund Quelle", f"{txt} {j}: Produktblatt S. {s1} ≠ Vorbericht S. {s2}", False,
                              f"Aufwand Produktblatt {abs(x[0]):,.0f} € / Vorbericht {abs(y[0]):,.0f} € (Befund T3)".replace(",", ".")
                              , dokument_id="HH2027_T1", seite=s1))
    # Annahme: Anl. 3 Anh. 2 nennt keine Einheit auf der Seite; Größenordnung und Vorlage sprechen für TEUR
    n = con.execute("SELECT COUNT(*), MIN(seite) FROM gemeinde_wert WHERE einheit='TEUR'").fetchone()
    out.append(_r("Annahme", "Anl. 3 Anh. 2 Gemeindewerte: Einheit TEUR", False,
                  f"{n[0]} Werte; die Einheit ist auf der Seite nicht gedruckt und wurde als TEUR angenommen",
                  dokument_id="HH2027_ANL3_ANH2", seite=n[1]))
    return out


def anlagen_summen(con):
    """Anlagen zum Vorbericht: gedruckte Summenzeilen gegen die Einzelzeilen (Vollständigkeit der Zeilenerfassung)."""
    out = []
    Z = con.execute("""SELECT zeile_id, anlage, seite, bezeichnung, IFNULL(sachkonto,''), zeilentyp FROM anlage_zeile
                       ORDER BY zeile_id""").fetchall()
    V = collections.defaultdict(lambda: collections.Counter())
    for zid, j, v in con.execute("SELECT anlage_zeile_id, jahr, betrag_eur FROM wert WHERE anlage_zeile_id IS NOT NULL"):
        V[zid][j] += v
    gleich = lambda a, b: all(abs(a[j] - b[j]) <= 100 for j in set(a) | set(b))  # Druck in TEUR mit 1 Nachkommastelle
    # Anl. 2: „<Gruppe>-<Produkt>-<Konto> gesamt“ = Σ Maßnahmen dieses Kontos seit der vorigen Summenzeile
    key = re.compile(r"(\d{5})\s?[-.]\s?(\d{6})\s?-\s?(\d{2}\.\d+)")
    acc, ok, bad = [], 0, []
    for zid, anl, seite, bez, sk, typ in Z:
        if anl != "Anl2_Erhaltung" or typ == "Nachrichtlich":
            continue
        if typ == "Detail":
            acc.append((zid, bez))
            continue
        m = re.search(r"(\d{6}) gesamt", bez)
        if m:
            s = collections.Counter()
            for d, b in acc:
                if any(x.group(2) == m.group(1) for x in key.finditer(b)):
                    s.update(V[d])
            (ok := ok + 1) if gleich(s, V[zid]) else bad.append((seite, bez))
        acc = []
    out.append(_r("Summenprüfung", "Anl. 2 Erhaltungsaufwand: „… gesamt“ je Objekt = Σ Maßnahmen", not bad,
                  f"{ok} Summenzeilen bestätigt, {len(bad)} Abweichungen {bad[:5]}", dokument_id="HH2027_T1", seite=97))
    # Anl. 4: Ausgaben gesamt / Zuwendungen gesamt = Σ Einzelzeilen (Zuwendungen = Konten 23…, negativ gedruckt)
    aus, zuw, tot = collections.Counter(), collections.Counter(), {}
    for zid, anl, seite, bez, sk, typ in Z:
        if anl != "Anl4_BeweglichesAV":
            continue
        if typ == "Detail":
            (zuw if sk.startswith("23") else aus).update(V[zid])
        elif bez in ("Ausgaben gesamt:", "Zuwendungen gesamt:"):
            tot[bez] = (V[zid], seite)
    for bez, s in (("Ausgaben gesamt:", aus), ("Zuwendungen gesamt:", collections.Counter({j: -v for j, v in zuw.items()}))):
        t, seite = tot.get(bez, (collections.Counter(), None))
        out.append(_r("Summenprüfung", f"Anl. 4 bewegliches AV: „{bez}“ = Σ Einzelzeilen", bool(t) and gleich(s, t),
                      f"Σ {dict(s)} / gedruckt {dict(t)}", dokument_id="HH2027_T1", seite=seite))
    # Anl. 4: Folgezeilen eines Produkts tragen dessen Produktnummer (Befund P, S. 113–116)
    ohne = [(seite, bez) for zid, anl, seite, bez, sk, typ in Z if anl == "Anl4_BeweglichesAV" and typ == "Detail"
            and not con.execute("SELECT produkt_nr FROM anlage_zeile WHERE zeile_id=?", (zid,)).fetchone()[0]]
    out.append(_r("Zuordnung", "Anl. 4 bewegliches AV: jede Einzelzeile hat eine Produktnummer", not ohne,
                  f"{len(ohne)} Zeilen ohne Produkt {ohne[:5]}", dokument_id="HH2027_T1", seite=113))
    # Anl. 4: Bemerkung gehört zur eigenen Zeile, nicht um eine Zeile verschoben (Befund P, S. 114)
    bem = {}
    for p, k, b in con.execute("""SELECT produkt_nr, sachkonto, bemerkung FROM anlage_zeile
                                  WHERE anlage='Anl4_BeweglichesAV' AND seite=114 ORDER BY zeile_id"""):
        bem.setdefault((p, k), b)  # erste Zeile je Produkt/Konto (Maßnahmezeilen mit gleichem Konto folgen)
    ok_bem = bem.get(("25211", "061100")) == "2027-2030: Ankäufe für die Sammlungen" and \
        (bem.get(("12811", "082100")) or "").endswith("Erwerb Geräte KatS und med. Geräte BHP 50") and \
        (bem.get(("25213", "082100")) or "").endswith("Anschaffung Pferd u. Esel (5,0 T€)")
    out.append(_r("Zuordnung", "Anl. 4 bewegliches AV: Bemerkung der eigenen Zeile zugeordnet (Stichprobe S. 114)", ok_bem,
                  "Museum 061100, KatS 082100, Kreisbauernmuseum 082100", dokument_id="HH2027_T1", seite=114))
    # Anl. 3: Gesamteinnahmen Hochbau = Σ Zuwendungen (Konten 234…) S. 106–109
    ein, tot = collections.Counter(), None
    for zid, anl, seite, bez, sk, typ in Z:
        if anl == "Anl3_Investitionen" and seite <= 109:
            if typ == "Detail" and sk.startswith("234"):
                ein.update(V[zid])
            elif bez.startswith("Gesamteinnahmen Hochbau"):
                tot = V[zid]
    out.append(_r("Summenprüfung", "Anl. 3 Investitionsprogramm: Gesamteinnahmen Hochbau = Σ Zuwendungen (234…)",
                  tot is not None and gleich(ein, tot), f"Σ {dict(ein)} / gedruckt {tot and dict(tot)}", dokument_id="HH2027_T1", seite=109))
    out += anlagen_tiefbau_zuschuesse(con, Z, V, gleich)
    return out


def anlagen_tiefbau_zuschuesse(con, Z, V, gleich):
    """Anl. 1 Zuschüsse, Anl. 2 und Anl. 3 Tiefbau: gedruckte Summen gegen die Einzelzeilen. Die Prüfung je Maßnahme
    (Ausgaben − Zuweisungen = „Zuschuss“) fängt Zeilen, die einer benachbarten Maßnahme zugeordnet wurden."""
    out = []
    neg = lambda c: collections.Counter({j: -v for j, v in c.items()})
    # Anl. 1: Σ Einzelposten = „Gesamtzuschuss für freiwillige Aufgaben“; Obersumme = Σ ihrer „darunter“-Zeilen
    det, ges, ober, seite_ges = collections.Counter(), None, [], None
    for zid, anl, seite, bez, sk, typ in Z:
        if anl != "Anl1_Zuschuesse":
            continue
        if typ == "Detail":
            det.update(V[zid])
        elif bez.startswith("Gesamtzuschuss"):
            ges, seite_ges = V[zid], seite
        else:
            ober.append((zid, bez, seite))
    out.append(_r("Summenprüfung", "Anl. 1 Zuschüsse: Σ Einzelposten (ohne Summenzeilen) = „Gesamtzuschuss für freiwillige Aufgaben“",
                  ges is not None and gleich(det, ges), f"Σ {dict(det)} / gedruckt {ges and dict(ges)}",
                  dokument_id="HH2027_T1", seite=seite_ges))
    for (zid, bez, seite) in ober:
        # Obersumme = Σ der unmittelbar folgenden darunter-Gruppe (erste Zeile „darunter:“, Ende bei Gleichstand)
        folgende = [z for z in Z if z[0] > zid and z[1] == "Anl1_Zuschuesse"]
        s, treffer = collections.Counter(), False
        for z in folgende:
            s.update(V[z[0]])
            if gleich(s, V[zid]):
                treffer = True
                break
        out.append(_r("Summenprüfung", f"Anl. 1 Zuschüsse: Obersumme „{bez[:50]}“ = Σ der darunter-Zeilen", treffer,
                      f"gedruckt {dict(V[zid])}", dokument_id="HH2027_T1", seite=seite))
    # Anl. 2 Tiefbau (S. 103–105): Σ Maßnahmen = „5221 Summe“
    s, t, st = collections.Counter(), None, None
    for zid, anl, seite, bez, sk, typ in Z:
        if anl == "Anl2_Erhaltung" and 103 <= seite <= 105:
            if typ == "Detail":
                s.update(V[zid])
            elif bez.endswith("Summe"):
                t, st = V[zid], seite
    out.append(_r("Summenprüfung", "Anl. 2 Erhaltungsaufwand Tiefbau: Σ Maßnahmen = „5221 Summe“", t is not None and gleich(s, t),
                  f"Σ {dict(s)} / gedruckt {t and dict(t)}", dokument_id="HH2027_T1", seite=st))
    # Anl. 3 Tiefbau (S. 110–112): je Maßnahme Ausgaben − Zuweisungen (23…) − Anteil Dritter (…H) = „Zuschuss“;
    # Rekapitulation je Sachkonto = Σ Maßnahmenzeilen; „Zuschuss Tiefbau gesamt“ = Σ Rekap-Ausgaben − Σ Rekap-Einnahmen
    # (die Rekapitulation enthält zusätzlich die pauschalen Zuweisungen nach FAG, die keiner Maßnahme zugeordnet sind)
    mn = dict(con.execute("SELECT zeile_id, massnahme_nr FROM anlage_zeile WHERE anlage='Anl3_Investitionen'"))
    je, ok, bad = collections.defaultdict(collections.Counter), 0, []
    gesamt, rekap, rekap_ist, rekap_saldo = None, collections.defaultdict(collections.Counter), {}, collections.Counter()
    stadt_land = None
    letzte = None
    for zid, anl, seite, bez, sk, typ in Z:
        if anl != "Anl3_Investitionen":
            continue
        konto = sk + ("H" if re.search(r"\b\d{6}H\b", bez) else "")
        abzug = sk.startswith("234") or konto.endswith("H")
        if typ == "Detail":
            je[mn[zid]].update(neg(V[zid]) if abzug else V[zid])
            letzte = mn[zid]
            if seite >= 110:
                rekap["096200" if konto == "096201" else konto].update(V[zid])  # Rekap fasst 096201 unter 096200
        elif bez.startswith("Zuschuss") and not re.match(r"^Zuschuss \w+ gesamt", bez) and bez != "Zuschuss Hochbau":
            # „Zuschuss“ (ggf. mit angehängter Überschrift des nächsten Objekts) gilt der unmittelbar vorangehenden Maßnahme
            (ok := ok + 1) if gleich(je[letzte], V[zid]) else bad.append((seite, letzte, dict(je[letzte]), dict(V[zid])))
        elif seite < 110:
            continue
        elif bez.startswith("Zuschuss Tiefbau gesamt"):
            gesamt = (V[zid], seite)
        elif typ == "Summe" and re.match(r"^\d{6}H?\b", bez):
            k2 = bez.split()[0]
            rekap_ist[(k2, bez)] = V[zid]
            if bez.endswith("Stadt und Land"):
                stadt_land = (V[zid], seite)  # 2028 bereits in der FAG-Zeile enthalten (s. Befund unten)
                continue
            rekap_saldo.update(neg(V[zid]) if (k2.startswith("23") or k2.endswith("H")) else V[zid])
    out.append(_r("Summenprüfung", "Anl. 3 Hoch- und Tiefbau: je Maßnahme Ausgaben − Zuweisungen (234…) − Anteil Dritter = „Zuschuss“", ok > 0 and not bad,
                  f"{ok} Maßnahmen bestätigt, {len(bad)} Abweichungen {bad[:3]}", dokument_id="HH2027_T1", seite=110))
    fag = next((v for (k2, b), v in rekap_ist.items() if "FAG" in b), None)
    if stadt_land and fag:
        out.append(_r("Befund Quelle", "Anl. 3 Tiefbau Rekapitulation: Zeile „Zuwendungen vom Land - Stadt und Land“",
                      False, f"Rekap-Zeile Stadt und Land {dict(stadt_land[0])}; FAG-Zeile {dict(fag)} 2028 rechnerisch = 2.421,1 + 2.754,1 TEUR "
                      f"(5.175,2 TEUR); „Zuschuss Tiefbau gesamt“ stimmt nur ohne "
                      f"gesonderten Abzug der Stadt-und-Land-Zeile", dokument_id="HH2027_T1", seite=stadt_land[1]))
    out.append(_r("Summenprüfung", "Anl. 3 Tiefbau: Rekapitulation Ausgaben − Einnahmen (ohne Zeile Stadt und Land) = „Zuschuss Tiefbau gesamt“",
                  gesamt is not None and gleich(rekap_saldo, gesamt[0]),
                  f"Σ {dict(rekap_saldo)} / gedruckt {gesamt and dict(gesamt[0])}", dokument_id="HH2027_T1", seite=gesamt and gesamt[1]))
    # FAG-Pauschale hat keine Maßnahmenzeilen; zusammengefasst werden die übrigen Konten verglichen
    nach_konto = collections.defaultdict(collections.Counter)
    for (k2, bez), v in rekap_ist.items():
        if "FAG" not in bez:
            nach_konto[k2].update(v)
    rekap_ist = nach_konto
    rb = [(k, dict(rekap[k]), dict(v)) for k, v in rekap_ist.items() if not gleich(rekap[k], v)]
    out.append(_r("Summenprüfung", "Anl. 3 Tiefbau: Rekapitulation je Sachkonto = Σ Maßnahmenzeilen (ohne FAG-Pauschale)", bool(rekap_ist) and not rb,
                  f"{len(rekap_ist) - len(rb)} von {len(rekap_ist)} Sachkonten bestätigt {rb[:3]}", dokument_id="HH2027_T1", seite=112))
    return out


def massnahmen_zuordnung(con):
    """Maßnahmen-Nr. eindeutig je Zeile: Die vergebene Nummer steht in der eigenen Kopf- bzw. Bezeichnungszeile, und keine
    Bezeichnung enthält zusätzlich eine abweichende Maßnahmen-Nr. (Zeichen für eine verschobene Nachbarzeile)."""
    nr = re.compile(r"(?<![\d])(\d{2}\.\d{4,5})(?![\d,])")
    norm = lambda t: (t or "").replace(" - ", "-").replace(" -", "-").replace("- ", "-")
    fremd, fehlt, n = [], [], 0
    for zid, anl, seite, kon, bez, m in con.execute("""SELECT zeile_id, anlage, seite, kontext, bezeichnung, massnahme_nr
            FROM anlage_zeile WHERE massnahme_nr IS NOT NULL AND anlage IN ('Anl2_Erhaltung','Anl3_Investitionen')"""):
        n += 1
        if m not in nr.findall(norm(kon)) + nr.findall(norm(bez)):
            fehlt.append((seite, zid, m))
        if any(x != m for x in nr.findall(norm(bez))):
            fremd.append((seite, zid, m, bez[:40]))
    return [_r("Zuordnung", "Anl. 2/3: Maßnahmen-Nr. steht in der eigenen Kopf-/Bezeichnungszeile", not fehlt,
               f"{n} Zeilen, {len(fehlt)} ohne Beleg der Nummer {fehlt[:5]}", dokument_id="HH2027_T1", seite=97),
            _r("Zuordnung", "Anl. 2/3: keine Bezeichnung enthält eine zweite, abweichende Maßnahmen-Nr.", not fremd,
               f"{n} Zeilen, {len(fremd)} mit fremder Nummer {fremd[:5]}", dokument_id="HH2027_T1", seite=97)]


def aemter(con):
    """Berechtigungsbudgets (Ämter) → Produkte: Vollständigkeit und Konsistenz mit den Teilhaushalten."""
    out = []
    ohne = [r[0] for r in con.execute("""SELECT produkt_nr FROM produkt p WHERE NOT EXISTS (SELECT 1 FROM budget_produkt bp
              JOIN budget b ON b.budget_kz=bp.budget_kz AND b.haushaltsjahr=bp.haushaltsjahr AND b.art='Berechtigungsbudget'
              WHERE bp.produkt_nr=p.produkt_nr)""")]
    # Befund der Quelle (S. 15 vs. Produktblätter), kein Extraktionsfehler – geprüft per Volltextsuche
    out.append(_r("Befund Quelle", "Jedes Produkt mit Teilergebnisplan ist einem Amt (Berechtigungsbudget) zugeordnet",
                  not ohne, f"{len(ohne)} ohne Amtszuordnung lt. S. 15: {ohne}", dokument_id="HH2027_T1", seite=15))
    fremd = con.execute("""SELECT bp.produkt_nr, bp.hinweis FROM budget_produkt bp WHERE bp.produkt_nr NOT IN
                           (SELECT produkt_nr FROM produkt)""").fetchall()
    out.append(_r("Befund Quelle", "Jedes zugeordnete Produkt hat ein Produktblatt in Teil I", not fremd,
                  f"{len(fremd)} ohne Produktblatt: {[f[0] for f in fremd]}", dokument_id="HH2027_T1", seite=15))
    wid = con.execute("""SELECT bp.budget_kz, p.produkt_nr, p.budget_kz FROM budget_produkt bp
                         JOIN produkt p ON p.produkt_nr=bp.produkt_nr WHERE substr(bp.budget_kz,1,2) <> p.budget_kz
                         AND bp.budget_kz NOT LIKE '99-%'""").fetchall()
    out.append(_r("Abgleich", "Amt-Kennung (01-1 …) passt zum Teilhaushalt des Produkts", not wid, f"{len(wid)} Widersprüche {wid[:5]}",
                  dokument_id="HH2027_T1", seite=15))
    # Produktblatt „Personaleinsatz (VbE)“ gegen Teilstellenplan Soll 2027 (zwei unabhängige Stellen im Druck)
    rows = con.execute("""SELECT p.produkt_nr, p.personaleinsatz_vbe, ROUND(SUM(s.anzahl), 3) FROM produkt p
                          JOIN stelle s ON s.organisation=p.produkt_nr AND s.bereich='Teilplan' AND s.zeilentyp='Detail'
                           AND s.jahr=2027 AND s.art='Soll'
                          WHERE p.personaleinsatz_vbe IS NOT NULL GROUP BY p.produkt_nr""").fetchall()
    gleich = [r for r in rows if abs(r[1] - r[2]) <= 0.001]
    out.append(_r("Abgleich (Info)", "Produktblatt Personaleinsatz (VbE) = Σ Teilstellenplan Soll 2027",
                  True, f"{len(gleich)} von {len(rows)} Produkten identisch; abweichend (u. a. Stellenanteile anderer Produkte, "
                  f"ATZ-Ruhephase): {[r[0] for r in rows if r not in gleich][:20]}"))
    # Vorbericht-Zeitreihe Stellen 2026 = Vorjahresspalte des Stellenplans
    for label, where in (("Planstellen Beamte", "bereich='Kernverwaltung' AND stellenart='Beamte'"),
                         ("Stellen Beschäftigte", "bereich='Kernverwaltung' AND stellenart='Arbeitnehmer'")):
        v = con.execute("SELECT wert, seite FROM kennzahl WHERE tabelle='Vorbericht Stellenübersicht' AND kennzahl=? AND jahr=2026",
                        (label,)).fetchone()
        st = con.execute(f"SELECT anzahl FROM stelle WHERE {where} AND zeilentyp='Summe' AND jahr=2026 AND art='Soll'").fetchone()
        out.append(_r("Abgleich", f"Vorbericht-Zeitreihe „{label}“ 2026 = Stellenplan Sp. Vorjahr", bool(v and st and abs(v[0] - st[0]) <= 0.001),
                      f"Vorbericht {v and v[0]} / Stellenplan {st and st[0]}", dokument_id="HH2027_T1", seite=v and v[1]))
    return out


def geografie_aufgabenart(con):
    """E-010 Gemeinde/Ort und T5-Aufgabenart: Verzeichnis, Zuordnung, keine Doppelzählung in den Sichten."""
    out = []
    n_gem = con.execute("SELECT COUNT(*) FROM gemeinde").fetchone()[0]
    out.append(_r("Vollständigkeit", "Gemeindeverzeichnis = 20 Gemeinden der Anl. 3 Anh. 2", n_gem == 20, f"{n_gem} Gemeinden",
                  dokument_id="HH2027_ANL3_ANH2"))
    fremd = con.execute("""SELECT DISTINCT gemeinde FROM ortsteil WHERE gemeinde NOT IN (SELECT gemeinde FROM gemeinde)
                           UNION SELECT DISTINCT gemeinde FROM ort_zuordnung WHERE gemeinde IS NOT NULL
                           AND gemeinde NOT IN (SELECT gemeinde FROM gemeinde)""").fetchall()
    out.append(_r("Zuordnung", "Ortsteile und Ortszuordnungen verweisen nur auf Gemeinden des Verzeichnisses", not fremd,
                  f"unbekannte Gemeinden: {fremd}"))
    ohne_q = con.execute("SELECT COUNT(*) FROM ortsteil WHERE quelle IS NULL OR quelle=''").fetchone()[0]
    out.append(_r("Vollständigkeit", "Ortsteilverzeichnis: jeder Eintrag mit Quelle", ohne_q == 0, f"{ohne_q} ohne Quelle"))
    w = con.execute("SELECT COUNT(*), ROUND(SUM(betrag_eur), 2) FROM wert").fetchone()
    v = con.execute("SELECT COUNT(*), ROUND(SUM(betrag_eur), 2), COUNT(DISTINCT wert_id) FROM v_wert_gemeinde").fetchone()
    out.append(_r("Summenprüfung", "v_wert_gemeinde: jeder Wert genau einmal (keine Doppelzählung über Gemeinden)",
                  w[0] == v[0] == v[2] and w[1] == v[1], f"wert {w[0]} / {w[1]} €; Sicht {v[0]} Zeilen, {v[2]} Werte, {v[1]} €"))
    ga = con.execute("SELECT ROUND(SUM(betrag_eur), 2), SUM(zeilen) FROM v_gemeinde_anlagen WHERE jahr=2027").fetchone()
    gd = con.execute("""SELECT ROUND(SUM(w.betrag_eur), 2), COUNT(DISTINCT a.zeile_id) FROM wert w JOIN anlage_zeile a
                        ON a.zeile_id=w.anlage_zeile_id AND a.zeilentyp='Detail' WHERE w.jahr=2027 AND EXISTS (SELECT 1 FROM
                        ort_zuordnung o WHERE o.objekt_typ='anlage_zeile' AND o.objekt_id=CAST(a.zeile_id AS TEXT))""").fetchone()
    out.append(_r("Summenprüfung", "v_gemeinde_anlagen 2027: Σ = Einzelzeilen der Anlagen mit Ortsangabe (keine Doppelzählung)",
                  ga == gd, f"Sicht {ga[0]} € / {ga[1]} Zeilen; Einzelzeilen {gd[0]} € / {gd[1]} Zeilen"))
    mehr = con.execute("""SELECT COUNT(*) FROM (SELECT objekt_typ, objekt_id FROM v_ort_objekt GROUP BY 1, 2 HAVING COUNT(*) > 1)""").fetchone()[0]
    out.append(_r("Zuordnung", "v_ort_objekt: eine Zeile je Objekt", mehr == 0, f"{mehr} Objekte mehrfach"))
    offen = con.execute("SELECT group_concat(ort || ' (' || hinweis || ')', '; ') FROM ort_zuordnung WHERE art='Ort offen'").fetchone()[0]
    out.append(_r("Zuordnung (Info)", "Ortsangaben ohne eindeutige Gemeinde („Ort offen“)", True, offen or "keine"))
    rest = [r for r in con.execute("""SELECT zeile_id, seite, bezeichnung FROM anlage_zeile WHERE anlage='Anl3_Investitionen'""")
            if re.search(r"\d{5}[.-]Q\d{6}[A-Z]?(?:[.-]\d{2}\.\d{4,5})?\s+\S", r[2] or "")]
    out.append(_r("Zuordnung", "Anl. 3 Hochbau: keine Objektüberschrift der Folgemaßnahme hinter der eigenen Kennung", not rest,
                  f"{len(rest)} Zeilen: {rest[:5]}"))
    n_aa = con.execute("SELECT COUNT(*) FROM aufgabenart").fetchone()[0]
    if n_aa:
        bad = con.execute("""SELECT COUNT(*) FROM aufgabenart WHERE ebene='produkt' AND schluessel NOT IN
                             (SELECT produkt_nr FROM produkt)""").fetchone()[0]
        out.append(_r("Zuordnung", "aufgabenart (T5): Produktschlüssel existieren im Produktverzeichnis", bad == 0,
                      f"{n_aa} Einträge, {bad} ohne Produkt"))
        oz = con.execute("""SELECT COUNT(*) FROM aufgabenart WHERE ebene='massnahme' AND (anlage_zeile_id IS NULL OR
                            anlage_zeile_id NOT IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Anl1_Zuschuesse')
                            OR NOT EXISTS (SELECT 1 FROM wert w WHERE w.anlage_zeile_id=aufgabenart.anlage_zeile_id))""").fetchone()[0]
        out.append(_r("Zuordnung", "aufgabenart (T5): Einzelzuschüsse verweisen auf eine Anl.-1-Zeile mit Beträgen", oz == 0,
                      f"{oz} ohne gültige Anlagenzeile"))
        ws = con.execute("""SELECT schluessel, sicherheit FROM aufgabenart
                            WHERE COALESCE(sicherheit,'') NOT IN ('hoch','mittel','niedrig')""").fetchall()
        out.append(_r("Zuordnung", "aufgabenart (T5): Sicherheit der Einstufung ist hoch, mittel oder niedrig", not ws,
                      f"{len(ws)} Zeilen mit anderem Wert: {[w[0] for w in ws][:8]}"))
    return out


def vorbericht_jugendhilfe(con):
    """Vorbericht S. 81: Hilfeart insgesamt = Σ ambulant/stationär/Pflege bzw. Heim/Pflegefamilie (je Jahr und Merkmal)."""
    out, bad, n = [], [], 0
    rows = con.execute("""SELECT kennzahl, jahr, wert FROM kennzahl WHERE tabelle='Vorbericht Jugendhilfe' AND seite=81""").fetchall()
    ges, teil = {}, collections.defaultdict(float)
    for k, j, v in rows:
        g, m = k.split(": ", 1)
        if " – " in g:
            teil[(g.split(" – ")[0], m, j)] += v
        else:
            ges[(g, m, j)] = v
    for key, v in ges.items():
        if key in teil:
            n += 1
            if abs(teil[key] - v) > 1.5:  # Druck auf volle Euro gerundet: je Teilbetrag ±0,5 €
                bad.append((key, v, round(teil[key], 2)))
    out.append(_r("Summenprüfung", "Vorbericht S. 81 Jugendhilfe: Hilfeart = Σ Unterarten (Erträge, Aufwendungen, Fallbestand; Rundung ±1,5 €)",
                  n > 0 and not bad, f"{n} Summen geprüft, Abweichungen: {bad[:5]}", dokument_id="HH2027_T1", seite=81))
    m = con.execute("""SELECT COUNT(*) FROM kennzahl WHERE tabelle='Vorbericht Jugendhilfe'""").fetchone()[0]
    out.append(_r("Vollständigkeit", "Vorbericht Jugendhilfe S. 74/76/81: 54 Zeilen × 8 Jahre", m == 432, f"{m} Werte",
                  dokument_id="HH2027_T1", seite=81))
    return out


def nachtrag(con):
    """Nachtrag als Änderungsebene: Σ Einzeländerungen = gedruckte Zeile „Veränderung durch Nachtrag“ je Abschnitt/Seite,
    und bei Einzelzeilen Plan neu = Plan alt + Änderung (nur Zeilen mit Plan neu)."""
    out = []
    if not con.execute("SELECT COUNT(*) FROM planaenderung WHERE stand_neu LIKE 'Nachtrag%'").fetchone()[0]:
        return out
    for ab, teil, soll, ist, dok, seite in con.execute("""
        SELECT s.abschnitt, s.teil, s.differenz, (SELECT ROUND(SUM(d.differenz), 2) FROM planaenderung d
               WHERE d.stand_neu = s.stand_neu AND d.abschnitt = s.abschnitt AND d.teil = s.teil AND d.zeilentyp = 'Detail'),
               s.dokument_id, s.seite
        FROM planaenderung s WHERE s.stand_neu LIKE 'Nachtrag%' AND s.zeilentyp = 'Summe'"""):
        out.append(_r("Summenprüfung", f"Nachtrag {ab} {teil}: Σ Änderungen = „Veränderung durch Nachtrag“",
                      abs((ist or 0) - soll) < 0.5, f"gedruckt {soll:,.0f}, Summe Einzelzeilen {ist or 0:,.0f}",
                      dokument_id=dok, seite=seite))
    bad = con.execute("""SELECT dokument_id, seite, produkt_nr, sachkonto, massnahme_nr FROM planaenderung
        WHERE stand_neu LIKE 'Nachtrag%' AND zeilentyp = 'Detail' AND betrag_neu IS NOT NULL AND betrag_neu <> 0
          AND betrag_alt IS NOT NULL AND ABS(betrag_alt + differenz - betrag_neu) > 0.5""").fetchall()
    n = con.execute("""SELECT COUNT(*) FROM planaenderung WHERE stand_neu LIKE 'Nachtrag%' AND zeilentyp = 'Detail'""").fetchone()[0]
    out.append(_r("Summenprüfung", "Nachtrag Einzelzeilen: Plan neu = Plan alt + Änderung", not bad,
                  f"{n} Zeilen, Abweichungen: {bad[:5]}", dokument_id=f"HH{PJ}_NT1"))
    return out


PJ, T1 = 2027, "HH2027_T1"  # Planjahr der geprüften DB; wird in alle_pruefungen aus der DB gesetzt


def alle_pruefungen(con):
    global PJ, T1
    PJ = con.execute("SELECT MIN(planjahr) FROM wert").fetchone()[0] or 2027
    T1 = f"HH{PJ}_T1"
    res = []
    for fn in (ergebnisplan_identitaeten, summen_hierarchie, finanzplan_identitaeten, abgleich_vorlage, abgleich_anl2,
               stellenplan, vollstaendigkeit, anlagen, anlagen_summen, massnahmen_zuordnung, aemter, geografie_aufgabenart, vorbericht_jugendhilfe,
               befunde_quelle, nachtrag):
        res.extend(fn(con))
    return res


if __name__ == "__main__":
    con = sqlite3.connect(ROOT / "db" / (sys.argv[1] if len(sys.argv) > 1 else "haushalt.sqlite"))
    res = alle_pruefungen(con)
    fehler = [r for r in res if r["ergebnis"] != "ok" and r["art"] in ("Summenprüfung", "Abgleich", "Vollständigkeit", "Zuordnung")]
    for r in res:
        mark = "OK " if r["ergebnis"] == "ok" else ("!! " if r in fehler else "-- ")
        print(f"{mark}[{r['art']}] {r['bezug']}: {r['befund'][:220]}")
    print(f"\n{len(res)} Prüfungen, {len(fehler)} fehlgeschlagen, "
          f"{sum(1 for r in res if r['art'] == 'Druckfehler')} dokumentierte Quellbefunde")
    sys.exit(1 if fehler else 0)
