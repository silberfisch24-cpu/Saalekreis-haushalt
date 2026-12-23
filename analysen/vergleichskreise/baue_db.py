"""Baut je Vergleichskreis die SQLite-Datei aus <kuerzel>/daten/*.csv, rechnet Änderungsfassungen und prüft Summen.

Aufruf (Repo-Root): python3 -I analysen/vergleichskreise/baue_db.py [kuerzel …]     ohne Angabe: alle Kreise mit daten/
Ausgabe: <kuerzel>/vergleich_<kuerzel>.sqlite (nur neu geschrieben, wenn sich der Inhalt ändert) und <kuerzel>/PRUEFBERICHT.md
Abbruch (Exit 1) bei Formfehlern und bei Summenabweichungen, die nicht in daten/erklaerungen.csv stehen. Regeln: README.md.
"""
import csv, pathlib, sqlite3, sys, tempfile
from collections import Counter, defaultdict

HIER = pathlib.Path(__file__).resolve().parent
GEM = HIER / "gemeinsam"
csv.field_size_limit(10 ** 8)
# Zeile → übergeordnete Zeilen mit Vorzeichen; Zwischensalden sind schon aufgelöst
ELTERN = {
    "Ergebnisplan": {**{z: {9: 1, 18: 1, 22: 1, 25: 1} for z in range(1, 9)}, **{z: {17: 1, 18: -1, 22: -1, 25: -1} for z in range(10, 17)},
                     19: {21: 1, 22: 1, 25: 1}, 20: {21: -1, 22: -1, 25: -1}, 23: {25: 1}, 24: {25: -1}},
    "Finanzplan": {**{z: {8: 1, 16: 1, 24: 1, 28: 1, 30: 1} for z in range(1, 8)}, **{z: {15: 1, 16: -1, 24: -1, 28: -1, 30: -1} for z in range(9, 15)},
                   **{z: {19: 1, 23: 1, 24: 1, 28: 1, 30: 1} for z in (17, 18)}, **{z: {22: 1, 23: -1, 24: -1, 28: -1, 30: -1} for z in (20, 21)},
                   25: {27: 1, 28: 1, 30: 1}, 26: {27: -1, 28: -1, 30: -1}, 29: {30: 1}},
    "Investition": {**{z: {8: 1, 16: 1} for z in range(1, 8)}, **{z: {15: 1, 16: -1} for z in range(9, 15)}},
}
# Gesamtbeträge aus § 1 der Haushaltssatzung → Plan und Zeilen im Gesamtplan
SATZUNG = {
    "Gesamtbetrag der Erträge": ("Ergebnisplan", (9, 19)), "Gesamtbetrag der Aufwendungen": ("Ergebnisplan", (17, 20)),
    "Einzahlungen aus laufender Verwaltungstätigkeit": ("Finanzplan", (8,)), "Auszahlungen aus laufender Verwaltungstätigkeit": ("Finanzplan", (15,)),
    "Einzahlungen aus Investitionstätigkeit": ("Finanzplan", (19,)), "Auszahlungen aus Investitionstätigkeit": ("Finanzplan", (22,)),
    "Einzahlungen aus Finanzierungstätigkeit": ("Finanzplan", (25,)), "Auszahlungen aus Finanzierungstätigkeit": ("Finanzplan", (26,)),
}
SCHLUESSEL = ("plan", "ebene", "schluessel", "th_nr", "zeile_nr", "sachkonto", "unterkonto", "jahr", "wertart")


def lies(pfad):
    with open(pfad, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def lade(con, daten, fehler):
    """CSV → Tabellen. Unbekannte Spalten und Tabellen sind Fehler, leere Felder werden NULL bzw. Standardwert."""
    tabellen = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT IN ('geltend') ORDER BY rowid")]
    for p in sorted(daten.glob("*.csv")):
        if p.stem not in tabellen and p.stem != "erklaerungen":
            fehler.append(f"{p.name}: keine Tabelle dieses Namens")
    for t in tabellen:
        p = daten / f"{t}.csv"
        if not p.exists():
            continue
        spalten = {r[1]: r for r in con.execute(f"PRAGMA table_info({t})")}
        for nr, z in enumerate(lies(p), 2):
            if None in z or None in z.values() or set(z) - set(spalten):
                fehler.append(f"{p.name} Zeile {nr}: Spalten passen nicht zum Schema")
                break
            feld = {}
            for k, v in z.items():
                if v == "":
                    if spalten[k][4] is not None:
                        continue                     # Standardwert der Tabelle
                    v = None
                feld[k] = v
            try:
                con.execute(f"INSERT INTO {t} ({','.join(feld)}) VALUES ({','.join('?' * len(feld))})", list(feld.values()))
            except sqlite3.Error as e:
                fehler.append(f"{p.name} Zeile {nr}: {e}")
                if len(fehler) > 40:
                    return


def fassungen(con):
    """{(Haushaltsjahr, Fassung): Kette von der Fassung bis zur Basis}, in zeitlicher Reihenfolge."""
    f = {(r[0], r[1]): r for r in con.execute("SELECT haushaltsjahr, fassung, basis_fassung, geltend FROM fassung ORDER BY haushaltsjahr, rang")}
    ketten = {}
    for (hj, name), r in f.items():
        kette, akt = [name], r[2]
        while akt:
            if (hj, akt) not in f or akt in kette:
                raise SystemExit(f"fassung {name}: Basisfassung {akt} fehlt oder läuft im Kreis")
            kette.append(akt)
            akt = f[(hj, akt)][2]
        ketten[(hj, name)] = (kette, r[3])
    return ketten


def wirksam(con, hj, kette):
    """Zeilen, die in der Fassung kette[0] gelten: {Schlüssel: Zeile}; frühere Glieder der Kette gehen vor."""
    aus = {}
    for name in kette:
        for r in con.execute(f"SELECT rowid AS rid, * FROM wert WHERE haushaltsjahr=? AND fassung=?", (hj, name)):
            aus.setdefault(tuple(r[s] for s in SCHLUESSEL), r)
    return aus


def rechne_aenderungen(con, hj, kette, fehler, pruef):
    """Neuer Ansatz = alter Ansatz + Änderung, fortgeschrieben auf Zeilen, Teilhaushalt und Gesamtplan. Gedrucktes geht vor."""
    name = kette[0]
    aend = con.execute("SELECT * FROM aenderung WHERE haushaltsjahr=? AND fassung=?", (hj, name)).fetchall()
    if not aend:
        return
    if len(kette) < 2:
        fehler.append(f"Fassung {name}: Änderungen ohne basis_fassung")
        return
    basis, gedruckt = wirksam(con, hj, kette[1:]), wirksam(con, hj, kette[:1])
    pos = {(r["plan"], int(r["zeile_nr"])): r["bezeichnung"] for r in lies(GEM / "positionen.csv")}
    th = defaultdict(set)
    for r in con.execute("SELECT produkt_nr, th_nr FROM produkt WHERE haushaltsjahr=?", (hj,)):
        th[r[0]].add(r[1])
    delta, beleg, bez, unbekannt = defaultdict(float), {}, {}, set()
    je_produkt = {k[0] for k in basis if k[1] == "produkt"}      # Pläne, die die Basisfassung je Produkt druckt
    for a in aend:
        if a["plan"] not in ELTERN or a["zeile_nr"] not in ELTERN[a["plan"]]:
            fehler.append(f"aenderung {a['produkt_nr']}/{a['sachkonto']}: Zeile {a['zeile_nr']} unbekannt")
            continue
        teile = th.get(a["produkt_nr"], set())
        t = a["th_nr"] or (next(iter(teile)) if len(teile) == 1 else None)
        if t is None:
            fehler.append(f"aenderung {a['produkt_nr']}: Produkt fehlt oder th_nr nicht eindeutig")
            continue
        orte = [("produkt", a["produkt_nr"], a["th_nr"]), ("teilhaushalt", t, ""), ("gesamt", "gesamt", "")]
        k0 = (a["plan"], *orte[0], a["zeile_nr"], a["sachkonto"], a["unterkonto"], a["jahr"], a["wertart"])
        if a["sachkonto"]:
            alt = basis[k0]["betrag_eur"] if k0 in basis else 0.0
            if a["alt_eur"] is not None and a["plan"] in je_produkt:
                pruef("Änderung: alter Ansatz", f"{name} {a['produkt_nr']}-{a['sachkonto']} {a['jahr']}", a["alt_eur"], alt, a["dokument_id"], a["pdf_seite"], 1)
            delta[k0] += a["differenz_eur"]
            beleg.setdefault(k0, a)
            bez.setdefault(k0, a["bezeichnung"])
        for ort in orte:
            for z, v in {a["zeile_nr"]: 1, **ELTERN[a["plan"]][a["zeile_nr"]]}.items():
                k = (a["plan"], *ort, z, "", "", a["jahr"], a["wertart"])
                delta[k] += v * a["differenz_eur"]
                beleg.setdefault(k, a)
                if a["alt_eur"] != 0:
                    unbekannt |= {k, k0}
    for k, d in delta.items():
        alt = basis.get(k)
        neu = round((alt["betrag_eur"] if alt else 0.0) + d, 2)
        if k in gedruckt:
            g = gedruckt[k]
            pruef("Änderung: gedruckter neuer Wert", f"{name} {k[0]} {k[2]} Z. {k[4]} {k[5]} {k[7]}", g["betrag_eur"], neu, g["dokument_id"], g["pdf_seite"], 1)
            continue
        if not alt and (k[1] != "produkt" or k in unbekannt):
            continue                                 # Ausgangswert ist im Plan nicht gedruckt: nichts erfinden
        if not alt and not k[5]:                     # Summenzeile fehlt, obwohl das Produkt Einzelzeilen druckt: ebenso
            einzel = sum(v[k[4]] * basis[e]["betrag_eur"] for z, v in ELTERN[k[0]].items() if k[4] in v and (e := (*k[:4], z, *k[5:])) in basis)
            if abs(einzel) >= 0.005:
                continue
        con.execute("INSERT INTO wert (haushaltsjahr, fassung, " + ",".join(SCHLUESSEL) + ", bezeichnung, betrag_eur, betrag_druck, herkunft, "
                    "dokument_id, pdf_seite) VALUES (" + ",".join("?" * 17) + ")",
                    (hj, name, *k, alt["bezeichnung"] if alt else bez.get(k) or pos[(k[0], k[4])], neu, "", "berechnet",
                     beleg[k]["dokument_id"], beleg[k]["pdf_seite"]))


def summenpruefung(con, hj, kette, pruef):
    """Unterkonten → Konto, Konten → Zeile, Zeilen → Summen/Salden, Produkte → Teilhaushalt, Teilhaushalte → Gesamtplan."""
    name, w = kette[0], wirksam(con, hj, kette)
    zeile, konten, unterkonten = {}, defaultdict(list), defaultdict(list)
    for k, r in w.items():
        konto = k[:6] + ("",) + k[7:]
        if k[6] and konto in w:                      # Konto und Unterkonten gedruckt: nur das Konto zählt zur Musterzeile
            unterkonten[konto].append(r["betrag_eur"])
        elif k[5]:
            konten[k[:5] + ("", "", k[7], k[8])].append(r["betrag_eur"])
        else:
            zeile[k] = r
    for k, betraege in unterkonten.items():
        r = w[k]
        pruef("Unterkonten → Konto", f"{name} {k[0]} {k[2]} Z. {k[4]} {k[5]} {k[7]}", r["betrag_eur"], sum(betraege), r["dokument_id"], r["pdf_seite"], len(betraege))
    for k, betraege in konten.items():
        if k in zeile:
            r = zeile[k]
            pruef("Konten → Zeile", f"{name} {k[0]} {k[2]} Z. {k[4]} {k[7]}", r["betrag_eur"], sum(betraege), r["dokument_id"], r["pdf_seite"], len(betraege))
        else:
            pruef("Konten → Zeile", f"{name} {k[0]} {k[2]} Z. {k[4]} {k[7]} (Zeile fehlt)", None, sum(betraege), None, None, 1)
    gruppen = defaultdict(dict)
    for k, r in zeile.items():
        if k[1] in ("gesamt", "teilhaushalt", "produkt"):
            gruppen[(k[0], k[1], k[2], k[3], k[7], k[8])][k[4]] = r
    # Druckt der Ergebnisplan je Produkt nur Ertrag, Aufwand, Personal und Ergebnis (9, 17, 10, 25), gibt es dort keine Zeilen zu summieren
    knapp = not {z for g, zz in gruppen.items() if g[:2] == ("Ergebnisplan", "produkt") for z in zz} & {*range(1, 9), *range(11, 17)}
    for g, zz in gruppen.items():
        if knapp and g[:2] == ("Ergebnisplan", "produkt"):
            if {9, 17, 25} <= set(zz):
                r = zz[25]
                pruef("Zeilen → Summe/Saldo", f"{name} {g[0]} {g[2]} Z. 25 {g[4]}", r["betrag_eur"], zz[9]["betrag_eur"] - zz[17]["betrag_eur"], r["dokument_id"], r["pdf_seite"], 2)
            continue
        for ziel in {z for e in ELTERN[g[0]].values() for z in e} & set(zz):
            teile = [(v[ziel], zz[z]["betrag_eur"]) for z, v in ELTERN[g[0]].items() if ziel in v and z in zz]
            r = zz[ziel]
            pruef("Zeilen → Summe/Saldo", f"{name} {g[0]} {g[2]} Z. {ziel} {g[4]}", r["betrag_eur"], sum(v * b for v, b in teile), r["dokument_id"], r["pdf_seite"], len(teile))
    th = defaultdict(set)
    for r in con.execute("SELECT produkt_nr, th_nr FROM produkt WHERE haushaltsjahr=?", (hj,)):
        th[r[0]].add(r[1])
    for unten, oben in (("produkt", "teilhaushalt"), ("teilhaushalt", "gesamt")):
        summe, n = defaultdict(float), Counter()
        for k, r in zeile.items():
            if k[1] != unten:
                continue
            ziel = "gesamt" if oben == "gesamt" else k[3] or (next(iter(th[k[2]])) if len(th[k[2]]) == 1 else "?")
            s = (k[0], oben, ziel, "", k[4], "", "", k[7], k[8])
            summe[s] += r["betrag_eur"]
            n[s] += 1
        plaene = {s[0] for s in summe}
        je_ziel = Counter()                          # Zahl der Produkte je Teilhaushalt und Jahr
        for p in {(k[0], *k[2:4], *k[7:9]) for k in zeile if k[1] == unten == "produkt"}:
            je_ziel[(p[0], p[2] or (next(iter(th[p[1]])) if len(th[p[1]]) == 1 else "?"), *p[3:])] += 1
        unten_gedruckt = {(s[0], s[4]) for s in summe}
        spalten_unten = {(s[0], s[7], s[8]) for s in summe}
        for k, r in zeile.items():
            if (k[0], k[7], k[8]) not in spalten_unten:
                continue                             # Jahresspalte ist auf der unteren Ebene gar nicht gedruckt
            if k[0] == "Finanzplan" and (k[0], k[4]) not in unten_gedruckt:
                continue                             # Teilfinanzpläne drucken oft nur die laufende Verwaltungstätigkeit (Zeilen 1–16)
            if knapp and k[0] == "Ergebnisplan" and unten == "produkt" and n[k] < je_ziel[(k[0], k[2], *k[7:9])]:
                continue                             # Eckwerte: nur Zeilen prüfen, die alle Produkte des Teilhaushalts haben
            if k[1] == oben and k[0] in plaene and k[8] != "VE":
                pruef(f"{unten.capitalize()}e → {oben.capitalize()}", f"{name} {k[0]} {k[2]} Z. {k[4]} {k[7]}", r["betrag_eur"], summe.get(k, 0.0), r["dokument_id"], r["pdf_seite"], max(n[k], 1))
        if oben == "gesamt" and "Investition" in plaene:     # Investitionsblöcke der Teilhaushalte gegen den Gesamtfinanzplan
            for k, r in zeile.items():
                inv = {19: 8, 22: 15, 23: 16}.get(k[4])
                s = ("Investition", oben, "gesamt", "", inv, "", "", k[7], k[8])
                if k[0] == "Finanzplan" and k[1] == oben and inv and s in summe:
                    pruef("Investitionen der Teilhaushalte → Finanzplan", f"{name} Finanzplan gesamt Z. {k[4]} {k[7]}", r["betrag_eur"], summe[s], r["dokument_id"], r["pdf_seite"], n[s])


def satzungspruefung(con, hj, kette, pruef):
    """Gesamtplan der Fassung gegen § 1 der Haushaltssatzung derselben Fassung."""
    w = wirksam(con, hj, kette)
    for r in con.execute("SELECT * FROM satzung WHERE haushaltsjahr=? AND fassung=? AND wert IS NOT NULL", (hj, kette[0])):
        if r["merkmal"] in SATZUNG:
            plan, zeilen = SATZUNG[r["merkmal"]]
            teile = [w[k]["betrag_eur"] for z in zeilen if (k := (plan, "gesamt", "gesamt", "", z, "", "", 2026, "Ansatz")) in w]
            pruef("Gesamtplan → Satzung", f"{kette[0]} {r['merkmal']}", r["wert"], sum(teile), r["dokument_id"], r["pdf_seite"], 1)


def freigabepruefung(con, ergebnisse, fehler):
    """README Regel 2: Werte sind erst verwendbar, wenn die geltende Fassung mit der beschlossenen Satzung übereinstimmt."""
    frei = sum(con.execute(f"SELECT COUNT(*) FROM {t} WHERE vergleichsstatus <> 'gesperrt'").fetchone()[0] for t in ("zuordnung", "kennzahl"))
    f = con.execute("SELECT fassung, textstand FROM fassung WHERE geltend = 1").fetchone()
    if not frei or not f:
        return
    belege = {e[1]: e[5] for e in ergebnisse if e[0] == "Gesamtplan → Satzung"}
    fehlt = [m for m in list(SATZUNG)[:2] if belege.get(f"{f['fassung']} {m}") not in ("ok", "Rundung")]
    if f["textstand"] == "Entwurf" or fehlt or any(v == "abweichung" for v in belege.values()):
        fehler.append(f"{frei} Werte sind freigegeben, aber die geltende Fassung ({f['textstand']}) stimmt nicht belegt mit der Satzung überein: {', '.join(fehlt) or 'Abweichung oder Entwurf'}")


def formpruefung(con, fehler):
    def liste(sql, text):
        for r in con.execute(sql).fetchall()[:20]:
            fehler.append(f"{text}: {' / '.join(str(x) for x in r)}")
    normen = {r["code"] for r in lies(GEM / "kennzahl_norm.csv")}
    themen = {r["code"] for r in lies(GEM / "themen.csv")}
    sk = {r["sk_produkt_nr"] for r in lies(GEM / "sk_produkte.csv")}
    for t, sp, erlaubt in (("kennzahl", "kennzahl_norm", normen), ("produkt", "thema", themen), ("textbezug", "thema", themen), ("zuordnung", "sk_produkt_nr", sk)):
        for (v,) in con.execute(f"SELECT DISTINCT {sp} FROM {t} WHERE {sp} IS NOT NULL AND {sp} <> ''"):
            if v not in erlaubt:
                fehler.append(f"{t}.{sp}: {v} steht nicht in der gemeinsamen Liste")
    liste("SELECT haushaltsjahr FROM fassung GROUP BY 1 HAVING SUM(geltend) <> 1", "Haushaltsjahr ohne genau eine geltende Fassung")
    liste("SELECT DISTINCT p.produkt_nr, p.bezeichnung FROM produkt p LEFT JOIN zuordnung z USING (haushaltsjahr, produkt_nr) WHERE z.produkt_nr IS NULL", "Produkt ohne Zuordnung")
    liste("SELECT DISTINCT w.schluessel, 'nur in wert' FROM wert w WHERE w.ebene='produkt' AND NOT EXISTS (SELECT 1 FROM produkt p WHERE p.haushaltsjahr=w.haushaltsjahr AND p.produkt_nr=w.schluessel)", "Produkt fehlt")
    liste("SELECT DISTINCT w.haushaltsjahr, w.fassung FROM wert w LEFT JOIN fassung f USING (haushaltsjahr, fassung) WHERE f.fassung IS NULL", "Fassung fehlt")
    for (t,) in con.execute("SELECT m.name FROM sqlite_master m WHERE m.type='table' AND m.name NOT IN ('geltend','pruefung','luecke')").fetchall():
        if "pdf_seite" in [r[1] for r in con.execute(f"PRAGMA table_info({t})")]:
            liste(f"SELECT DISTINCT t.dokument_id, t.pdf_seite FROM {t} t JOIN dokument d USING (dokument_id) WHERE t.pdf_seite < 1 OR t.pdf_seite > d.seiten", f"{t}: Seite außerhalb des Dokuments")


def baue(kreis):
    ordner, fehler, ergebnisse = HIER / kreis, [], []
    erklaert = {}
    if (ordner / "daten" / "erklaerungen.csv").exists():
        erklaert = {(r["pruef_art"], r["bezug"]): r["erklaerung"] for r in lies(ordner / "daten" / "erklaerungen.csv")}
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.executescript((GEM / "schema.sql").read_text(encoding="utf-8").replace("{KREIS}", kreis))
    lade(con, ordner / "daten", fehler)

    def pruef(art, bezug, gedruckt, berechnet, dok, seite, n):
        d = None if gedruckt is None else round(gedruckt - berechnet, 2)
        if d is None:
            e = "ok" if abs(berechnet) < 0.005 else "abweichung"
        elif abs(d) < 0.005:
            e = "ok"
        elif abs(d) <= 0.5 * (n + 1) and all(float(x).is_integer() for x in (gedruckt, round(berechnet, 2))):
            e = "Rundung"                            # Plan druckt volle EUR: höchstens 0,50 EUR je Summand
        else:
            e = "abweichung"
        text = erklaert.get((art, bezug))
        if e == "abweichung" and text:
            e = "erklärt"
        ergebnisse.append((art, bezug, gedruckt, round(berechnet, 2), d, e, text if e == "erklärt" else None, dok, seite))

    if not fehler:
        ketten = fassungen(con)
        for (hj, _), (kette, _) in ketten.items():
            rechne_aenderungen(con, hj, kette, fehler, pruef)
        for (hj, _), (kette, gilt) in ketten.items():
            summenpruefung(con, hj, kette, pruef)
            satzungspruefung(con, hj, kette, pruef)
            if gilt:
                con.executemany("INSERT INTO geltend VALUES (?)", sorted((r["rid"],) for r in wirksam(con, hj, kette).values()))
        formpruefung(con, fehler)
        freigabepruefung(con, ergebnisse, fehler)
    con.executemany("INSERT INTO pruefung (pruef_art, bezug, gedruckt, berechnet, differenz, ergebnis, erklaerung, dokument_id, pdf_seite) VALUES (?,?,?,?,?,?,?,?,?)", [e for e in ergebnisse if e[5] != "ok"])
    zahl = Counter((e[0], e[5]) for e in ergebnisse)
    for art in sorted({e[0] for e in ergebnisse}):
        con.execute("INSERT INTO pruefung (pruef_art, bezug, ergebnis) VALUES (?,?,'ok')", (art, f"{zahl[(art, 'ok')]} Prüfungen ohne Abweichung"))
    con.commit()
    schreibe(con, ordner / f"vergleich_{kreis}.sqlite")
    offen = [e for e in ergebnisse if e[5] == "abweichung"]
    bericht(con, kreis, zahl, offen, fehler, ordner)
    print(f"{kreis}: {len(ergebnisse)} Summenprüfungen, {len(offen)} offene Abweichungen, {len(fehler)} Formfehler")
    for t in fehler[:25] + [f"Abweichung {e[0]} | {e[1]}: gedruckt {e[2]}, berechnet {e[3]}" for e in offen[:25]]:
        print("   !! " + t)
    return not fehler and not offen


def schreibe(con, ziel):
    """Datei nur ersetzen, wenn sich der Inhalt ändert (SQLite-Versionen schreiben sonst andere Bytes, die Drift-Prüfung würde rot)."""
    if ziel.exists():
        alt = sqlite3.connect(f"file:{ziel}?mode=ro", uri=True)
        try:
            if list(alt.iterdump()) == list(con.iterdump()):
                return
        except sqlite3.Error:
            pass
        finally:
            alt.close()
    with tempfile.TemporaryDirectory(dir=ziel.parent) as tmp:
        neu = pathlib.Path(tmp) / "neu.sqlite"
        con.execute("VACUUM INTO ?", (str(neu),))
        neu.replace(ziel)


def bericht(con, kreis, zahl, offen, fehler, ordner):
    name = {r["kuerzel"]: r["name"] for r in lies(GEM / "kreise.csv")}[kreis]
    z = [f"# Prüfbericht {name}", "", "Automatisch erzeugt von `baue_db.py`, nicht von Hand ändern.", "",
         f"**{'Ohne offene Abweichung' if not offen and not fehler else 'OFFEN'}:** {sum(zahl.values())} Summenprüfungen, "
         f"{len(offen)} offene Abweichungen, {len(fehler)} Formfehler.", "", "## Umfang", "", "| Tabelle | Zeilen |", "|---|---:|"]
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT IN ('geltend','pruefung') ORDER BY rowid").fetchall():
        z.append(f"| {t} | {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]} |")
    z += ["", "## Summenprüfungen", "", "| Prüfung | ok | Rundung | erklärt | offen |", "|---|---:|---:|---:|---:|"]
    for art in sorted({a for a, _ in zahl}):
        z.append(f"| {art} | " + " | ".join(str(zahl[(art, e)]) for e in ("ok", "Rundung", "erklärt", "abweichung")) + " |")
    z += ["", "## Vergleichsstatus der Produkte", "", "| Status | Zuordnungen |", "|---|---:|"]
    z += [f"| {r[0]} | {r[1]} |" for r in con.execute("SELECT vergleichsstatus, COUNT(*) FROM zuordnung GROUP BY 1 ORDER BY 1")]
    erkl = con.execute("SELECT bezug, differenz, erklaerung FROM pruefung WHERE ergebnis='erklärt' ORDER BY rowid").fetchall()
    if erkl:
        z += ["", "## Erklärte Abweichungen", ""] + [f"- {r[0]}: {r[1]} EUR. {r[2]}" for r in erkl]
    luecken = con.execute("SELECT bereich, bezug, art, text FROM luecke ORDER BY rowid").fetchall()
    if luecken:
        z += ["", "## Lücken", ""] + [f"- {r[0]}{' ' + r[1] if r[1] else ''} ({r[2]}): {r[3]}" for r in luecken]
    (ordner / "PRUEFBERICHT.md").write_text("\n".join(z) + "\n", encoding="utf-8")


def main():
    kreise = sys.argv[1:] or [r["kuerzel"] for r in lies(GEM / "kreise.csv") if (HIER / r["kuerzel"] / "daten").is_dir()]
    sys.exit(0 if all([baue(k) for k in kreise]) else 1)


if __name__ == "__main__":
    main()
