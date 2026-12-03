"""Recherche im Haushaltsmodell 2027 (Kommandozeile).

Aufruf (Repo-Root):
  python3 -I scripts/suche.py <Suchbegriff>        Volltext: Produkte, Sachkonten, Ämter, Maßnahmen, Produktinfos, Seiten
  python3 -I scripts/suche.py produkt 36331        Produktblatt: Amt, Verantwortung, Ergebnisplan 2025–2030, Stellen, Kennzahlen
  python3 -I scripts/suche.py konto 533100         Sachkonto über alle Produkte, 2025–2030
  python3 -I scripts/suche.py amt 07               Amt/Berechtigungsbudget: Produkte, Summen 2025–2030, Stellen
  python3 -I scripts/suche.py budget 07            Teilhaushalt: Ergebnisplan-Zeilen 2025–2030

Alle Beträge in EUR mit Beleg (Dokument, Seite). Ergebnis 2025 = Rechnungsergebnis, 2026 = Ansatz Vorjahr,
2027 = Ansatz Planjahr (Beschlussvorlage BV 062/2026), 2028–2030 = Finanzplanung.
"""
import pathlib, sqlite3, sys

DB = pathlib.Path(__file__).resolve().parent.parent / "db" / "haushalt.sqlite"
JAHRE = [2025, 2026, 2027, 2028, 2029, 2030]


def eur(v):
    return "" if v is None else f"{v:,.0f}".replace(",", ".")


def tabelle(kopf, zeilen):
    w = [max(len(str(x)) for x in col) for col in zip(kopf, *zeilen)] if zeilen else [len(k) for k in kopf]
    print("  ".join(str(k).ljust(n) for k, n in zip(kopf, w)))
    for z in zeilen:
        print("  ".join((str(x).rjust(n) if i else str(x).ljust(n)) for i, (x, n) in enumerate(zip(z, w))))


def zeitreihe(con, where, args, gruppe="position"):
    q = f"""SELECT {gruppe}, jahr, SUM(betrag_eur), MIN(seite) FROM wert WHERE {where} AND planstand='Beschlussvorlage'
            AND anlage_zeile_id IS NULL GROUP BY {gruppe}, jahr ORDER BY MIN(zeile_nr), {gruppe}, jahr"""
    d, seiten = {}, {}
    for g, j, v, s in con.execute(q, args):
        d.setdefault(g, {})[j] = v
        seiten.setdefault(g, s)
    tabelle(["Position"] + [str(j) for j in JAHRE] + ["S."],
            [[g[:55]] + [eur(r.get(j)) for j in JAHRE] + [seiten[g]] for g, r in d.items()])


def volltext(con, begriff):
    print(f"# Objekte zu „{begriff}“")
    rows = con.execute("""SELECT o.typ, o.schluessel, o.bezeichnung, o.dokument_id, o.seite FROM objektsuche
                          JOIN suchobjekt o ON o.objekt_id = objektsuche.rowid
                          WHERE objektsuche MATCH ? ORDER BY rank LIMIT 30""", (begriff,)).fetchall()
    tabelle(["Typ", "Schlüssel", "Bezeichnung", "Dok", "S."], [[a, b, (c or "")[:70], d, e] for a, b, c, d, e in rows])
    print(f"\n# Produktinformationen")
    for titel, ab, txt in con.execute("""SELECT t.titel, b.schluessel, snippet(textsuche, 1, '[', ']', '…', 12)
            FROM textsuche JOIN textabschnitt t ON t.abschnitt_id = textsuche.rowid
            JOIN textabschnitt_bezug b ON b.abschnitt_id = t.abschnitt_id WHERE textsuche MATCH ? LIMIT 15""", (begriff,)):
        print(f"  {ab} {titel}: {txt}")
    print(f"\n# Seiten (Volltext)")
    for dok, s, txt in con.execute("""SELECT seite.dokument_id, seite.seite, snippet(seitensuche, 0, '[', ']', '…', 10)
            FROM seitensuche JOIN seite ON seite.rowid = seitensuche.rowid WHERE seitensuche MATCH ? ORDER BY rank LIMIT 20""",
                                   (begriff,)):
        print(f"  {dok} S. {s}: {' '.join(txt.split())}")


def produkt(con, nr):
    cols = ["bezeichnung", "budget_kz", "verantwortung", "personaleinsatz_vbe", "rechtsbindungsgrad", "seite_von", "seite_bis"]
    p = con.execute(f"SELECT {', '.join(cols)} FROM produkt WHERE produkt_nr=?", (nr,)).fetchone()
    if not p:
        sys.exit(f"Produkt {nr} nicht gefunden")
    p = dict(zip(cols, p))
    aemter = [f"{k} {b}" for k, b in con.execute("""SELECT b.budget_kz, b.bezeichnung FROM budget_produkt bp JOIN budget b
              ON b.budget_kz=bp.budget_kz AND b.art='Berechtigungsbudget' WHERE bp.produkt_nr=?""", (nr,))]
    print(f"# Produkt {nr} {p['bezeichnung']}  (Teilhaushalt {p['budget_kz']}, HH2027_T1 S. {p['seite_von']}–{p['seite_bis']})")
    print(f"Amt: {'; '.join(aemter) or '–'}\nVerantwortung: {p['verantwortung']}\nPersonaleinsatz (VbE): {p['personaleinsatz_vbe']}"
          f"\nRechtsbindungsgrad (lt. Plan): {p['rechtsbindungsgrad']}\n")
    print("## Teilergebnisplan (Produktzeilen)")
    zeitreihe(con, "plan='Ergebnisplan' AND ebene='produkt' AND produkt_nr=?", (nr,), "zeile_nr || ' ' || position")
    print("\n## Stellen (Teilstellenplan)")
    for r in con.execute("""SELECT stellenart, jahr, art, ROUND(SUM(anzahl),3) FROM stelle WHERE organisation=? AND zeilentyp='Detail'
                            GROUP BY stellenart, jahr, art""", (nr,)):
        print("  ", *r)
    print("\n## Grund-/Kennzahlen")
    d = {}
    for k, j, w in con.execute("SELECT kennzahl, jahr, wert FROM kennzahl WHERE produkt_nr=? ORDER BY spalte", (nr,)):
        d.setdefault(k, {})[j] = w
    tabelle(["Kennzahl"] + [str(j) for j in JAHRE], [[k[:50]] + [r.get(j, "") for j in JAHRE] for k, r in d.items()])


def konto(con, kto):
    print(f"# Sachkonto {kto} – je Produkt")
    zeitreihe(con, "ebene='konto' AND sachkonto=?", (kto,), "produkt_nr || ' ' || position")


def amt(con, kz):
    b = con.execute("SELECT bezeichnung, zuordnung_roh FROM budget WHERE budget_kz=? AND art='Berechtigungsbudget'", (kz,)).fetchone()
    if not b:
        sys.exit(f"Amt {kz} nicht gefunden (Kennungen: python3 -I scripts/suche.py Amt)")
    print(f"# Amt {kz} {b[0]}  (HH2027_T1 S. 15; Produkte lt. Druck: {b[1]})\n")
    rows = con.execute("""SELECT produkt_nr, bezeichnung, jahr, ordentliche_aufwendungen, ergebnis_nach_ilv FROM v_amt_produkt_ergebnis
                          WHERE amt_kz=? ORDER BY produkt_nr, jahr""", (kz,)).fetchall()
    d = {}
    for p, bez, j, a, e in rows:
        d.setdefault((p, bez), {})[j] = e
    print("## Ergebnis nach ILV je Produkt (Zeile 25)")
    tabelle(["Produkt"] + [str(j) for j in JAHRE], [[f"{p} {b}"[:50]] + [eur(r.get(j)) for j in JAHRE] for (p, b), r in d.items()])
    print("\n## Summe Amt")
    for r in con.execute("""SELECT jahr, art, produkte, ordentliche_ertraege, ordentliche_aufwendungen, ergebnis_nach_ilv FROM v_amt_ergebnis
                            WHERE amt_kz=? ORDER BY jahr""", (kz,)):
        print(f"  {r[0]} {r[1]:13s} Erträge {eur(r[3]):>14}  Aufwendungen {eur(r[4]):>14}  Ergebnis n. ILV {eur(r[5]):>14}")
    print("\n## Stellen (Teilstellenpläne der Produkte)")
    for r in con.execute("SELECT stellenart, jahr, art, stellen FROM v_amt_stellen WHERE amt_kz=? ORDER BY stellenart, jahr", (kz,)):
        print("  ", *r)


def budget(con, kz):
    print(f"# Teilhaushalt {kz} – Teilergebnisplan")
    zeitreihe(con, "plan='Ergebnisplan' AND ebene='budget' AND budget_kz=?", (kz,), "zeile_nr || ' ' || position")


if __name__ == "__main__":
    con = sqlite3.connect(DB)
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    fn = {"produkt": produkt, "konto": konto, "amt": amt, "budget": budget}.get(a[0].lower())
    fn(con, a[1]) if fn and len(a) > 1 else volltext(con, " ".join(a))
