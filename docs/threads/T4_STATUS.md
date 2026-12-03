# T4 – Status

**Stand:** 03.12.2026 · Thread „T4 – Stellenplan & Personal“ · Branch `claude/project-thread-lm220x`

## Erledigt
- Abschnitt 1 (nur Plan 2027, E-007/E-009): Stellenveränderungen 2026 → 2027 je Zeile, Amt und Laufbahn/Entgeltgruppe;
  Besetzungsquote Ist 30.06.2026 zu Soll 2026; Personalaufwand 2025–2030 je Amt, Produkt und Sachkonto; Abgleich Stellen ↔
  Personalaufwand mit Musterprüfung nach E-011 (Regeln P1–P9); KU/KW-Vermerke; befristete und Projektstellen.
- Alle Zahlen aus `db/haushalt.sqlite` (main), Beleg `HH2027_T1` + Seite; Stichproben der Kernwerte gegen Seitentext (S. 120,
  315, 324, 463, 510, 767) bestätigt. Abstimmungen in `analysen/personal/ergebnis_2027/pruefungen.txt` alle „ok“.

## Ergebnisse (Dateien)
- `analysen/personal/BERICHT.md` – Bericht Abschnitt 1, seit 03.12. im Textmuster der Mustervorlage T8
  (`/mnt/project-files/t8/MUSTERVORLAGE_ANALYSETEXT.md`): je Einheit Kernaussage, Treiber, Gegenbewegung, Finanzplanung,
  Auffälligkeit [Muster]; Faktencheck-Blöcke (Aussage der Verwaltung mit Seite, Zahlen, Bewertung) zu 19 Aussagen des
  Vorberichts und der Produktblätter; Übersichtstabelle Faktencheck; KI-Einschätzung in eigenem Abschnitt [KI].
- `analysen/personal/auswertung_2027.py` – erzeugt alle Tabellen (`python3 -I analysen/personal/auswertung_2027.py`)
- `analysen/personal/ergebnis_2027/` – `amt_2027.csv`, `produkt_2027.csv`, `stellen_aenderungen_2027.csv`,
  `stellen_gesamt_aenderungen.csv`, `stellen_laufbahn_2027.csv`, `ku_kw_vermerke_2027.csv`, `befristet_projekt_2027.csv`,
  `personalaufwand_gesamt.csv`, `personalaufwand_sachkonten.csv`, `umschichtung_502100.csv`, `pruefungen.txt`

## Befunde (→ T0)
1. Sachkonto 502100 (Versorgungskassen Beamte): 2027 bei 11141 Personalmanagement 205.900 → 2.939.200 € (S. 315), übrige
   80 Produkte −2.417.300 €; ohne Erläuterung im Produktblatt (S. 314). Verzerrt jeden Ämtervergleich mit Vorjahren.
2. Medienzentrum 24322: Teilstellenplan Soll 2027 6,0 Stellen (S. 201), Personalaufwand 122.500 € (S. 463), Produktblatt 1,00 VbE
   (S. 462) – Stellenplan und Ansatz passen nicht zusammen (ergänzt T2-Befund 3).
3. Vorbericht S. 38 nennt 4 Beamtenstellen, die „mittels KU-Vermerk“ in Tarifstellen umgewandelt werden; Teil A (S. 126) enthält
   2027 nur KU-Vermerke für Hebungen. Prüffrage.
4. Personaldeckungsreserve 61211.501999: −1,0 Mio. (2026), −0,5 Mio. (2027), 0 ab 2028 (S. 767).
5. Datenhinweis an T2: `stelle.hinweis` im informatorischen Teil (S. 278–280) steht bei einzeiligen Einträgen doppelt
   („vorübergehender Mehrbedarf vorübergehender Mehrbedarf“). Keine Zahl betroffen; T4 gibt den Text einfach aus.

## Überarbeitung Textmuster (03.12.2026)
- Auftrag Christian über Koordinator: Zahlen in ganzen Sätzen statt Ketten mit „-->“, eigener Abschnitt Faktencheck.
- CSV-Spalten unverändert (Atlas T2 nicht betroffen); Zahlen unverändert gegenüber PR #15, Seitenbelege je Amt gegen
  `stelle`/`wert` neu geprüft. PR prüft P, danach merged P.

## Zeitreihe Stellenplan, Stufe 1 (03.12.2026 abends)
- Auftrag Christian über Koordinator: Entwicklung Stellenplan und Stellen je Amt, Besetzung über die Zeit, Abbildung des
  Stellenplans in der Kostenplanung (100 % oder Mischkalkulation), Vergleich über HH-Jahre.
- Ergebnis: `analysen/personal/zeitreihe/BERICHT_ZEITREIHE.md` mit drei SVG-Grafiken, CSVs in `zeitreihe/ergebnis/`
  (`stellen_gesamt_zeitreihe.csv`, `stellen_amt_zeitreihe.csv`, `stellen_produkt_zeitreihe.csv`, `teilstellenplaene.csv`,
  `personalbudget_plan_ist.csv`, `abstimmung.txt`). DBs unverändert; Stellenplan 2026 eigener Parser (mit T2 abgestimmt).
- Befunde an T0/T2: Teilstellenpläne 2026 = 1.022,099 gegen Gesamtstellenplan 1.021,599 (Differenz in 6 Entgeltgruppen);
  Vorbericht 2026 Ist 30.06.2025 879,862 gegen Stellenplan 880,859; neue Dauerstellen 2023: 4,000 (HH2026 S. 34) gegen 6,955
  (HH2027 S. 38); Vorjahresspalte Soll 2026 im Plan 2027 weicht bei 18 Produkten vom Beschluss 2026 ab.
- Stufe 2 offen (E-007): Stellenpläne 2024/2025 und Vorberichte Personalbudget 2021–2025, erst nach Freigabe durch Christian.

## Nächster Schritt
- Ansicht „Personal“ im Haushaltsatlas mit T2 abstimmen (Datenquelle: CSVs in `ergebnis_2027/`).
- Abschnitt 2 nach Freigabe der Vorjahres-PDFs (E-007/E-013): Plan-Ist je Amt, Fortschreibung befristeter Stellen,
  wandernde Finanzplanung Personalaufwand, Herkunft älterer KU-Vermerke.

## Anfragen an andere Threads
- **T2:** Atlas-Ansicht „Personal“ aus `analysen/personal/ergebnis_2027/amt_2027.csv` und `produkt_2027.csv` (Spalten mit Präfix
  `einst_` als Einstufung kennzeichnen); Befund 5 (doppelter Hinweistext) bei Gelegenheit im Parser beheben.
- **R:** § 5 KomHVO LSA (Stellenplan, befristete Stellen nachrichtlich) und § 76 KVG LSA mit Fundstelle in `06_RECHTSGRUNDLAGEN.md`,
  sobald vorhanden; der Bericht zitiert sie bisher nur nach Vorbericht S. 38.
