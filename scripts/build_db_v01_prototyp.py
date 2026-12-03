"""Baut db/haushalt.sqlite aus Schema + Extrakten (Stand 0.1: Vorbericht-Teiltexte aus Drive).
Aufruf (im Repo-Root): python3 -I scripts/build_db.py
"""
import csv, json, re, sqlite3, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "haushalt.sqlite"
TXT = ROOT / "raw" / "text"

DOKS = {  # quelle -> (dokument_id, haushaltsjahr, stand, titel, vorlage, url)
    "2020_plan":  ("HH2020", 2020, "Beschluss", "Haushaltsplan 2020", None, "Drive: Haushalt 2020.pdf"),
    "2022_plan":  ("HH2022", 2022, "Entwurf", "Haushaltsplan 2022 (Anl. 1, Stand 29.11.2021)", None, "Drive: 2021-11-29 (1) Anl_1_HH_Plan_2022.pdf"),
    "2023_plan":  ("HH2023", 2023, "Entwurf", "Haushaltsplan 2023 (Anl. 1, Stand 13.02.2023)", None, "Drive: 02 230213 Anl_1_HH_Plan_2023.pdf"),
    "2024_kurz":  ("HH2024_KF", 2024, "Beschluss", "Haushaltsplan 2024 Kurzfassung/Lesefassung", "BV 575/2023/1", "Drive: BV_575_2023_1_Anl_1_HH_Plan_2024_Kurzfassung_Lesefassung.pdf"),
    "2025_plan":  ("HH2025", 2025, "Beschluss", "Haushaltsplan 2025", "BV 724/2024", "Drive: BV_724_2024_Anl_1_HH_Plan_2025.pdf"),
    "2026_teil1": ("HH2026_T1", 2026, "Beschluss", "Haushaltsplan 2026 Teil I", "BV 871/2025", "Drive: BV_871_2025_Anl_1_HH_Plan_2026_Teil_I.pdf"),
}
NUM = r"(-?\d{1,3}(?:\.\d{3})*(?:,\d+)?)"
def num(s): return float(s.replace(".", "").replace(",", "."))

def page_of(text, pos):
    """Schätzt die Seitenzahl: letzte freistehende Seitenzahl-Zeile vor pos (+1)."""
    nums = [int(m.group(1)) for m in re.finditer(r"\n\n(\d{1,3})\n\n", text[:pos])]
    return nums[-1] + 1 if nums else None

def main():
    if DB.exists(): DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "db" / "schema.sql").read_text())
    raw_text = {q: (TXT / f"{q}.txt").read_text() for q in DOKS}
    flat = {q: re.sub(r"\s+", " ", t) for q, t in raw_text.items()}

    for q, (did, hj, stand, titel, vnr, url) in DOKS.items():
        con.execute("INSERT INTO dokument VALUES (?,?,?,?,?,?,?,?,?,0)",
                    (did, hj, stand, titel, vnr, url, f"raw/text/{q}.txt", None, None))
    con.execute("INSERT INTO dokument VALUES (?,?,?,?,?,?,?,?,?,0)",
                ("HH2027_BV062", 2027, "Vorlage", "Beschlussvorlage Haushaltssatzung 2027", "BV 062/2026",
                 "https://ratsinfo.saalekreis.de/bi/vo0050.asp?__kvonr=5244", None, None, 2))

    # --- Ergebnisplan-Positionen (Vorjahresansatz + Planansatz)
    for r in csv.DictReader(open(ROOT / "data" / "ergebnisplan_positionen.csv")):
        did, hj = DOKS[r["quelle"]][0], int(r["planjahr"])
        for jahr, betrag in ((hj - 1, r["vorjahr"]), (hj, r["planjahr_wert"])):
            con.execute("INSERT INTO wert (dokument_id,ebene,schluessel,plan,position,jahr,art,betrag_eur,hinweis) VALUES (?,?,?,?,?,?,?,?,?)",
                        (did, "gesamt", f"Pos{int(r['pos']):02d}", "Ergebnisplan", r["position"], jahr, "Ansatz", float(betrag),
                         "Vorbericht-Tabelle Erträge/Aufwendungen"))
    # HH 2027 Eckdaten aus Beschlussvorlage
    for pos, label, b in (("Pos09", "ordentliche Erträge", 480261800), ("Pos17", "ordentliche Aufwendungen", 515281700),
                          ("Saldo", "Jahresergebnis", -35019900)):
        con.execute("INSERT INTO wert (dokument_id,seite,ebene,schluessel,plan,position,jahr,art,betrag_eur) VALUES (?,?,?,?,?,?,?,?,?)",
                    ("HH2027_BV062", 1, "gesamt", pos, "Ergebnisplan", label, 2027, "Ansatz", b))
    for label, b in (("Auszahlungen Investitionstätigkeit", 33432900), ("Kreditaufnahmen", 11745500),
                     ("Verpflichtungsermächtigungen", 34080100), ("Höchstbetrag Liquiditätskredite", 20000000)):
        con.execute("INSERT INTO wert (dokument_id,seite,ebene,schluessel,plan,position,jahr,art,betrag_eur) VALUES (?,?,?,?,?,?,?,?,?)",
                    ("HH2027_BV062", 1, "gesamt", label, "Finanzplan", label, 2027, "Ansatz", b))

    # --- Budgettabellen
    for r in csv.DictReader(open(ROOT / "data" / "budgets_vorbericht.csv")):
        did = DOKS[r["quelle"]][0]
        seite = page_of(raw_text[r["quelle"]], 0)  # Platzhalter, genaue Seite in v0.2
        art = "Ergebnis" if r["stand"] == "Ergebnis" else "Ansatz"
        for pos in ("ertraege", "aufwendungen", "saldo"):
            con.execute("INSERT INTO wert (dokument_id,ebene,schluessel,plan,position,jahr,art,betrag_eur,hinweis) VALUES (?,?,?,?,?,?,?,?,?)",
                        (did, "budget" if not re.fullmatch(r"\d{2}", r["kennung"] or "") or len(r["kennung"]) == 2 else "produkt",
                         r["kennung"], "Ergebnisplan", pos, int(r["jahr"]), art, float(r["saldo" if pos == "saldo" else pos]),
                         r["bezeichnung"]))

    # --- Stellenplan-Übersichtstabelle (je Vorbericht, mehrjährig)
    for q, t in flat.items():
        did = DOKS[q][0]
        m = re.search(r"Stellenart ((?:\d{4} ){3,7})Planstellen Beamte", t)
        if not m: continue
        years = [int(y) for y in m.group(1).split()]
        block = t[m.end() - len("Planstellen Beamte"): m.end() + 1500]
        for label in ("Planstellen Beamte", "Planstellen Beamte Sondervermögen", "Stellen Beschäftigte",
                      "Stellen Beschäftigte Sondervermögen", "Dauerstellen gesamt", "neue Dauerstellen",
                      "Stellenpool (Auslernerstellen)", "BEM-Stellen", "Ist-Besetzung der Soll-Stellen (jeweils zum 30.06. des Vorjahres)"):
            mm = re.search(r"(?<![A-Za-zä])" + re.escape(label) + " " + " ".join([NUM] * len(years)) + r"(?! ?\d)", block)
            if not mm: continue
            vals = [num(v) for v in mm.groups()]
            clean = label
            for y, v in zip(years, vals):
                con.execute("INSERT INTO stelle (dokument_id,seite,jahr,stellenart,anzahl,hinweis) VALUES (?,?,?,?,?,?)",
                            (did, page_of(raw_text[q], raw_text[q].find("Stellenart")), y, clean, v, "Übersicht Vorbericht"))
        mb = re.search(r"Stellenart ((?:\d{4} ){3,7})befristete Stellen – haushaltsfinanziert", t)
        if mb:
            years = [int(y) for y in mb.group(1).split()]
            block = t[mb.end() - 40: mb.end() + 900]
            for label in ("befristete Stellen – haushaltsfinanziert", "Einarbeitungsstellen (inkl. ATZ)",
                          "befristete Stellen", "(teil-)refinanzierte Projektstellen"):
                mm = re.search(re.escape(label) + " " + " ".join([NUM] * len(years)), block if "Projekt" not in label else t[mb.end():mb.end() + 1500])
                if mm:
                    for y, v in zip(years, mm.groups()):
                        con.execute("INSERT INTO stelle (dokument_id,jahr,stellenart,anzahl,hinweis) VALUES (?,?,?,?,?)",
                                    (did, y, label, num(v), "informatorischer Teil"))

    # --- Jugendhilfe-Fallzahlen-Tabelle (Erträge/Aufwendungen/Fallbestand je Hilfeart)
    for q, t in flat.items():
        did = DOKS[q][0]
        for m in re.finditer(r"((?:Hilfen zur Erziehung - minderjährige \(36321, 36331\))|ambulante Hilfen|stationäre Hilfe|Pflegekinder) "
                             rf"Erträge {NUM} € {NUM} € {NUM} € {NUM} € Aufwendungen {NUM} € {NUM} € {NUM} € {NUM} € "
                             rf"Fallbestand ø {NUM} {NUM} {NUM} {NUM}", t):
            hk = re.search(r"((?:\d{4} ){4})Ist (\d{4}) Ist (\d{4}) Planansatz Planansatz", t[max(0, m.start() - 400):m.start()])
            hj = DOKS[q][1]
            years = [hj - 3, hj - 2, hj - 1, hj]
            arten = ["Ist", "Ist", "Plan", "Plan"]
            g = m.groups()
            for i, y in enumerate(years):
                for k, idx in (("Erträge", 1), ("Aufwendungen", 5)):
                    con.execute("INSERT INTO kennzahl VALUES (?,?,?,?,?,?,?,?)",
                                (did, None, "36331", f"{k} – {g[0]}", y, arten[i], num(g[idx + i]), "EUR"))
                con.execute("INSERT INTO kennzahl VALUES (?,?,?,?,?,?,?,?)",
                            (did, None, "36331", f"Fallbestand ø – {g[0]}", y, arten[i], num(g[9 + i]), "Fälle"))

    # --- Zuschusspositionen (Vorbericht) als Maßnahmen
    for r in csv.DictReader(open(ROOT / "data" / "zuschuss_positionen.csv")):
        con.execute("INSERT INTO wert (dokument_id,ebene,schluessel,plan,position,jahr,art,betrag_eur,hinweis) VALUES (?,?,?,?,?,?,?,?,?)",
                    (DOKS[r["quelle"]][0], "massnahme", r["zweck"][:60], "Ergebnisplan", "Zuschuss/Projektförderung",
                     int(r["planjahr"]), "Ansatz", float(r["teur"]) * 1000, r["zweck"]))
    for r in csv.DictReader(open(ROOT / "data" / "zuschuesse_vorbericht.csv")):
        con.execute("INSERT INTO wert (dokument_id,ebene,schluessel,plan,position,jahr,art,betrag_eur,hinweis) VALUES (?,?,?,?,?,?,?,?,?)",
                    (DOKS[r["quelle"]][0], "konto", f"{r['produkt']}.{r['sachkonto']}", "Ergebnisplan", r["bezeichnung"][:80],
                     int(r["planjahr"]), "Ansatz", float(r["teur"]) * 1000, r["begruendung"][:500]))

    # --- Textabschnitte + Volltext
    for line in open(ROOT / "data" / "vorbericht_abschnitte.jsonl"):
        r = json.loads(line)
        cur = con.execute("INSERT INTO textabschnitt (dokument_id,titel,text) VALUES (?,?,?)",
                          (DOKS[r["quelle"]][0], r["titel"], r["text"]))
        for p in set(re.findall(r"\b(3\d{4}|[1-6]\d{4})\b", r["text"][:400])):
            con.execute("INSERT INTO textabschnitt_bezug VALUES (?,?,?)", (cur.lastrowid, "produkt", p))
    con.execute("INSERT INTO textsuche(textsuche) VALUES ('rebuild')")

    # --- Offene Prüfpunkte
    for bezug, befund in (
        ("Rücklage 31.12.2025", "Vorbericht HH 2026: voraussichtlich 33.951,3 TEUR Rücklage aus Überschüssen zum 31.12.2025; "
                                 "BV 062/2026: Bestand lt. Jahresabschluss 2025 = 19,6 Mio. EUR. Differenz ~14,4 Mio. EUR klären "
                                 "(Ist 2025 schlechter als Plan? anderer Rücklagenbegriff?)."),
        ("NotebookLM-Analyse 2024–2026", "Fallzahlen/Kosten je Fall Jugendhilfe in der Drive-Analyse weichen von Vorbericht 2026 (S. ~78) ab; "
                                          "Analyse nicht als Quelle verwenden."),
        ("Datenbasis", "Drive-Texte enden jeweils nach S. 80; Stellenplan (ab S. ~133) und Teilhaushalte fehlen – Volltext-PDFs aus Ratsinfo nötig."),
    ):
        con.execute("INSERT INTO pruefung (bezug,befund) VALUES (?,?)", (bezug, befund))
    con.commit()
    for tname in ("dokument", "wert", "stelle", "kennzahl", "textabschnitt", "pruefung"):
        print(tname, con.execute(f"SELECT count(*) FROM {tname}").fetchone()[0])
    con.close()

if __name__ == "__main__":
    main()
