"""Plausibilitätsprüfungen für die Vorjahres-DBs (db/haushalt_JJJJ.sqlite, Planjahre 2020–2023).

Ergänzt tests/test_plausibilitaet.py (läuft in build_db.py mit; Ergebnisse in Tabelle pruefung) um Prüfungen,
die nur für die Vorjahre Sinn ergeben:
  1. Kernprüfungen aus pruefung übernehmen (Zeilenidentitäten, Σ Budgets = Gesamt, Σ Produkte = Budget)
  2. Haushaltssatzung § 1 (Textseite des Plans) = Gesamtergebnis-/Gesamtfinanzplan, Spalte Planjahr
  3. Ist-Spalte „Ergebnis JJJJ-2“ des Plans = Ergebnis-/Finanzrechnung des Jahresabschlusses (data/ja/ja_eckwerte.csv)
  4. Plan-Spalte des Jahresabschlusses („Plan JJJJ“, fortgeschriebener Ansatz) = Ansatz Planjahr bzw. Ansatz nach Nachtrag
  5. Nachtrag (falls vorhanden): bisheriger Ansatz ± Änderung = neu; Σ Budgets = Gesamt; bisheriger Ansatz vs. Beschluss-Druck
  6. Folgejahr (falls DB vorhanden): Spalte „Ansatz Vorjahr“ im Plan JJJJ+1 = Ansatz JJJJ (nach Nachtrag)

Aufruf (Repo-Root): python3 -I tests/plausi_vorjahre.py <jahr> [ja_eckwerte.csv]
Exit-Code 0 auch bei Befunden – Befunde sind Prüfergebnisse, keine Programmfehler.
"""
import collections, csv, pathlib, re, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOL = 1.0
# Konten ohne Zahlungswirkung (KomHVO LSA Kontenrahmen): 416 Erträge aus der Auflösung von Sonderposten,
# 547 Wertveränderungen/Wertberichtigungen, 57 Abschreibungen – für den Nachtragsabgleich im Finanzplan (Prüfung 6)
NICHT_ZAHLUNGSWIRKSAM = ("416", "547", "57")
JA_FR = {  # Finanzrechnung JA → (Zeile Gesamtfinanzplan)
    ("Laufende Verwaltungstätigkeit", "Einzahlungen"): 8, ("Laufende Verwaltungstätigkeit", "Auszahlungen"): 15,
    ("Laufende Verwaltungstätigkeit", "Saldo"): 16, ("Investitionstätigkeit", "Einzahlungen"): 19,
    ("Investitionstätigkeit", "Auszahlungen"): 22, ("Investitionstätigkeit", "Saldo"): 23,
    ("Finanzierungstätigkeit", "Einzahlungen"): 25, ("Finanzierungstätigkeit", "Auszahlungen"): 26,
    ("Finanzierungstätigkeit", "Saldo"): 27}
JA_ER = {("Ordentliches Ergebnis", "Erträge"): 9, ("Ordentliches Ergebnis", "Aufwendungen"): 17,
         ("Ordentliches Ergebnis", "Ergebnis"): 18, ("Jahresergebnis", "Jahresergebnis"): 22}
SATZUNG = [("Gesamtbetrag der Erträge", "Ergebnisplan", 9), ("Gesamtbetrag der Aufwendungen", "Ergebnisplan", 17),
           ("Einzahlungen aus laufender Verwaltungstätigkeit", "Finanzplan", 8),
           ("Auszahlungen aus laufender Verwaltungstätigkeit", "Finanzplan", 15),
           ("Einzahlungen aus der Investitionstätigkeit", "Finanzplan", 19),
           ("Auszahlungen aus der Investitionstätigkeit", "Finanzplan", 22),
           ("Einzahlungen aus der Finanzierungstätigkeit", "Finanzplan", 25),
           ("Auszahlungen aus der Finanzierungstätigkeit", "Finanzplan", 26)]

ergebnisse = []


def erg(nr, bezug, ok, befund):
    ergebnisse.append((nr, "OK " if ok else "!! ", bezug, befund))


def eur(x):
    return "–" if x is None else f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gesamt(con, plan, zeile, jahr, art):
    r = con.execute("""SELECT betrag_eur, dokument_id, seite FROM wert WHERE ebene='gesamt' AND plan=? AND zeile_nr=?
                       AND jahr=? AND art=? AND (plan<>'Finanzplan' OR bereich IS NOT NULL)""", (plan, zeile, jahr, art)).fetchone()
    return r if r else (None, None, None)


def main(jahr, ja_csv):
    con = sqlite3.connect(ROOT / "db" / f"haushalt_{jahr}.sqlite")
    # Hauptdokument des Hauptplanstands (2021 enthält zusätzlich Ist 2019 aus dem Entwurf, Planstand „Entwurf“)
    t1 = con.execute("""SELECT dokument_id FROM wert WHERE planstand=(SELECT MIN(planstand) FROM wert)
                        GROUP BY dokument_id ORDER BY COUNT(*) DESC""").fetchone()[0]

    # 1. Kernprüfungen aus build_db
    for bezug, befund, e in con.execute("""SELECT bezug, befund, ergebnis FROM pruefung WHERE pruef_art='Summenprüfung'
            AND (bezug LIKE 'Ergebnisplan%' OR bezug LIKE 'Finanzplan%' OR bezug LIKE 'Sachkonten%')"""):
        erg(1, bezug, e == "ok", befund[:400])

    # 2. Satzung § 1
    for s, txt in con.execute("SELECT seite, text FROM seite WHERE dokument_id=? AND text LIKE '%Gesamtbetrag der Erträge%' ORDER BY seite", (t1,)):
        for label, plan, z in SATZUNG:
            m = re.search(re.escape(label) + r"\s+auf\s+([\d.]+,\d{2})", txt)
            soll = float(m.group(1).replace(".", "").replace(",", ".")) if m else None
            ist, dok, seite = gesamt(con, plan, z, jahr, "Ansatz")
            ok = soll is not None and ist is not None and abs(soll - ist) <= TOL
            erg(2, f"Satzung § 1 (S. {s}) „{label}“ = {plan} Z. {z} ({dok} S. {seite})", ok,
                f"Satzung {eur(soll)} / Plan {eur(ist)}" + ("" if ok or soll is None or ist is None else f" / Differenz {eur(ist - soll)}"))
        break

    # 3./4. Jahresabschluss
    ja = [r for r in csv.DictReader(open(ja_csv), delimiter=";")] if pathlib.Path(ja_csv).exists() else []
    nt_neu = {}
    for plan, z, neu, s in con.execute("""SELECT abschnitt, CAST(substr(erlaeuterung, instr(erlaeuterung,'Zeile ')+6, 2) AS INTEGER),
            betrag_neu, seite FROM planaenderung WHERE stand_neu='Nachtrag1' AND budget_kz IS NULL AND erlaeuterung LIKE '% gesamt%'"""):
        nt_neu[(plan, z)] = (neu, s)
    for r in ja:
        jj = int(r["ja_jahr"])
        mp = re.fullmatch(r"(Ergebnis|Ist|Plan) (\d{4})", r["spalte"])
        if not mp or int(mp.group(2)) != jj:
            continue
        key = (r["abschnitt"], r["position"])
        plan, z = ("Ergebnisplan", JA_ER.get(key)) if r["rechenwerk"] == "Ergebnisrechnung" else ("Finanzplan", JA_FR.get(key))
        if z is None:
            continue
        betrag = float(r["betrag_eur"])
        if mp.group(1) in ("Ergebnis", "Ist") and jj in (jahr - 2, jahr - 1):
            ist, dok, seite = gesamt(con, plan, z, jj, "Ergebnis")
            if ist is None:
                continue
            ok = abs(ist - betrag) <= TOL
            erg(3, f"Ist {jj} {plan} Z. {z} ({dok} S. {seite}) = JA {jj} {r['abschnitt']}/{r['position']} ({r['dokument_id']} S. {r['seite']})",
                ok, f"Plan-Spalte Ergebnis {eur(ist)} / JA {eur(betrag)}" + ("" if ok else f" / Differenz {eur(ist - betrag)}"))
        if mp.group(1) == "Plan" and jj == jahr:
            if (plan, z) in nt_neu:
                ist, seite = nt_neu[(plan, z)]
                quelle = f"Nachtrag S. {seite}"
            else:
                ist, dok, seite = gesamt(con, plan, z, jahr, "Ansatz")
                quelle = f"{dok} S. {seite}"
            if ist is None:
                continue
            ok = abs(ist - betrag) <= TOL
            erg(4, f"Ansatz {jahr} {plan} Z. {z} ({quelle}) = JA-Spalte „Plan {jahr}“ ({r['dokument_id']} S. {r['seite']})", ok,
                f"Plan {eur(ist)} / JA {eur(betrag)}" + ("" if ok else f" / Differenz {eur(betrag - ist)} (überplanmäßige Fortschreibung o. Ä.)"))
    if not ja:
        erg(3, "Jahresabschluss-Eckwerte", False, f"{ja_csv} nicht vorhanden")

    # 5. Nachtrag
    nt = con.execute("""SELECT seite, abschnitt, budget_kz, erlaeuterung, betrag_alt, betrag_neu, differenz FROM planaenderung
                        WHERE stand_neu='Nachtrag1'""").fetchall()
    if nt:
        ohne = [x for x in nt if x[4] is None]
        erg(5, "Nachtrag: je Planzeile bisheriger Ansatz und neuer Ansatz erfasst", True,
            f"{len(nt)} Zeilen; ohne bisherigen Ansatz {len(ohne)} (Saldozeilen Teilfinanzplan ohne gedruckte Änderung)")
        # Σ Budgets = Gesamt (Ergebnisplan, neu)
        bad = []
        for z in range(1, 23):
            g = [x for x in nt if x[1] == "Ergebnisplan" and x[2] is None and f"Zeile {z}:" in x[3]]
            b = [x for x in nt if x[1] == "Ergebnisplan" and x[2] is not None and f"Zeile {z}:" in x[3]]
            if g and b:
                for i, name in ((4, "alt"), (5, "neu")):
                    sb = sum(x[i] or 0 for x in b)
                    if abs(sb - (g[0][i] or 0)) > TOL:
                        bad.append(f"Z{z} {name}: Σ Budgets {eur(sb)} ≠ Gesamt {eur(g[0][i])}")
        erg(5, "Nachtrag Ergebnisplan: Σ Teilhaushalte = Gesamt (bisheriger und neuer Ansatz, Zeilen 1–22)", not bad,
            "; ".join(bad[:6]) or "alle Zeilen stimmen")
        # bisheriger Ansatz (Nachtrag) vs. Beschluss-Druck, Gesamt
        for z, name in ((9, "Ordentliche Erträge"), (17, "Ordentliche Aufwendungen"), (22, "Jahresergebnis")):
            g = [x for x in nt if x[1] == "Ergebnisplan" and x[2] is None and f"Zeile {z}:" in x[3]]
            if g:
                b, dok, s = gesamt(con, "Ergebnisplan", z, jahr, "Ansatz")
                ok = abs(g[0][4] - b) <= TOL
                erg(5, f"Nachtrag „bisheriger Ansatz“ {name} (S. {g[0][0]}) = Plan-Druck ({dok} S. {s})", ok,
                    f"Nachtrag {eur(g[0][4])} / Plan-Druck {eur(b)}" + ("" if ok else f" / Differenz {eur(g[0][4] - b)}"))
        # bisheriger Ansatz je Teilhaushalt vs. Beschluss-Druck
        abw = []
        for s, ab, kz, er, alt, neu, d in nt:
            if ab != "Ergebnisplan" or kz is None or alt is None:
                continue
            mz = re.search(r"Zeile (\d+)", er or "")
            if not mz:  # Nachtrag auf Kontoebene (HH 2025/2026: 1. Nachtrag je Konto, keine Planzeile)
                continue
            z = int(mz.group(1))
            if z not in (9, 17):
                continue
            b = con.execute("""SELECT betrag_eur FROM wert WHERE ebene='budget' AND plan='Ergebnisplan' AND budget_kz=? AND zeile_nr=?
                               AND jahr=? AND art='Ansatz'""", (kz, z, jahr)).fetchone()
            if b and abs(b[0] - alt) > TOL:
                abw.append(f"TH {kz} Z{z}: Nachtrag {eur(alt)} / Plan {eur(b[0])}")
        erg(5, "Nachtrag „bisheriger Ansatz“ je Teilhaushalt (Z. 9/17) = Plan-Druck", not abw,
            f"{len(abw)} Abweichungen: " + "; ".join(abw[:8]) if abw else "alle stimmen")

    # 6. Folgejahr: Spalte Ansatz Vorjahr. Hat der Nachtrag keine Gesamtzeilen (nur Veränderungsliste, z. B. HH 2025),
    #    wird der Plan um die Veränderungen ergänzt: Ergebnisplan Z. 9/17/22 aus Erträgen/Aufwendungen, Finanzplan
    #    Z. 8/15 ohne nicht zahlungswirksame Konten (NICHT_ZAHLUNGSWIRKSAM), Z. 19/22 aus dem Investitionsplan,
    #    Z. 25/26 aus der Finanzierungstätigkeit. Σ Einzelposten muss der gedruckten Veränderungssumme entsprechen.
    nt_delta, nt_seiten = {}, set()
    if not nt_neu:
        zuord = {("Ergebnisplan", "Erträge"): [("Ergebnisplan", 9, 1), ("Ergebnisplan", 22, 1), ("Finanzplan", 8, 1)],
                 ("Ergebnisplan", "Aufwendungen"): [("Ergebnisplan", 17, 1), ("Ergebnisplan", 22, -1), ("Finanzplan", 15, 1)],
                 ("Investitionsplan", "Einzahlungen"): [("Finanzplan", 19, 1)],
                 ("Investitionsplan", "Auszahlungen"): [("Finanzplan", 22, 1)],
                 ("Finanzierungstätigkeit", "Einzahlungen"): [("Finanzplan", 25, 1)],
                 ("Finanzierungstätigkeit", "Auszahlungen"): [("Finanzplan", 26, 1)]}
        detail, summe = collections.defaultdict(float), collections.defaultdict(float)
        for ab, teil, konto, d, typ, s in con.execute(
                """SELECT abschnitt, teil, sachkonto, differenz, zeilentyp, seite FROM planaenderung
                   WHERE stand_neu='Nachtrag1' AND zeilentyp IN ('Detail', 'Summe')"""):
            if (ab, teil) not in zuord:
                continue
            nt_seiten.add(s)
            if typ == "Summe":
                summe[(ab, teil)] += d
                continue
            detail[(ab, teil)] += d
            for plan, z, f_ in zuord[(ab, teil)]:
                if plan == "Finanzplan" and z in (8, 15) and str(konto or "").startswith(NICHT_ZAHLUNGSWIRKSAM):
                    continue
                nt_delta[(plan, z)] = nt_delta.get((plan, z), 0.0) + f_ * d
        if detail:
            bad = [k for k in set(detail) | set(summe) if abs(detail[k] - summe[k]) > TOL]
            erg(6, "Nachtrag: Σ Einzelveränderungen = gedruckte Veränderungssumme", not bad,
                f"{len(detail)} Abschnitte, {len(bad)} Abweichungen {bad}")
    f = ROOT / "db" / f"haushalt_{jahr + 1}.sqlite"
    if f.exists():
        c2 = sqlite3.connect(f)
        for plan, zeilen in (("Ergebnisplan", (9, 17, 22)), ("Finanzplan", (8, 15, 19, 22, 25, 26))):
            for z in zeilen:
                v2 = c2.execute("""SELECT betrag_eur, dokument_id, seite FROM wert WHERE ebene='gesamt' AND plan=? AND zeile_nr=? AND jahr=?
                                   AND art='Ansatz' AND (plan<>'Finanzplan' OR bereich IS NOT NULL)""", (plan, z, jahr)).fetchone()
                if (plan, z) in nt_neu:
                    v1, q = nt_neu[(plan, z)][0], f"Nachtrag S. {nt_neu[(plan, z)][1]}"
                else:
                    v1, dok, s = gesamt(con, plan, z, jahr, "Ansatz")
                    q = f"{dok} S. {s}"
                    if nt_delta and v1 is not None:
                        v1 += nt_delta.get((plan, z), 0.0)
                        q += f" + Veränderungen 1. Nachtrag S. {'/'.join(map(str, sorted(nt_seiten)))}"
                if v2 is None or v1 is None:
                    continue
                ok = abs(v1 - v2[0]) <= TOL
                erg(6, f"Ansatz {jahr} {plan} Z. {z}: Plan {jahr} ({q}) = Spalte „Ansatz Vorjahr“ Plan {jahr + 1} ({v2[1]} S. {v2[2]})", ok,
                    f"{eur(v1)} / {eur(v2[0])}" + ("" if ok else f" / Differenz {eur(v2[0] - v1)}"))

    # 7. Zusätzlicher Planstand „Entwurf“ (2021: Ist 2019 je Produkt aus dem Entwurf HH 2021; 2022: Ist 2020 und
    #    Ansatz 2021 je Produkt aus dem Entwurf HH 2022): in sich stimmig (Σ Sachkonten = Produkt, Σ Produkte =
    #    Teilhaushalt, soweit im Entwurf gedruckt); Ansatz: Σ Produkte = Gesamtplan des Beschlusses; Ist: Abstand zum
    #    Beschluss-Druck und zum Jahresabschluss nur als Information (vorläufiges Ist, Abweichung möglich)
    for art in [r[0] for r in con.execute("SELECT DISTINCT art FROM wert WHERE planstand='Entwurf' ORDER BY art DESC")]:
        def summe(sql):
            return {r[:-1]: r[-1] for r in con.execute(sql)}
        basis = f"FROM wert WHERE planstand='Entwurf' AND plan='Ergebnisplan' AND art='{art}'"
        lbl = "Ist" if art == "Ergebnis" else art
        pb = summe(f"SELECT budget_kz, zeile_nr, jahr, SUM(betrag_eur) {basis} AND ebene='produkt' GROUP BY 1,2,3")
        bb = summe(f"SELECT budget_kz, zeile_nr, jahr, betrag_eur {basis} AND ebene='budget'")
        bad = [k for k in bb if k not in pb or abs(pb[k] - bb[k]) > TOL]
        if bb:  # 2022: Teilhaushalte nur aus dem Beschluss übernommen
            erg(7, f"Entwurf: Σ Produkte = Teilhaushalt ({lbl})", not bad, f"{len(bb)} Summen, {len(bad)} Abweichungen {bad[:3]}")
        kp = summe(f"SELECT produkt_nr, zeile_nr, jahr, SUM(betrag_eur) {basis} AND ebene='konto' GROUP BY 1,2,3")
        pp = summe(f"SELECT produkt_nr, zeile_nr, jahr, betrag_eur {basis} AND ebene='produkt'")
        bad = [k for k in kp if k not in pp or abs(kp[k] - pp[k]) > TOL]
        erg(7, f"Entwurf: Σ Sachkonten = Produktzeile ({lbl})", not bad, f"{len(kp)} Summen, {len(bad)} Abweichungen {bad[:3]}")
        j = next(iter({k[2] for k in pb}))
        for z in (9, 17, 18):
            ent = sum(v for (kz, zz, jj), v in pb.items() if zz == z)
            bes, dok, s = gesamt(con, "Ergebnisplan", z, j, art)
            if art != "Ergebnis":
                ok = bes is not None and abs(ent - bes) <= TOL
                erg(7, f"Ansatz {j} Z. {z}: Entwurf (Σ Produkte) = Beschluss ({dok} S. {s})", ok, f"{eur(ent)} / {eur(bes)}")
                continue
            ja_w = next((float(r["betrag_eur"]) for r in ja if int(r["ja_jahr"]) == j and r["rechenwerk"] == "Ergebnisrechnung"
                         and (r["abschnitt"], r["position"]) == {9: ("Ordentliches Ergebnis", "Erträge"),
                                                                 17: ("Ordentliches Ergebnis", "Aufwendungen"),
                                                                 18: ("Ordentliches Ergebnis", "Ergebnis")}[z]
                         and r["spalte"] == f"Ergebnis {j}"), None)
            erg(7, f"Info Ist {j} Z. {z}: Entwurf (Σ Produkte) / Beschluss ({dok} S. {s}) / Jahresabschluss", True,
                f"{eur(ent)} / {eur(bes)} / {eur(ja_w)}")

    print(f"Plausibilitätsprüfung Vorjahre – Planjahr {jahr} (db/haushalt_{jahr}.sqlite)\n")
    for nr, mark, bezug, befund in ergebnisse:
        print(f"{mark}[{nr}] {bezug}: {befund}")
    n_bad = sum(1 for e in ergebnisse if e[1].startswith("!!"))
    print(f"\n{len(ergebnisse)} Prüfungen, {len(ergebnisse) - n_bad} ok, {n_bad} Befunde")


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "data" / "ja" / "ja_eckwerte.csv"))
