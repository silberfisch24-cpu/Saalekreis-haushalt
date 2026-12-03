"""Quellseitenliste: je Datensatz der DB die Belegdokumente und Seiten (für Prüfung und Nachvollziehbarkeit).

Aufruf (Repo-Root, nach build_db.py): python3 -I scripts/bericht_quellseiten.py → data/hh2027/pruefberichte/quellseiten.md
"""
import pathlib, sqlite3, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "haushalt.sqlite"
OUT = ROOT / "data" / "hh2027" / "pruefberichte" / "quellseiten.md"


def bereiche(seiten):
    """[1,2,3,5,7,8] → '1–3, 5, 7–8'"""
    s = sorted(set(seiten))
    out, a = [], None
    for i, x in enumerate(s):
        if a is None:
            a = x
        if i + 1 == len(s) or s[i + 1] != x + 1:
            out.append(f"{a}" if a == x else f"{a}–{x}")
            a = None
    return ", ".join(out)


DATENSAETZE = [
    ("Gesamtergebnisplan", "wert", "plan='Ergebnisplan' AND ebene='gesamt'"),
    ("Gesamtfinanzplan", "wert", "plan='Finanzplan' AND ebene='gesamt'"),
    ("Teilergebnispläne – Budgetebene (Teilhaushalte 01–10)", "wert", "plan='Ergebnisplan' AND ebene='budget'"),
    ("Teilfinanzpläne – Budgetebene", "wert", "plan='Finanzplan' AND ebene='budget'"),
    ("Teilergebnispläne – Produktebene", "wert", "plan='Ergebnisplan' AND ebene='produkt'"),
    ("Teilergebnis-/Teilfinanzpläne – Sachkonten", "wert", "ebene='konto' AND anlage_zeile_id IS NULL AND planstand='Beschlussvorlage'"),
    ("Verpflichtungsermächtigungen (Teilfinanzpläne Sp. 7, VE-Verteilung)", "wert", "plan='VE' AND anlage_zeile_id IS NULL AND planstand='Beschlussvorlage'"),
    ("Anl. 1 Vorbericht – Zuweisungen und Zuschüsse", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Anl1_Zuschuesse')"),
    ("Anl. 2 Vorbericht – Erhaltungsaufwand", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Anl2_Erhaltung')"),
    ("Anl. 3 Vorbericht – Investitionsprogramm", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Anl3_Investitionen')"),
    ("Anl. 4 Vorbericht – bewegliches Anlagevermögen", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Anl4_BeweglichesAV')"),
    ("Übersicht Verpflichtungsermächtigungen", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='VE_Uebersicht')"),
    ("Übersicht Verbindlichkeiten", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Verbindlichkeiten')"),
    ("Übersicht Rücklagen", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Ruecklagen')"),
    ("Zuwendungen an Fraktionen", "wert", "anlage_zeile_id IN (SELECT zeile_id FROM anlage_zeile WHERE anlage='Fraktionen')"),
    ("Anl. 2 BV – Entwurfswerte geänderter Positionen", "wert", "planstand='Entwurf'"),
    ("Anl. 2 BV – Änderungen zum Entwurf", "planaenderung", "1=1"),
    ("Stellenplan – Kernverwaltung", "stelle", "bereich='Kernverwaltung'"),
    ("Stellenplan – Sondervermögen", "stelle", "bereich='Sondervermögen'"),
    ("Stellenplan – Teilstellenpläne je Produkt", "stelle", "bereich='Teilplan'"),
    ("Stellenplan – Nachwuchs, Projekt-, befristete Stellen", "stelle", "bereich='Nachwuchs'"),
    ("Grund-/Kennzahlen der Produktblätter", "kennzahl", "produkt_nr IS NOT NULL"),
    ("Vorbericht – Stellenübersicht 2022–2027", "kennzahl", "tabelle='Vorbericht Stellenübersicht'"),
    ("Produkte (Stammdaten, Produktinformationen)", "produkt", "1=1"),
    ("Ämter/Berechtigungs- und Querbudgets → Produkte", "budget_produkt", "1=1"),
    ("Anl. 3 Anh. 2 BV – Saldo lfd. Verwaltungstätigkeit der Gemeinden", "gemeinde_wert", "1=1"),
]


def main():
    con = sqlite3.connect(DB)
    titel = dict(con.execute("SELECT dokument_id, titel FROM dokument"))
    md = [f"# Quellseitenliste Haushalt 2027 (Beschlussvorlage BV 062/2026) – Stand {datetime.date.today():%d.%m.%Y}", "",
          "Je Datensatz: Belegdokument, Seiten und Anzahl der Werte in `db/haushalt.sqlite`. Jede einzelne Zahl trägt",
          "zusätzlich `dokument_id` und `seite` in ihrer Zeile.", "",
          "| Datensatz | Tabelle | Dokument | Seiten | Werte |", "|---|---|---|---|---:|"]
    for name, tab, where in DATENSAETZE:
        if tab == "produkt":
            rows = con.execute("SELECT dokument_id, seite_von, seite_bis FROM produkt").fetchall()
            by = {}
            for d, a, b in rows:
                by.setdefault(d, []).extend(range(a, b + 1))
            for d, s in by.items():
                md.append(f"| {name} | {tab} | {d} | {bereiche(s)} | {len(rows)} |")
            continue
        for d, n in con.execute(f"SELECT dokument_id, COUNT(*) FROM {tab} WHERE {where} GROUP BY dokument_id"):
            s = [r[0] for r in con.execute(f"SELECT DISTINCT seite FROM {tab} WHERE {where} AND dokument_id=?", (d,))]
            md.append(f"| {name} | {tab} | {d} | {bereiche(s)} | {n:,} |".replace(f"{n:,}", f"{n:,}".replace(",", ".")))
    md += ["", "## Dokumente", "", "| dokument_id | Titel | Seiten | Textebene | geladen |", "|---|---|---:|---|---|"]
    for d, t, s, te, g in con.execute("SELECT dokument_id, titel, seiten, textebene, geladen FROM dokument ORDER BY haushaltsjahr DESC, dokument_id"):
        md.append(f"| {d} | {t} | {s or ''} | {te or ''} | {'ja' if g else 'nur registriert'} |")
    md += ["", "## Seiten ohne Textebene (OCR mit tesseract, Hilfsfassung für die Volltextsuche)", "",
           "| dokument_id | Seiten | davon mit OCR-Text |", "|---|---|---:|"]
    for d, n, mt in con.execute("""SELECT dokument_id, COUNT(*), SUM(length(trim(text)) > 20) FROM seite
                                   WHERE verfahren='ocr-tesseract' GROUP BY dokument_id ORDER BY dokument_id"""):
        s = [r[0] for r in con.execute("SELECT seite FROM seite WHERE verfahren='ocr-tesseract' AND dokument_id=?", (d,))]
        md.append(f"| {d} | {bereiche(s)} | {mt} |")
    md += ["", "Teil I: Die Seiten ohne Textebene (1, 2, 8, 119, 125, 302, 348, 532, 620, 706, 760) sind Deckblätter,",
           "Zwischentitel oder Leerseiten; OCR findet dort nur Titel bzw. die Seitenzahl – keine fehlenden Zahlen.", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(md) + "\n")
    print(f"{OUT}: {len(md)} Zeilen")


if __name__ == "__main__":
    main()
