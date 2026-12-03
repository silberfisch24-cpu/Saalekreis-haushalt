# T4 – Status

**Stand:** 03.12.2026, Nachtschicht · Thread „T4 – Stellenplan & Personal“ · Branch `claude/project-thread-lm220x`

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
- Stufe 1 gemergt (PR #95, P ohne Befund).

## Zeitreihe Stellenplan, Stufe 2 und Langfristreihe (Nachtschicht 03./04.12.2026)
- Auftrag Ü (Nachtschicht-Checkliste B9, H7, C1), Freigabe 2024/2025 durch Christian (E-007, 03.12. 22:27).
- Ergebnis: `BERICHT_ZEITREIHE.md` Abschnitte 4–10 (Langfristreihe 2017–2027, Ämter 2019–2027, Methode der Personalkostenplanung
  2020–2027 mit Faktencheck zu 9 Aussagen, wandernde Finanzplanung, befristete Stellen, ältere KU/KW-Vermerke, Grenzen, [KI]).
  `personal/BERICHT.md`: „Offene Punkte für Abschnitt 2“ durch Ergebnisse mit Verweisen ersetzt.
- Neue Skripte: `quellen.py`, `personalaufwand_2025.py`, `langfrist.py`, `befristete.py`, `ku_vermerke.py`; `teilstellenplaene.py`
  um 2020, 2021, 2024, 2025 erweitert; `grafiken.py` um zwei Grafiken.
- Neue CSVs in `zeitreihe/ergebnis/`: `stellen_gesamt_lang.csv`, `stellen_amt_lang.csv`, `stellen_revisionen.csv`,
  `personalbudget_lang.csv`, `finanzplanung_wandernd.csv`, `personalaufwand_hh2025.csv`, `befristete_zeilen.csv`,
  `befristete_fortschreibung.csv`, `ku_kw_herkunft.csv`, `belegpruefung.txt` (67 Belege, alle gefunden). Spalten mit Präfix
  `einst_` sind Einstufungen oder Rechnungen.
- Abgleich: Personalaufwand je Produkt aus dem PDF 2025 = Tabelle `wert` in `db/haushalt_2025.sqlite` (1.800 Werte, 0 Abweichungen;
  dabei Parserfehler 502100 bei 36111 über Seitenwechsel gefunden und behoben). Tabelle `stelle` 2025 nicht verwendet (ungeprüft, Hinweis P).
- Befunde an T0: (1) Methodenwechsel belegt: bis 2022 Vollansatz, ab 2023 Verrechnung mit Tarifsteigerung, Abschläge 2024 −1,5,
  NT 2026 −1,0, 2027 −0,5 Mio. EUR; Unterschreitung 2023 −2,6 bis 2025 −0,5 Mio. EUR. (2) Ist 30.06.2024 dreifach: VB 858,831,
  Gesamtstellenplan 858,062, Teilstellenpläne 859,829 (HH2025_T1 S. 33, 128/137/138, 140–278). (3) Quote-Definition im VB seit 2026
  geändert ohne Hinweis (2022: 88,43 % gegen 90,97 %). (4) Finanzplanung Personal wandert je Plan um 3–4 Mio. EUR nach oben.

- Nachtrag D5 (Christian über Ü, 03.12. 22:46): Personalaufwand je Stelle je Amt 2023–2027 [R] mit TVöD-Abgleich in Abschnitt 6.1;
  Deckung des Soll durch den Ansatz 94,8 % (2023), 91,9 % (2024), 89,0 % (2025); Ausreißer je Amt erklärt oder als Frage markiert
  (09-1, 01-1, 06-3, 06-4, 02-1). Neue CSV `deckung_soll.csv`, neue Spalten in `stellen_amt_lang.csv`.

## Nicht lösbar (mit Grund)
- Stellen je Amt für die Stichtage 30.06.2021 und 30.06.2022: Für 2022 und 2023 liegen nur die Vorberichte als Textfassung vor, kein
  Teilstellenplan.
- Ansatz 2023 je Produkt aus dem Beschluss 2023/2024: Die Kurzfassung 2024 hat keine Teilergebnispläne; genutzt wird die Vorjahresspalte
  des Plans 2025 (kann Nachträge enthalten).
- Je-Amt-Werte 2019–2021 nur aus Textfassungen (2021 Entwurf); Summen weichen vom Vorbericht ab (30.06.2019: 813,2 gegen 819,0).
- Gesamtstellentabelle Vorbericht 2024 ist ein Bild ohne Text; Werte 2024 aus späteren Vorberichten.
- JA 2024 „47 freie Planstellen berücksichtigt“: im Plan keine Zahl dazu, nicht prüfbar.
- Zwei ältere KU-Vermerke („nach Stellenbewertung“, ohne Datum) nicht eindeutig zurückverfolgbar.

## Nächster Schritt
- Ansicht „Personal“ im Haushaltsatlas mit T2 abstimmen (Datenquelle: CSVs in `ergebnis_2027/`).
- Stufe 2 an P zur Prüfung; danach T2 die neuen CSVs für den Atlas melden.

## Anfragen an andere Threads
- **T2:** Atlas-Ansicht „Personal“ aus `analysen/personal/ergebnis_2027/amt_2027.csv` und `produkt_2027.csv` (Spalten mit Präfix
  `einst_` als Einstufung kennzeichnen); Befund 5 (doppelter Hinweistext) bei Gelegenheit im Parser beheben.
- **R:** § 5 KomHVO LSA (Stellenplan, befristete Stellen nachrichtlich) und § 76 KVG LSA mit Fundstelle in `06_RECHTSGRUNDLAGEN.md`,
  sobald vorhanden; der Bericht zitiert sie bisher nur nach Vorbericht S. 38.
