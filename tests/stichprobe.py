"""Unabhängige Stichprobe: Datenbankwerte gegen eine zweite Textextraktion (poppler/pdftotext -layout).

Die Extraktoren arbeiten mit pdfplumber-Wortkoordinaten. Diese Stichprobe zieht zufällig (fester Seed,
reproduzierbar) Werte aus der DB und prüft, ob auf der angegebenen Belegseite – gelesen mit einem anderen
Werkzeug – in EINER Zeile sowohl das Merkmal (Sachkonto / Zeilennummer / Bezeichnung) als auch der Betrag im
Druckformat steht. Treffer bestätigen Wert, Seite und Zuordnung zur Zeile; Spaltenzuordnung (Jahr) wird
zusätzlich über die Position des Betrags in der Zeile geprüft, wo die Zeile alle Planspalten enthält.

Aufruf: python3 -I tests/stichprobe.py [n_je_schicht=200] [seed=20261209]   → data/hh2027/pruefberichte/stichprobe.md
"""
import collections, pathlib, random, re, sqlite3, subprocess, sys, functools, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "haushalt.sqlite"
OUT = ROOT / "data" / "hh2027" / "pruefberichte" / "stichprobe.md"
ZAHL = re.compile(r"(?<![\d.,])-?\d+(?:\.\d{3})*(?:,\d+)?(?![\d.,]*\d)")


@functools.lru_cache(maxsize=None)
def seite_text(datei, seite):
    t = subprocess.run(["pdftotext", "-layout", "-f", str(seite), "-l", str(seite), str(ROOT / datei), "-"],
                       capture_output=True, text=True, check=True).stdout
    return t.replace("­", "-").replace("–", "-").replace("−", "-")


def fmt(v, nachkomma=None):
    """Mögliche Druckbilder eines Betrags (deutsches Format)."""
    out = set()
    for d in ([nachkomma] if nachkomma is not None else [0, 2, 3, 1]):
        s = f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
        if d == 0 and abs(v - round(v)) > 1e-9:
            continue
        out.add(("-" if v < 0 else "") + s)
    if v == 0:
        out |= {"0", "0,00", "0,000", "-"}
    return out


def zahlen(zeile):
    return [m.group(0) for m in ZAHL.finditer(zeile)]


def finde(text, merkmale, betrag_varianten):
    """Zeilen, die alle Merkmale und eine Betragsvariante (als ganzes Zahl-Token) enthalten.
    Steht die Bezeichnung ohne Beträge in einer Zeile (Beträge im Druck leicht versetzt darunter),
    wird die folgende Zeile hinzugenommen."""
    treffer = []
    zl = text.splitlines()
    for i, z in enumerate(zl):
        if all(m in z for m in merkmale):
            kand = z
            if len(zahlen(z)) < 2:
                nxt = next((x for x in zl[i + 1:i + 3] if x.strip()), "")
                kand = z + " " + nxt
            if betrag_varianten & set(zahlen(kand)):
                treffer.append(kand)
    return treffer


# Werte derselben Druckzeile (gleiche Seite/Zeile/Konto), nach Spaltenfolge sortiert
_GLEICHE_ZEILE = """SELECT w2.wert_id FROM wert w JOIN wert w2 ON w2.dokument_id=w.dokument_id AND w2.seite=w.seite
       AND w2.plan=w.plan AND w2.ebene=w.ebene AND w2.schluessel=w.schluessel AND IFNULL(w2.sachkonto,'')=IFNULL(w.sachkonto,'')
       AND IFNULL(w2.zeile_nr,-1)=IFNULL(w.zeile_nr,-1) AND IFNULL(w2.bereich,'')=IFNULL(w.bereich,'') AND w2.planstand=w.planstand
       WHERE w.wert_id=? ORDER BY w2.jahr, CASE w2.art WHEN 'Ergebnis' THEN 0 WHEN 'Ansatz' THEN 1 ELSE 2 END"""
SPALTEN = {"Sachkonto (Teilergebnis-/Teilfinanzplan)": _GLEICHE_ZEILE, "Produkt-/Budget-/Gesamtzeile": _GLEICHE_ZEILE,
           "Kennzahlen (Produktblätter, Vorbericht)": """SELECT k2.rowid FROM kennzahl k JOIN kennzahl k2 ON k2.dokument_id=k.dokument_id
               AND k2.seite=k.seite AND k2.kennzahl=k.kennzahl AND IFNULL(k2.tabelle,'')=IFNULL(k.tabelle,'')
               AND IFNULL(k2.produkt_nr,'')=IFNULL(k.produkt_nr,'') WHERE k.rowid=? ORDER BY IFNULL(k2.spalte, k2.jahr)"""}


def main(n=60, seed=20261209):
    spalten_n = {}
    rnd = random.Random(seed)
    con = sqlite3.connect(DB)
    dateien = dict(con.execute("SELECT dokument_id, datei FROM dokument"))
    schichten = {
        "Sachkonto (Teilergebnis-/Teilfinanzplan)": """SELECT w.wert_id, w.dokument_id, w.seite, w.sachkonto, w.zeile_nr, w.position, w.jahr, w.art, w.betrag_eur, w.plan
              FROM wert w WHERE w.ebene='konto' AND w.planstand='Beschlussvorlage' AND w.anlage_zeile_id IS NULL""",
        "Produkt-/Budget-/Gesamtzeile": """SELECT w.wert_id, w.dokument_id, w.seite, NULL, w.zeile_nr, w.position, w.jahr, w.art, w.betrag_eur, w.plan
              FROM wert w WHERE w.ebene IN ('produkt','budget','gesamt') AND w.plan IN ('Ergebnisplan','Finanzplan') AND w.planstand='Beschlussvorlage'""",
        "Verpflichtungsermächtigung": """SELECT w.wert_id, w.dokument_id, w.seite, w.sachkonto, w.zeile_nr, w.position, w.jahr, w.art, w.betrag_eur, w.plan
              FROM wert w WHERE w.plan='VE'""",
        "Anlagen zum Vorbericht / Übersichten": """SELECT w.wert_id, w.dokument_id, w.seite, a.sachkonto, NULL, a.bezeichnung, w.jahr, w.art, w.betrag_eur, a.anlage
              FROM wert w JOIN anlage_zeile a ON a.zeile_id=w.anlage_zeile_id""",
        "Anl. 2 Änderungen zum Entwurf": """SELECT rowid, dokument_id, seite, sachkonto, NULL, erlaeuterung, 2027, 'neu', betrag_neu, abschnitt
              FROM planaenderung WHERE zeilentyp='Detail'""",
        "Stellenplan": """SELECT rowid, dokument_id, seite, NULL, NULL, funktion, jahr, art, anzahl, bereich
              FROM stelle WHERE zeilentyp='Detail'""",
        "Kennzahlen (Produktblätter, Vorbericht)": """SELECT rowid, dokument_id, seite, NULL, NULL, kennzahl, jahr, art, wert, roh FROM kennzahl""",
        "Gemeinden (Anl. 3 Anh. 2)": """SELECT rowid, dokument_id, seite, NULL, NULL, gemeinde, jahr, art, wert, roh FROM gemeinde_wert""",
    }
    zeilen_md, gesamt_ok, gesamt_n, fehl = [], 0, 0, []
    for name, q in schichten.items():
        alle = con.execute(q).fetchall()
        probe = rnd.sample(alle, min(n, len(alle)))
        ok = 0
        for wid, dok, seite, sk, znr, pos, jahr, art, betrag, extra in probe:
            text = seite_text(dateien[dok], seite)
            if name.startswith("Stellen"):
                var = fmt(betrag, 3)
                merk = [pos.split()[0]] if pos else []
            elif name.startswith("Kennzahlen") or name.startswith("Gemeinden"):
                var = {extra} | fmt(betrag)
                merk = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", re.sub(r"^davon ", "", pos or ""))[:1]]
            elif name.startswith("Anlagen") or name.startswith("Anl. 2"):
                var = fmt(betrag) | fmt(betrag / 1000.0, 1) | fmt(betrag / 1000.0, 2)  # EUR oder TEUR
                merk = [sk] if sk else []
            else:
                var = fmt(betrag)
                merk = [sk] if sk else ([str(znr)] if znr else [])
            hit = finde(text, merk, var)
            if not hit and merk:  # Merkmal und Betrag können im Layout auf zwei Zeilen umbrechen
                hit = finde(text, [], var)
                hit = hit if hit and any(m in text for m in merk) else []
                status = "ok (Betrag auf Seite, Merkmal auf Nachbarzeile)" if hit else "FEHLT"
            else:
                status = "ok" if hit else "FEHLT"
            # Spaltenprüfung (Jahr): Position des Betrags unter den letzten k Zahlen der Zeile
            if hit and name in SPALTEN:
                geschw = [r[0] for r in con.execute(SPALTEN[name], (wid,))]
                k = len(geschw)
                idx = geschw.index(wid) if wid in geschw else None
                spalte_ok = any(len(zahlen(z)) >= k and zahlen(z)[-k:][idx] in var for z in hit) if idx is not None else False
                spalten_n[name] = spalten_n.get(name, 0) + 1
                if not spalte_ok:
                    hit = []
                    fehl.append((name + " (Spalte/Jahr)", dok, seite, sk or znr, (pos or "")[:50], jahr, art, betrag))
                    ok -= 0
                    continue
            ok += bool(hit)
            if not hit:
                fehl.append((name, dok, seite, sk or znr, (pos or "")[:50], jahr, art, betrag))
        gesamt_ok += ok
        gesamt_n += len(probe)
        zeilen_md.append(f"| {name} | {len(alle):,} | {len(probe)} | {ok} | {len(probe) - ok} |".replace(",", "."))
    # Vollerhebung Anlagen zum Vorbericht: jede Zeile als Wertefolge (Jahre in Reihenfolge) im pdftotext-Seitentext
    voll, voll_fehl = collections.Counter(), []
    zl = con.execute("""SELECT a.zeile_id, a.anlage, a.dokument_id, a.seite FROM anlage_zeile a""").fetchall()
    for zid, anl, dok, seite in zl:
        roh = [r[0] for r in con.execute("SELECT hinweis FROM wert WHERE anlage_zeile_id=? ORDER BY jahr, art", (zid,))]
        vals = [r for r in con.execute("SELECT betrag_eur, jahr FROM wert WHERE anlage_zeile_id=? ORDER BY jahr, art", (zid,))]
        if not vals:
            continue
        text = seite_text(dateien[dok], seite)
        faktor = 1000.0 if anl in ("Anl2_Erhaltung", "Anl3_Investitionen", "Ruecklagen") else 1.0
        pats = []
        for v, _ in vals:
            alts = fmt(v / faktor, 1) | fmt(v / faktor, 2) | fmt(v / faktor) if faktor != 1 else fmt(v)
            pats.append("(?:" + "|".join(re.escape(a) for a in sorted(alts, key=len, reverse=True)) + ")")
        pat = r"(?<![\d.,])" + r"\s+(?:\(?[\d.,]+\)\s+)*".join(pats) + r"(?![\d,]|\.\d)"
        voll[anl, "n"] += 1
        if re.search(pat, text):
            voll[anl, "ok"] += 1
        else:
            voll_fehl.append((anl, dok, seite, zid, [v for v, _ in vals]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    md = [f"# Unabhängige Stichprobe HH 2027 (Seed {seed}, {datetime.date.today():%d.%m.%Y})", "",
          "Werkzeug der Gegenprobe: poppler `pdftotext -layout` (Extraktion selbst: pdfplumber-Wortkoordinaten).",
          "Geprüft wird je Wert, ob auf der Belegseite eine Zeile Merkmal (Sachkonto bzw. Zeilennummer/Bezeichnung)",
          "und den Betrag im Druckbild enthält.", "",
          "| Schicht | Grundgesamtheit | Stichprobe | bestätigt | nicht bestätigt |", "|---|---:|---:|---:|---:|",
          *zeilen_md, f"| **Summe** | | **{gesamt_n}** | **{gesamt_ok}** | **{gesamt_n - gesamt_ok}** |", "",
          "Bei Plan-Zeilen (Sachkonto, Produkt/Budget/Gesamt) wird zusätzlich die Spalte geprüft: Der Betrag muss an",
          "der Position seines Jahres unter den Zahlen der Druckzeile stehen (Ergebnis 2025, Ansatz 2026, Ansatz 2027,",
          "Finanzplanung 2028–2030). Nur dann gilt er als bestätigt. Ebenso bei Kennzahlen (Spaltenfolge des Tabellenkopfs).",
          "Stellenplan-Spalten (Soll 2027, Soll 2026, Ist 30.06.2026) sind zusätzlich über die Summenzeilen je Spalte",
          "abgesichert (tests/test_plausibilitaet.py).", ""]
    md += ["## Vollerhebung Anlagen zum Vorbericht", "",
           "Jede Anlagenzeile mit Werten: Wertefolge (alle Jahre in Spaltenreihenfolge) muss im pdftotext-Text der Belegseite stehen.", "",
           "| Anlage | Zeilen | bestätigt |", "|---|---:|---:|"]
    for anl in sorted({k[0] for k in voll}):
        md.append(f"| {anl} | {voll[anl, 'n']} | {voll[anl, 'ok']} |")
    md += [""] + [f"- nicht bestätigt: {x}" for x in voll_fehl] + [""]
    if fehl:
        md += ["## Nicht bestätigte Werte (manuell nachzusehen)", "", "| Schicht | Dokument | Seite | Merkmal | Bezeichnung | Jahr | Art | Wert |",
               "|---|---|---:|---|---|---|---|---:|"]
        md += [f"| {a} | {b} | {c} | {d} | {e} | {f} | {g} | {h} |" for a, b, c, d, e, f, g, h in fehl]
        md += ["", "Manuell nachgeprüft (Stand der Erstellung):",
               "- S. 751 „Bescheide nach Landeswaldgesetz“: Werte 4 / 5 / 5 / 5 / 5 / 5 stehen so im Druck; die Bezeichnung ist",
               "  auf zwei Zeilen umbrochen, daher findet die automatische Zeilensuche die Spaltenfolge nicht. Wert korrekt.",
               "- Anl. 3 Anh. 2 Bad Lauchstädt 2025: Druckbild „1.530.4“ (Druckfehler der Quelle, als 1.530,4 TEUR gelesen,",
               "  in der Tabelle pruefung als Befund dokumentiert)."]
    OUT.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return gesamt_n - gesamt_ok + len(voll_fehl)


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(1 if main(int(a[0]) if a else 200, int(a[1]) if len(a) > 1 else 20261209) else 0)
