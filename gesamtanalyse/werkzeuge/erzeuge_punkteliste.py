"""Punkteliste der Gesamtanalyse (T20.I) erzeugen.

Aufruf aus dem Repo-Root:  python3 -I gesamtanalyse/werkzeuge/erzeuge_punkteliste.py

Eingänge
  - db/haushalt.sqlite: Zuschussbedarf je Produkt Plan 2027 = −(Ergebnisplan Zeile 25, Ansatz 2027, HH2027_T1)
  - data/aufgabenart.csv: Einstufung T5 als Vorbefund (nicht die Rechtsbindungsstufe der Gesamtanalyse)
  - 01_inventar/punkte_themen.csv: Punkte der Teile 0, A, B, C, E (von Hand, Quelle Inventar G0–G6 und PUNKTE_ROH.md)
  - 01_inventar/punkte_produkte.csv: Fundstellen und Kurztitel je Produkt (von Hand, Quelle Inventar)
Ausgänge
  - 01_inventar/punkteliste.csv (alle Spalten, Arbeitsliste T20.I)
  - ../register/punkte.csv (Erstbefüllung: nur Planspalten nach T20.V/PR #261, Rest leer)
  - 01_inventar/grafiken/punkte_je_teil.svg, 01_inventar/PUNKTELISTE.md
Schwellen (Konzept, 17.12.): ab 1 Mio. EUR voll, 0,25–1 Mio. kurz, darunter Sammelzeile je Teilhaushalt.
"""
import csv
import io
import pathlib
import sqlite3
from collections import Counter, OrderedDict

GA = pathlib.Path(__file__).resolve().parent.parent
HIER = GA / "01_inventar"
ROOT = GA.parent
DB = ROOT / "db" / "haushalt.sqlite"

VOLL, KURZ = 1_000_000, 250_000
PAKET = {"01": "D01-03", "02": "D01-03", "03": "D01-03", "04": "D04", "05": "D05",
         "06": "D06", "07": "D07", "08": "D08-09", "09": "D08-09"}
STUFEN = ["voll", "kurz", "Sammelzeile"]
TEILE = ["0", "A", "B", "C", "D", "E"]
TEIL_NAME = {"0": "0 Maßstab", "A": "A Datenlage", "B": "B Gesamtlage", "C": "C Risiken, Szenarien",
             "D": "D Einzelanalysen", "E": "E Querschnitt"}
REG_SPALTEN = ["id", "teil", "th", "produkt", "titel", "stufe", "paket", "fundstellen", "rechtsbindung",
               "zuschussbedarf_2027_mio", "hebel_real_mio", "hebel_best_mio", "hebel_ab", "ampel", "massstab",
               "status", "pruefstand", "fragen", "datei"]
LISTE_SPALTEN = ["id", "teil", "th", "produkt", "titel", "stufe", "paket", "fundstellen",
                 "zuschussbedarf_2027_mio", "beleg", "einstufung_t5", "umfang"]

# Fundstellen der Sammelzeilen (Produkte unter 0,25 Mio. EUR mit Befund im Inventar)
SAMMEL_FUNDSTELLEN = {
    "01": "G2 1.2 (11114 freiwillig)",
    "04": "G1 T4 2 (24322 Medienzentrum); G2 1.2 (42413 42416 Hallen)",
    "05": "G3 1.2 (42111 Sportförderung)",
    "06": "G1 T12 2 (31341 AGH AsylbLG); G2 5.2 (A-1); G3 1.2 (Asyl 31311 31321)",
    "07": "G1 T3 2 (36332 UMA Kennzahl); G1 T12 2 (36332 Wirkungskreis); G1 T3 2 (36363 Personal)",
    "08": "",
    "09": "G1 T13 2 (53711 Reserve-Gruppe); ROH 31 (53710 Abfall, siehe E-14)",
}

# Kurztitel (höchstens 6 Wörter), wo die Bezeichnung im Plan zu lang ist
KURZTITEL = {
    "11111": "Verwaltungssteuerung und Kreistag",
    "11164": "Informationssicherheit und Informationsfreiheit",
    "12211": "Ordnungsangelegenheiten und Gewerbewesen",
    "12261": "Fahrerlaubnisse und Kfz-Zulassung",
    "21611": "Sekundarschule „Quer-Bunt“",
    "21612": "Sekundarschule „Adolf Holst“",
    "21613": "Sekundarschule „Saale-Elster-Auen“ Schkopau",
    "21615": "Sekundarschule „August Bebel“",
    "21619": "Sekundarschule „J. W. von Goethe“",
    "21620": "Sekundarschule „Albrecht Dürer“",
    "21621": "Sekundarschule „Prof. Otto Schmeil“",
    "21622": "Sekundarschule „An der Doppelkapelle“",
    "21624": "Sekundarschule „An der Weinstraße“",
    "21625": "Sekundarschule „Am Petersberg“",
    "21711": "Gymnasium „J. G. Herder“",
    "21712": "Domgymnasium Merseburg",
    "21715": "Gymnasium Landsberg",
    "21911": "Gemeinschaftsschule J. G. Borlach",
    "21912": "Gemeinschaftsschule „Goethe-Schule“ Bad Lauchstädt",
    "21913": "Gemeinschaftsschule „Bertolt Brecht“",
    "21914": "Gemeinschaftsschule „Würdetal“ Teutschenthal",
    "22111": "Förderschule am Südpark",
    "22116": "Förderschule „Heinrich Kielhorn“ Großkayna",
    "22118": "GB-Schule Merseburg/Mücheln",
    "23111": "Berufsbildende Schulen",
    "25211": "Museum Schloss Merseburg",
    "26311": "Musikschule Merseburg",
    "26312": "Musikschule Außenstelle Querfurt",
    "26313": "Musikschule „Carl Loewe“ Halle",
    "28121": "Kulturförderung (Goethe-Theater, Petersberg)",
    "12281": "Aufenthalt von Ausländern",
    "31111": "Hilfe zum Lebensunterhalt",
    "31121": "Hilfe zur Pflege",
    "31141": "Hilfe zur Gesundheit",
    "31151": "Hilfe in besonderen sozialen Schwierigkeiten",
    "31161": "Grundsicherung im Alter",
    "31211": "Kosten der Unterkunft (KdU)",
    "31231": "Einmalige Leistungen SGB II",
    "31331": "AsylbLG Krankheit, Schwangerschaft, Geburt",
    "31351": "Sonstige Leistungen AsylbLG",
    "31411": "Eingliederungshilfe SGB IX",
    "33111": "Förderung der Wohlfahrtspflege",
    "34511": "Bildung und Teilhabe (BKGG)",
    "35171": "Schuldnerberatung",
    "35172": "Stabsstelle Soziale Steuerung",
    "54711": "ÖPNV (mit Linie 5)",
    "34111": "Unterhaltsvorschuss",
    "36111": "Kindertagesbetreuung (Kita)",
    "36311": "Jugendsozialarbeit und Jugendschutz",
    "36321": "Weitere Hilfen (u. a. § 19)",
    "36341": "Junge Volljährige",
    "36342": "Inobhutnahme",
    "36343": "Eingliederungshilfe seelisch behinderte Kinder",
    "12241": "Tierseuchenbekämpfung und Tierschutz",
    "12622": "Brandsicherheitsschau",
    "54211": "Kreisstraßen",
    "55211": "Gewässer und wasserbauliche Anlagen",
    "56151": "Altlasten, Bodenschutz, Abfall",
}


def mio(eur):
    return f"{eur / 1e6:.3f}"


def lies_csv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def csv_text(spalten, zeilen):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=spalten, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(zeilen)
    return buf.getvalue()


def produkte():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    q = """select w.produkt_nr, w.budget_kz, p.bezeichnung, w.betrag_eur, w.seite
           from wert w join produkt p on p.produkt_nr = w.produkt_nr and p.haushaltsjahr = 2027
           where w.dokument_id = 'HH2027_T1' and w.ebene = 'produkt' and w.plan = 'Ergebnisplan'
             and w.zeile_nr = 25 and w.jahr = 2027 and w.art = 'Ansatz'
           order by w.budget_kz, w.produkt_nr"""
    rows = con.execute(q).fetchall()
    th = dict(con.execute("""select budget_kz, betrag_eur from wert where dokument_id = 'HH2027_T1'
             and ebene = 'budget' and plan = 'Ergebnisplan' and zeile_nr = 25 and jahr = 2027
             and art = 'Ansatz'""").fetchall())
    con.close()
    # Gegenprobe: Summe der Produkte = Zeile 25 je Teilhaushalt
    summe = Counter()
    for p, b, _, eur, _ in rows:
        summe[b] += eur
    for b, eur in th.items():
        assert abs(summe[b] - eur) < 0.5, f"TH {b}: Produkte {summe[b]} ≠ Teilhaushalt {eur}"
    assert len(rows) == 147, len(rows)
    return rows, th


def baue():
    rows, th_summe = produkte()
    t5 = {r["schluessel"]: r["kennzeichnung"] for r in lies_csv(ROOT / "data" / "aufgabenart.csv")
          if r["ebene"] == "produkt"}
    ueber = {r["produkt"]: r for r in lies_csv(HIER / "punkte_produkte.csv")}
    punkte = []
    for r in lies_csv(HIER / "punkte_themen.csv"):
        r.update(zuschussbedarf_2027_mio="", beleg="", einstufung_t5="")
        punkte.append(r)
    sammel = OrderedDict()
    for p, b, bez, eur, seite in rows:
        if b == "10":
            continue                              # TH 10 Deckungsmittel: in C-01/C-03 (61111) und C-09 (61211)
        bedarf = -eur
        if bedarf >= KURZ:
            u = ueber.get(p, {})
            punkte.append({
                "id": f"D{b}-{p}", "teil": "D", "th": b, "produkt": p,
                "titel": (u.get("titel") or KURZTITEL.get(p) or bez).strip(),
                "stufe": "voll" if bedarf >= VOLL else "kurz", "paket": PAKET[b],
                "fundstellen": u.get("fundstellen") or "DB (Zeile 25 ≥ 0,25 Mio.)",
                "zuschussbedarf_2027_mio": mio(bedarf), "beleg": f"HH2027_T1 S. {seite}",
                "einstufung_t5": t5.get(p, ""), "umfang": "",
            })
        else:
            sammel.setdefault(b, []).append((p, bez, bedarf, seite))
    for b, liste in sammel.items():
        punkte.append({
            "id": f"D{b}-REST", "teil": "D", "th": b, "produkt": "",
            "titel": f"Kleinere Produkte TH {b}", "stufe": "Sammelzeile", "paket": PAKET[b],
            "fundstellen": SAMMEL_FUNDSTELLEN.get(b) or "DB (Zeile 25 < 0,25 Mio.)",
            "zuschussbedarf_2027_mio": mio(sum(x[2] for x in liste)),
            "beleg": "HH2027_T1 S. " + ", ".join(str(x[3]) for x in liste),
            "einstufung_t5": "",
            "umfang": "; ".join(f"{x[0]} {x[1]}" for x in liste),
        })
    # Prüfungen
    ids = [p["id"] for p in punkte]
    assert len(ids) == len(set(ids)), "doppelte ID"
    for p in punkte:
        assert p["teil"] in TEILE and p["stufe"] in STUFEN, p
        assert len(p["titel"].split()) <= 6, p["titel"]
        assert p["fundstellen"], p["id"]
    reihenfolge = {t: i for i, t in enumerate(TEILE)}
    punkte.sort(key=lambda p: (reihenfolge[p["teil"]], p["th"], p["produkt"] or "99999", p["id"]))
    return punkte, rows, th_summe


def svg(zaehl):
    """Horizontale gestapelte Balken: Punkte je Teil, Segmente = Stufe."""
    farben = {"voll": "#2f4b5c", "kurz": "#6f8c9c", "Sammelzeile": "#c2d1d9"}
    schrift = {"voll": "#ffffff", "kurz": "#ffffff", "Sammelzeile": "#1f2a30"}
    gesamt = {t: sum(zaehl[(t, s)] for s in STUFEN) for t in TEILE}
    d = gesamt["D"]
    anteil = round(100 * d / sum(gesamt.values()))
    titel = f"Teil D Einzelanalysen trägt {anteil} % aller Punkte"
    b, links, oben, zeile, hoehe = 720, 150, 78, 34, 22
    skala = (b - links - 60) / max(gesamt.values())
    h = oben + zeile * len(TEILE) + 30
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{b}" height="{h}" viewBox="0 0 {b} {h}" '
         f'font-family="IBM Plex Sans, Arial, sans-serif" role="img" aria-label="{titel}">',
         f'<rect width="{b}" height="{h}" fill="#ffffff"/>',
         f'<text x="0" y="22" font-size="16" font-weight="600" fill="#1f2a30">{titel}</text>']
    x = links
    for s in STUFEN:                                          # Legende
        o.append(f'<rect x="{x}" y="40" width="12" height="12" rx="2" fill="{farben[s]}"/>')
        o.append(f'<text x="{x + 17}" y="50" font-size="12" fill="#1f2a30">{s}</text>')
        x += 17 + 8 * len(s) + 24
    for i, t in enumerate(TEILE):
        y = oben + i * zeile
        o.append(f'<text x="{links - 8}" y="{y + hoehe * 0.7:.0f}" font-size="12" text-anchor="end" '
                 f'fill="#1f2a30">{TEIL_NAME[t]}</text>')
        x = links
        for s in STUFEN:
            n = zaehl[(t, s)]
            if not n:
                continue
            w = n * skala
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w - 2, 1):.1f}" height="{hoehe}" rx="2" '
                     f'fill="{farben[s]}"><title>{TEIL_NAME[t]}: {n} {s}</title></rect>')
            if w >= 22:
                o.append(f'<text x="{x + w / 2 - 1:.1f}" y="{y + hoehe * 0.7:.0f}" font-size="11" '
                         f'text-anchor="middle" fill="{schrift[s]}">{n}</text>')
            x += w
        o.append(f'<text x="{x + 6:.1f}" y="{y + hoehe * 0.7:.0f}" font-size="12" font-weight="600" '
                 f'fill="#1f2a30">{gesamt[t]}</text>')
    o.append(f'<text x="0" y="{h - 8}" font-size="10" fill="#5b6b73">Quelle: punkteliste.csv (T20.I); '
             f'Teil D nach Zuschussbedarf Plan 2027, HH2027_T1 Ergebnisplan Zeile 25 [R]</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n", titel


def md(punkte, zaehl, rows, th_summe, grafiktitel):
    n = len(punkte)
    d = [p for p in punkte if p["teil"] == "D"]
    voll = [p for p in d if p["stufe"] == "voll"]
    kurz = [p for p in d if p["stufe"] == "kurz"]
    bedarf_fach = -sum(eur for b, eur in th_summe.items() if b != "10")
    bedarf_voll = sum(float(p["zuschussbedarf_2027_mio"]) for p in voll)
    anteil_voll = round(100 * bedarf_voll * 1e6 / bedarf_fach)
    def zahl(x):
        return f"{x:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    l = ["# Punkteliste der Gesamtanalyse (T20.I)", "",
         "> Stand 17.12.2026. Erzeugt mit `werkzeuge/erzeuge_punkteliste.py` aus DB, Inventar G0–G6 und `00_steuerung/PUNKTE_ROH.md`. "
         "Verbindlich ist `register/punkte.csv`; diese Datei ist die Lesefassung. Zuordnung jedes Befunds: `ABGLEICH.md`.", "",
         "## Kernaussage", "",
         f"**Die Gesamtanalyse umfasst {n} Punkte, davon {len(d)} in Teil D.** "
         f"{len(voll)} Produkte ab 1 Mio. EUR Zuschussbedarf bekommen einen vollen Steckbrief; "
         f"sie stehen für {anteil_voll} % des Zuschussbedarfs der Teilhaushalte 01–09 von {zahl(bedarf_fach / 1e6)} Mio. EUR "
         f"(Plan 2027, HH2027_T1 Ergebnisplan Zeile 25 [R]). "
         f"{len(kurz)} Produkte zwischen 0,25 und 1 Mio. EUR bekommen einen Kurzsteckbrief, der Rest steht in einer Sammelzeile je Teilhaushalt.", "",
         f"![{grafiktitel}](grafiken/punkte_je_teil.svg)", "",
         "## So ist die Liste gebaut", "",
         "- **ID:** Teil und laufende Nummer (`B-05`), in Teil D Teilhaushalt und Produkt (`D05-26311`), Sammelzeile `D05-REST`.",
         "- **Stufe:** voll (Steckbrief ≤ 300 Wörter) · kurz (≤ 120 Wörter) · Sammelzeile. Teil D nach Zuschussbedarf, Teile 0–C und E nach Gewicht im Inventar (Einschätzung T20.I).",
         "- **Paket:** Arbeits-Thread laut `00_steuerung/AUFTRAEGE.md` (0, AB, C, D01-03, D04, D05, D06, D07, D08-09, E).",
         "- **Fundstellen:** Inventardatei und Abschnitt (G1 T3 2 = G1, Thread T3, Abschnitt 2; Inventar im Projektordner `/mnt/project-files/gesamtanalyse/`, nicht im Repo); ROH n = Nummer in `PUNKTE_ROH.md`, ROH Zusatz n = n-ter Zusatzpunkt dort.",
         "- **Zahlen:** Nur der Zuschussbedarf 2027 ist aus der DB übernommen und gegen die Seite im Plan geprüft (147 von 147 Werten auf der Belegseite gefunden, Summe je Teilhaushalt = Zeile 25 des Teilhaushalts). "
         "Alle Zahlen aus dem Inventar sind Thread-Aussagen und werden erst im Steckbrief gegen Quelle oder DB geprüft.",
         "- **TH 10** (Deckungsmittel, Produkte 61111 und 61211) ist kein D-Punkt, sondern in C-01, C-03 und C-09 enthalten.",
         "- **Einstufung T5** in `punkteliste.csv` ist nur Vorbefund; die Rechtsbindung (drei Stufen) legt jeder Steckbrief fest.", "",
         "<details><summary>Weitere Details: alle Punkte</summary>", ""]
    aktuell = None
    for p in punkte:
        if p["teil"] != aktuell:
            aktuell = p["teil"]
            l += ["", f"### Teil {TEIL_NAME[aktuell]}", "",
                  "| ID | Titel | Stufe | Paket | Zuschussbedarf 2027 Mio. EUR | Fundstellen |", "|---|---|---|---|---:|---|"]
        zb = p["zuschussbedarf_2027_mio"]
        zb = f"{float(zb):.2f}".replace(".", ",") if zb else ""
        l.append(f"| {p['id']} | {p['titel']} | {p['stufe']} | {p['paket']} | {zb} | {p['fundstellen']} |")
    l += ["", "</details>", ""]
    return "\n".join(l)


def main():
    punkte, rows, th_summe = baue()
    zaehl = Counter((p["teil"], p["stufe"]) for p in punkte)
    (HIER / "punkteliste.csv").write_text(csv_text(LISTE_SPALTEN, punkte), encoding="utf-8")
    reg = [{s: p.get(s, "") for s in ["id", "teil", "th", "produkt", "titel", "stufe", "paket", "fundstellen"]}
           for p in punkte]
    # Nur Erstbefüllung: Danach ist register/punkte.csv verbindlich und wird von register.py gepflegt.
    # Ein Überschreiben hier würde die Titel aus den Steckbriefen zurücksetzen (Drift im Prüf-Gate, T2 17.12.).
    ziel = GA / "register" / "punkte.csv"
    if not ziel.exists():
        ziel.write_text(csv_text(REG_SPALTEN, reg), encoding="utf-8")
    (HIER / "grafiken").mkdir(exist_ok=True)
    bild, titel = svg(zaehl)
    (HIER / "grafiken" / "punkte_je_teil.svg").write_text(bild, encoding="utf-8")
    (HIER / "PUNKTELISTE.md").write_text(md(punkte, zaehl, rows, th_summe, titel), encoding="utf-8")
    print(len(punkte), "Punkte;", dict(Counter(p["teil"] for p in punkte)),
          dict(Counter(p["stufe"] for p in punkte)))


if __name__ == "__main__":
    main()
