"""Prüfung der Abschrift der Bildtabellen im Vorbericht HH 2024 (data/hh2024/vorbericht_abschrift.csv).

Der Vorbericht HH 2024 (HH2024_HP) druckt die Stellenübersichten (S. 33, 35) und mehrere Jugendhilfe-Tabellen
(S. 65, 67, 71) nur als Bild. Die Werte sind von Hand abgeschrieben (Spalte roh = Druckbild) und mit Texterkennung
(tesseract 5.3.4, deu) zweitgelesen. Ein Wert gilt als geprüft, wenn eine dieser Proben stimmt:

  Summe       Summenzeile des Bildes = Summe ihrer Teilzeilen (S. 33 Dauerstellen, S. 35 befristete Stellen)
  Rechnung    Durchschnitt = Mittel / Anzahl (S. 67, ±1 EUR); Steigerung und Mittelwert aus den Beträgen (S. 65, ±0,01)
  Gegenwert   derselbe Wert für dasselbe Jahr in einem anderen Haushalt (Seite in dessen Datenbank, Text muss dort stehen;
              Stellenübersicht 2020–2024 aus data/hh2025/vorbericht_zeitreihen.csv)

Werte ohne Probe sind nur abgeschrieben und zweitgelesen (Plan- und Stichtagsspalten, UMA 2021, Pauschalen 2020/2023).
Abweichungen zu späteren Haushalten (andere Stichtage, spätere Korrekturen) werden gemeldet, sind aber kein Fehler.

Aufruf (Repo-Root):  python3 -I tests/pruefe_abschrift_hh2024.py              prüfen (Exit 1 bei Fehler)
                     python3 -I tests/pruefe_abschrift_hh2024.py --schreiben  zusätzlich Spalte pruefung in die CSV schreiben
"""
import csv, pathlib, re, sqlite3, sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATEI = ROOT / "data" / "hh2024" / "vorbericht_abschrift.csv"
ZAHL = re.compile(r"-?\d+(?:\.\d{3})*(?:,\d+)?")

# Gegenwerte: (kennzahl, dokument_id, db-jahr, seite, text auf der Seite, zahlenteil, jahre je Zahl; None = nicht verwendet)
JS, JA = "36311 Jugendschutz: ", "36311 "
GEGEN = [
    # HH 2022, Vorbericht S. 35–37: Stellenübersicht 2022 2021 2020 2019 2018
    *[(k, "HH2022_HP", 2022, 35, t, z, [2022, 2021, 2020, 2019, None]) for k, t, z in [
        ("Planstellen Beamte", "Planstellen Beamte", "141,000 141,000 143,000 147,150 148,150"),
        ("Planstellen Beamte Sondervermögen", "", "8,000 8,000 9,000 8,850 9,850"),
        ("Stellen Beschäftigte", "Stellen Beschäftigte", "783,191 757,141 754,591 754,766 770,616"),
        ("Stellen Beschäftigte Sondervermögen", "", "0,000 0,000 0,000 0,000 1,000"),
        ("Dauerstellen gesamt", "Dauerstellen gesamt", "932,191 906,141 906,591 910,766 929,616"),
        ("davon neue Dauerstellen", "davon neue Stellen", "26,050 0,000 0,000 0,000 29,500"),
        ("davon Stellenpool (Auslernerstellen)", "davon Stellenpool (Springerstellen)", "10,000 10,000 5,000 5,500 6,700"),
        ("davon BEM-Stellen", "davon BEM-Stellen", "6,000 6,000 6,000 0,000 0,000"),
        ("Ist-Besetzung der Soll-Stellen (jeweils zum 30.06. des Vorjahres)", "", "824,299 809,798 818,981 810,265 828,076"),
        ("anteilige Besetzung", "anteilige Besetzung (30.06.)", "88,43 % 89,37 % 90,34 % 88,97 % 89,08 %")]],
    *[(k, "HH2022_HP", 2022, 36, t, z, [2022, 2021, 2020, 2019, None]) for k, t, z in [
        ("befristete Stellen - haushaltsfinanziert", "", "27,500 38,800 26,100 27,500 10,600"),
        ("Einarbeitungsstellen (inkl. ATZ)", "", "11,000 16,000 16,300 8,000 0,000"),
        ("befristete Stellen", "befristete Stellen", "38,500 54,800 42,400 35,500 10,600")]],
    ("(teil-)refinanzierte Projektstellen", "HH2022_HP", 2022, 37, "Projektstellen - (teil-)refinanziert",
     "24,150 15,300 16,800 19,800 17,800", [2022, 2021, 2020, 2019, None]),
    # HH 2023, Vorbericht S. 60: Ergebnis 2018–2021, Plan 2022–2024
    ("36111 Landkreiszuweisung § 12 KiFöG", "HH2023_HP", 2023, 60, "",
     "10.258.591 11.095.571 11.670.793 12.000.979 12.558.000", [None, None, 2020, 2021, None]),
    ("36111 Landeszuweisung § 12 KiFöG", "HH2023_HP", 2023, 60, "",
     "28.397.799 32.320.257 35.144.012 35.434.355 37.915.000", [None, None, 2020, 2021, None]),
    # HH 2025, Vorbericht S. 68: Ergebnis 2021–2023 (2023 mit späterem Stand, siehe ABWEICHUNG)
    ("36111 Landkreiszuweisung § 12 KiFöG", "HH2025_T1", 2025, 68, "§ 12a KiFöG", "12.000.978,72 11.996.903,52", [2021, 2022]),
    ("36111 Landeszuweisung § 12 KiFöG", "HH2025_T1", 2025, 68, "12 KiFöG", "35.434.354,56 35.601.995,43", [2021, 2022]),
    ("36111 Landkreiszuweisung § 12 KiFöG: prozentuale Steigerung", "HH2025_T1", 2025, 68, "", "2,83 -0,03", [2021, 2022]),
    ("36111 Landeszuweisung § 12 KiFöG: prozentuale Steigerung", "HH2025_T1", 2025, 68, "", "0,83 0,47", [2021, 2022]),
    ("36111 Landkreispauschale § 12a KiFöG: für Kinder unter 3 Jahren", "HH2025_T1", 2025, 68,
     "für Kinder unter 3 Jahren", "137,28 € 138,42 €", [2021, 2022]),
    ("36111 Landkreispauschale § 12a KiFöG: für Kinder von 3 Jahren bis zum Eintritt in die Schule", "HH2025_T1", 2025, 68,
     "", "81,19 € 81,86 €", [2021, 2022]),
    ("36111 Landkreispauschale § 12a KiFöG: für Schulkinder (Hort)", "HH2025_T1", 2025, 68,
     "für Schulkinder (Hort)", "37,31 € 37,62 €", [2021, 2022]),
    # HH 2023, Vorbericht S. 61/62: 2018–2021 Ergebnis
    ("36231 Anzahl geförderter Projekte", "HH2023_HP", 2023, 61, "Anzahl geförderter Projekte", "22 23 0 0", [None, None, 2020, 2021]),
    ("36231 Jährliche Ausgaben insgesamt", "HH2023_HP", 2023, 61, "Jährliche Ausgaben insgesamt", "35.921 39.117 0 0",
     [None, None, 2020, 2021]),
    (JA + "Anzahl geförderter Projekte Jugendschutz (IST-Zahl)", "HH2023_HP", 2023, 62, "", "27 40 27 4 10 11",
     [None, None, 2020, 2021, None, None]),
    (JS + "Mittel aus 527100", "HH2023_HP", 2023, 62, "Aufwendungen (527100)", "84.236 79.678 61.936 8.731", [None, None, 2020, 2021]),
    (JS + "Durchschnitt pro Projekt", "HH2023_HP", 2023, 62, "Durchschnitt pro Projekt", "3.120 1.992 2.294 2.183",
     [None, None, 2020, 2021]),
    (JA + "Anzahl berufsvorbereitender Angebote für benachteiligte Jugendliche (IST-Zahl)", "HH2023_HP", 2023, 62, "",
     "6 9 10 9 10 11", [None, None, 2020, 2021, None, None]),
    (JA + "Berufsvorbereitung: Mittel aus 531808 (533100)", "HH2023_HP", 2023, 62, "Aufwendungen (531808/533100)",
     "43.236 73.312 75.624 69.674", [None, None, 2020, 2021]),
    (JA + "Berufsvorbereitung: Durchschnitt pro Projekt", "HH2023_HP", 2023, 62, "Durchschnitt pro Projekt",
     "7.206 8.146 7.562 7.741", [None, None, 2020, 2021]),
    (JA + "Schulsozialarbeit an Grundschulen, Gymnasien, Berufsbildenden Schulen (IST-Zahl)", "HH2023_HP", 2023, 62, "",
     "2 1 1 0 0 5", [None, None, 2020, 2021, None, None]),
    (JA + "Schulsozialarbeit: Mittel aus 531800", "HH2023_HP", 2023, 62, "Aufwendungen (531809)", "82.683 58.260 32.597 0",
     [None, None, 2020, 2021]),
    (JA + "Schulsozialarbeit: Durchschnitt pro Projekt", "HH2023_HP", 2023, 62, "Durchschnitt pro Projekt", "41.342 58.260 32.597 0",
     [None, None, 2020, 2021]),
    # HH 2025, Vorbericht S. 70: Ergebnis 2022, 2023
    (JA + "Anzahl geförderter Projekte Jugendschutz (IST-Zahl)", "HH2025_T1", 2025, 70, "Projekte Jugendschutz", "8 5", [2022, None]),
    (JS + "Mittel aus 527100", "HH2025_T1", 2025, 70, "", "52.187,84 8.350,00", [2022, None]),
    (JS + "Durchschnitt pro Projekt", "HH2025_T1", 2025, 70, "", "6.523,48 1.670,00", [2022, None]),
    (JA + "Anzahl berufsvorbereitender Angebote für benachteiligte Jugendliche (IST-Zahl)", "HH2025_T1", 2025, 70, "Angebote für",
     "8 8", [2022, None]),
    (JA + "Berufsvorbereitung: Mittel aus 531808 (533100)", "HH2025_T1", 2025, 70, "Mittel aus 531808 in EUR", "75.320,43 91.637,41",
     [2022, None]),
    (JA + "Berufsvorbereitung: Durchschnitt pro Projekt", "HH2025_T1", 2025, 70, "", "9.415,05 11.454,68", [2022, None]),
    (JA + "Schulsozialarbeit an Grundschulen, Gymnasien, Berufsbildenden Schulen (IST-Zahl)", "HH2025_T1", 2025, 70, "Gymnasien,",
     "2 3", [2022, None]),
    (JA + "Schulsozialarbeit: Mittel aus 531800", "HH2025_T1", 2025, 70, "", "26.854,47 132.484,24", [2022, None]),
    (JA + "Schulsozialarbeit: Durchschnitt pro Projekt", "HH2025_T1", 2025, 70, "", "13.427,24 44.161,41", [2022, None]),
    ("36231 Anzahl geförderter Projekte", "HH2026_T1", 2026, 73, "Anzahl geförderter Projekte 10 (14 geplant)", "", []),
]
# UMA: HH 2023 S. 66 (Ergebnis 2020) und HH 2026 S. 79 (per 31.12.2022)
for k, t23, z23, t26, z26 in [
        ("Inobhutnahmen §42 kumuliert", "Inobhutnahmen §42 kumuliert", "13 15 11", "Inobhutnahmen §42 i.V.m. §34 kumuliert", "32,00"),
        ("Inobhutnahmen §42a kumuliert", "Inobhutnahmen §42a", "0 0 0", "Inobhutnahmen §42a kumuliert", "22,00"),
        ("Heimunterbringung - minderjährige", "Heimunterbringung - minderjährige", "30,75 18,83 8,75",
         "Heimunterbringung - minderjährige", "16,08"),
        ("Betreutes Wohnen - minderjährige", "Betreutes Wohnen - minderjährige", "11,17 0,25 0,92",
         "Betreutes Wohnen - minderjährige", "2,75"),
        ("Heimunterbringung - volljährige", "Heimunterbringung - volljährige", "1,75 1,5 1,08", "Heimunterbringung - volljährige", "0,00"),
        ("Betreutes Wohnen - volljährige", "Betreutes Wohnen - volljährige", "13,08 5,5 3,33", "Betreutes Wohnen - volljährige", "3,08"),
        ("Inobhutnahme §42 i.V.m. §33", None, None, "Inobhutnahme §42 i.V.m. §33 kumuliert", "7,00"),
        ("Erziehungbeistand §§ 27/30", "Erziehungsbeistand §§ 27/30", "0 0 0", "Erziehungbeistand §§ 27/30", "0,92"),
        ("Nachbetreuung junge Volljährige", "Nachbetreuung junge Volljährige", "6,08 6 6,83", "Nachbetreuung junge Volljährige", "0,42"),
        ("Intensive sozialpädagogische Einzelbetreuung - minderjährige", "", "0,33 1 0,58 1 0 1 1", "", "0,25 1,25 1,00 3,00 3,00")]:
    if t23 is not None:
        GEGEN.append(("36332 " + k, "HH2023_HP", 2023, 66, t23, z23, [None, None, 2020] + [None] * (len(z23.split()) - 3)))
    GEGEN.append(("36332 " + k, "HH2026_T1", 2026, 79, t26, z26, [2022] + [None] * (len(z26.split()) - 1)))

# Bekannte Unterschiede zu späteren Haushalten: (kennzahl, jahr, dokument_id, seite, späterer Wert, Erklärung)
ABWEICHUNG = [
    ("36111 Landkreiszuweisung § 12 KiFöG", 2023, "HH2025_T1", 68, "12.855.217,56", "HH 2024: Stand 15.04.2023; HH 2025: Ergebnis 2023"),
    ("36111 Landeszuweisung § 12 KiFöG", 2023, "HH2025_T1", 68, "38.567.607,86", "HH 2024: Stand 15.04.2023; HH 2025: Ergebnis 2023"),
    ("36111 Landkreispauschale § 12a KiFöG: für Kinder unter 3 Jahren", 2023, "HH2025_T1", 68, "145,94 €",
     "HH 2025 druckt für 2023 höhere Pauschalen (späterer Bescheid)"),
    ("36111 Landkreispauschale § 12a KiFöG: für Kinder von 3 Jahren bis zum Eintritt in die Schule", 2023, "HH2025_T1", 68, "86,31 €",
     "HH 2025 druckt für 2023 höhere Pauschalen (späterer Bescheid)"),
    ("36111 Landkreispauschale § 12a KiFöG: für Schulkinder (Hort)", 2023, "HH2025_T1", 68, "39,66 €",
     "HH 2025 druckt für 2023 höhere Pauschalen (späterer Bescheid)"),
    ("36231 Jährliche Ausgaben insgesamt", 2022, "HH2026_T1", 73, "27.048,00", "HH 2025 und HH 2026 drucken für 2022 27.048,00 EUR"),
]


def zahl(s):
    return float(s.replace("€", "").replace("%", "").strip().replace(".", "").replace(",", "."))


def toleranz(roh):
    m = re.search(r",(\d+)", roh.split(" (")[0])
    return 0.5 * 10 ** -(len(m.group(1)) if m else 0) + 1e-9


def seitentext(cache, jahr, dok, seite):
    if (dok, seite) not in cache:
        con = sqlite3.connect(f"file:{ROOT / 'db' / f'haushalt_{jahr}.sqlite'}?mode=ro", uri=True)
        r = con.execute("SELECT text FROM seite WHERE dokument_id=? AND seite=?", (dok, seite)).fetchone()
        cache[(dok, seite)] = re.sub(r"\s+", " ", r[0]) if r else ""
    return cache[(dok, seite)]


def main():
    rows = list(csv.DictReader(open(DATEI, encoding="utf-8")))
    idx = {(r["kennzahl"], int(r["jahr"]), r["spalte"]): r for r in rows}
    wert = defaultdict(dict)  # kennzahl → jahr → wert (Spalte 2020/2 ausgenommen)
    for r in rows:
        wert[r["kennzahl"]].setdefault(int(r["jahr"]), float(r["wert"]))
    proben, fehler = defaultdict(list), []

    def gilt(k, j, art, ok, text):
        if ok:
            proben[(k, j)].append(art)
        else:
            fehler.append(f"{art}: {k} {j}: {text}")

    # 1 Summen
    for seite, summe, teile in [(33, "Dauerstellen gesamt", ["Planstellen Beamte", "Planstellen Beamte Sondervermögen",
                                                             "Stellen Beschäftigte", "Stellen Beschäftigte Sondervermögen"]),
                                (35, "befristete Stellen", ["befristete Stellen - haushaltsfinanziert", "Einarbeitungsstellen (inkl. ATZ)"])]:
        for j, v in wert[summe].items():
            s = sum(wert[t][j] for t in teile)
            ok = abs(s - v) < 0.0005
            for k in [summe] + teile:
                gilt(k, j, f"Summe S. {seite}", ok, f"{s:.3f} ≠ {v:.3f}")
    # 2 Rechnung: Durchschnitt pro Projekt = Mittel / Anzahl
    for anz, mit, dur in [(JA + "Anzahl geförderter Projekte Jugendschutz (IST-Zahl)", JS + "Mittel aus 527100", JS + "Durchschnitt pro Projekt"),
                          (JA + "Anzahl berufsvorbereitender Angebote für benachteiligte Jugendliche (IST-Zahl)",
                           JA + "Berufsvorbereitung: Mittel aus 531808 (533100)", JA + "Berufsvorbereitung: Durchschnitt pro Projekt"),
                          (JA + "Schulsozialarbeit an Grundschulen, Gymnasien, Berufsbildenden Schulen (IST-Zahl)",
                           JA + "Schulsozialarbeit: Mittel aus 531800", JA + "Schulsozialarbeit: Durchschnitt pro Projekt")]:
        for j, d in wert[dur].items():
            n, m = wert[anz][j], wert[mit][j]
            soll = m / n if n else 0.0
            ok = abs(soll - d) <= 1.0
            for k in (anz, mit, dur):
                gilt(k, j, "Rechnung S. 67", ok, f"{m:.0f} / {n:.0f} = {soll:.1f} ≠ {d:.0f}")
    # 3 Rechnung: Steigerung und Mittelwert 2019–2023; Vorjahre 2018/2019 aus HH 2023 S. 60
    vorjahr = {"36111 Landkreiszuweisung § 12 KiFöG": {2018: 10258591, 2019: 11095571},
               "36111 Landeszuweisung § 12 KiFöG": {2018: 28397799, 2019: 32320257}}
    for betrag, vj in vorjahr.items():
        z = {**vj, **wert[betrag]}
        st = {j: (z[j] / z[j - 1] - 1) * 100 for j in z if j - 1 in z}
        for j, v in wert[betrag + ": prozentuale Steigerung"].items():
            ok = abs(st[j] - v) <= 0.01
            gilt(betrag + ": prozentuale Steigerung", j, "Rechnung S. 65", ok, f"{st[j]:.3f} ≠ {v}")
            gilt(betrag, j, "Rechnung S. 65", ok, "Steigerung passt nicht")
        mw = sum(st[j] for j in range(2019, 2024)) / 5
        v = wert[betrag + ": Mittelwert der Steigerung 2019–2023"][2023]
        gilt(betrag + ": Mittelwert der Steigerung 2019–2023", 2023, "Rechnung S. 65", abs(mw - v) <= 0.01, f"{mw:.3f} ≠ {v}")
    # 4 Gegenwerte
    cache = {}
    for k, dok, dbj, seite, text, zahlen, jahre in GEGEN:
        txt = seitentext(cache, dbj, dok, seite)
        nadel = f"{text} {zahlen}".strip()
        if nadel not in txt:
            fehler.append(f"Gegenwert: Text nicht auf {dok} S. {seite}: {nadel!r}")
            continue
        if not zahlen:  # nur Textprobe (Zahl mit Zusatz in Klammern)
            r = idx.get((k, 2022, "per 31.12. 2022"))
            gilt(k, 2022, f"Gegenwert {dok} S. {seite}", r is not None and float(r["wert"]) == 10.0, "10 erwartet")
            continue
        for z, j in zip(ZAHL.findall(zahlen), jahre):
            if j is None:
                continue
            v = wert[k].get(j)
            r = next((x for x in rows if x["kennzahl"] == k and int(x["jahr"]) == j), None)
            ok = v is not None and abs(zahl(z) - v) <= toleranz(r["roh"]) + 1e-6
            gilt(k, j, f"Gegenwert {dok} S. {seite}", ok, f"{z} ≠ {v}")
    # Stellenübersicht 2020–2024 aus dem Vorbericht HH 2025 (Textebene, data/hh2025/vorbericht_zeitreihen.csv)
    namen = {"anteilige Besetzung in v.H.": "anteilige Besetzung"}
    for g in csv.DictReader(open(ROOT / "data" / "hh2025" / "vorbericht_zeitreihen.csv", encoding="utf-8")):
        k, j = namen.get(g["kennzahl"], g["kennzahl"]), int(g["jahr"])
        if g["tabelle"] != "Vorbericht Stellenübersicht" or j not in wert.get(k, {}):
            continue
        r = next(x for x in rows if x["kennzahl"] == k and int(x["jahr"]) == j)
        ok = abs(float(g["wert"]) - wert[k][j]) <= toleranz(r["roh"]) + 1e-6
        gilt(k, j, f"Gegenwert {g['dokument_id']} S. {g['seite']}", ok, f"{g['roh']} ≠ {r['roh']}")
    hinweise = []
    for k, j, dok, seite, spaeter, warum in ABWEICHUNG:
        txt = seitentext(cache, int(dok[2:6]), dok, seite)
        if spaeter.replace(" €", "") not in txt:
            fehler.append(f"Abweichung: {spaeter} nicht auf {dok} S. {seite}")
        hinweise.append(f"{k} {j}: HH 2024 {next(x['roh'] for x in rows if x['kennzahl'] == k and int(x['jahr']) == j)}, "
                        f"{dok} S. {seite}: {spaeter} ({warum})")

    # Ergebnis je Wert
    for r in rows:
        p = proben.get((r["kennzahl"], int(r["jahr"]))) if r["spalte"] != "2020/2" else None
        r["pruefung"] = "; ".join(sorted(set(p))) if p else "nur abgeschrieben und zweitgelesen"
    n_ok = sum(1 for r in rows if not r["pruefung"].startswith("nur"))
    print(f"{len(rows)} Werte, davon {n_ok} geprüft (Summe, Rechnung oder Gegenwert), {len(rows) - n_ok} nur abgeschrieben")
    for s in sorted({int(r['seite']) for r in rows}):
        rs = [r for r in rows if int(r["seite"]) == s]
        print(f"  S. {s}: {len(rs)} Werte, {sum(1 for r in rs if not r['pruefung'].startswith('nur'))} geprüft")
    for h in hinweise:
        print("  Hinweis: " + h)
    for f in fehler:
        print("  !! " + f)
    if "--schreiben" in sys.argv and not fehler:
        with open(DATEI, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"{DATEI.relative_to(ROOT)}: Spalte pruefung geschrieben")
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
