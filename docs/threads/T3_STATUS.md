# T3 – Status

**Stand:** 04.12.2026 (Vergleich Nachbarkreise) · Thread „T3 – Analyse Jugendhilfe“ · Branch `claude/project-thread-21oyrv`

## Erledigt
- Briefing Jugendhilfe HH 2027, **Abschnitt 1** (E-009): Entwicklung aus den Vergleichsspalten des Plans 2027 (Ergebnis 2025,
  Ansatz 2026/2027, Finanzplanung 2028–2030), jede Zahl mit `dokument_id` und Seite; Fakt / Rechnung / Einstufung T5 / Bewertung getrennt.
- Abfragen (`abfragen.sql`) und reproduzierbare Auswertung (`auswertung.py`): Teilhaushalt 07, 17 Produkte, 14 Hilfearten mit
  Fallzahl, Aufwand je Fall und Zerlegung Mengen-/Preiseffekt (E-011), Erstattungen und Netto (Vorbericht S. 81), Kita 36111,
  Größenvergleich Kreisumlage, Stellen und Personalaufwand, Muster- und Stimmigkeitsprüfungen.

- PR #16 gemergt (03.12.2026). Danach Abschnitt 1a „Rechtlicher Rahmen“ aus `docs/06_RECHTSGRUNDLAGEN.md` (PR #14) ergänzt:
  Rechtsanspruch/Einzelfallbedarf §§ 27, 35a, 41, 42 SGB VIII, § 79 Abs. 3 (Personalbemessung), § 9 FAG ohne Zweckbindung und nur
  bis 2026 beziffert (S. 27), § 99 Abs. 3 KVG LSA.
- Befund 5 mit Seiten und Werten an T2 geschickt (Aufnahme in `pruefung`).
- PR #20 gemergt. Danach `BERICHT.md` im neuen Textmuster nach der Mustervorlage von T8 neu geschrieben (Auftrag Christian
  03.12.2026): je Einheit ein Absatz (Kernaussage, Treiber, Gegenbewegung, Finanzplanung, Auffälligkeit [Muster]), Zahlen in
  ganzen Sätzen, Beträge ab 1 Mio. EUR mit einer Nachkommastelle. Neuer **Faktencheck** je Einheit als Dreizeilenblock
  (Aussage wörtlich, Zahlen, Bewertung) mit den Stufen bestätigt/teilweise/widersprüchlich/nicht belegt/keine Aussage:
  12 Aussagen, davon 6 bestätigt, 5 teilweise, 1 nicht belegt (S. 79). Nach Hinweis von P: FC-07 (UMA) von widersprüchlich auf teilweise
  (Bezug vermutlich laufender Bestand 2026); Abgrenzung Personal TH 07 (11,2 Mio. EUR) vs. Amt 07 bei T4 (11,1 Mio. EUR) ergänzt. Zitate in
  `faktencheck_zitate.csv`, wörtlich gegen den Seitentext geprüft (TABELLEN T11, Abbruch bei fehlendem Zitat).
  Neue Einheit Unterhaltsvorschuss (34111); Bewertung T3 heißt jetzt Einschätzung [KI].
- Auftrag Christian 03.12.2026 (12:27): Fälle und Aufwand je Fall je Hilfeart als Tabelle und Grafik. `zeitreihen.py` baut für
  14 Hilfearten die Reihe Ist 2023–2024 (Vorbericht S. 74, 76, 81) und 2025–2030 (Produktblätter), schreibt
  `out/zeitreihen_hilfearten.csv/.json`, 14 SVG-Grafiken (`out/grafiken/`) und die Blöcke in `BERICHT.md` (Abschnitte 2–6).
  Farbe günstig/ungünstig wie im Atlas (blau/orange gestrichelt, unter 1 % neutral). Atlas-Paket additiv um `zeitreihen` erweitert.
  Vorjahre: weitere Quelle in `QUELLEN` eintragen; Hauptreihe Ist vor Plan, neuester Plan zuerst (erst nach Freigabe, E-007).
- Auftrag P (16:10): Landesrecht aus docs/06 B.1 in den Faktencheck. Neu in BERICHT.md Abschnitt 8 „Abgleich mit dem
  Landesrecht“: § 31 KJHG-LSA Kreisanteil 38 % (450,0 von 1.185,0 TEUR, S. 85/96; Mindestanteil 30 %) bestätigt;
  § 12a KiFöG Kreispauschalen 2026 +27 % ggü. 2019 (S. 76), Ansatz 2027 nicht nachrechenbar, nicht belegt;
  § 1 Abs. 3 KJHG-LSA vs. Produktblatt 36332 „übertragener Wirkungskreis“ (S. 649) widersprüchlich → T5-Einstufung anpassen.
  Zitate FC-13 bis FC-15 in faktencheck_zitate.csv (wörtlich geprüft).
- Auftrag P (16:19), docs/06 A-14: Unterhaltsvorschuss-Lastenteilung 30/70 (§§ 23, 24 FamBeFöG LSA) im Faktencheck
  (BERICHT.md Abschnitt 6) und neue Tabelle T12 (`out/uvg_lastenteilung.csv`). 2027: Landesanteil 68,7 % (126 TEUR unter 70 %),
  Erstattung an das Land 35 % des gebuchten Rückgriffs (810 TEUR unter 70 %); Kreis-Nettolast gesetzlich 2.250 TEUR, nach Plan
  1.566 TEUR [R]; Bewertung teilweise.
- **Nachtschicht 03./04.12.2026** (Auftrag Christian über Ü; Checkliste H10, B8, C2): neues Skript `vorjahre.py` (läuft in
  `auswertung.py` vor `zeitreihen.py`). Liest per Suchmuster aus dem Repo-Bestand: Hilfearten-Tabellen der Vorberichte HH 2020
  (Textfassung), HH 2021 (Entwurf, Textfassung), HH 2022/2023 (Teilextrakte), HH 2024 (Kurzfassung), HH 2025 (PDF), HH 2026 (Vorbericht
  und Produktblätter), Teilbudget 07 aus allen Vorberichten 2020–2027 und den Nachträgen 2025/2026, Landkreiszuweisung § 12a KiFöG.
  Ergebnis: Ist der zehn Hilfearten 2016–2025, Plan-Ist 2019–2025, Mengen/Preis 2016–2020/2020–2025, Entscheidungsspur 2024–2027.
  `BERICHT.md`: neuer Abschnitt 1.1, Langfristsätze in den Abschnitten 2 bis 5, Grafiken und Tabellen der Hilfearten ab 2016,
  FC-02 nicht belegt → **bestätigt** (Ansätze verfehlen das Ist regelmäßig, meist nach unten), FC-14 (§ 12a KiFöG) nicht belegt →
  **teilweise** (Ansatz 2027 aus Konten nachrechenbar: 14,1 Mio. EUR), FC-07 mit UMA-Fallzahlen 2024/2025 ergänzt. Offene Stellen
  Kopf (Z. 5), Kita (Z. 506) und Methode (Z. 590/592) geschlossen. Neue Befunde in Abschnitt 12 (unten 9–13).
- **Nachtschicht D3 (Christian 03.12. 21:46 über Ü): Normierung und Plausibilität.** Neues Skript `normierung.py` (läuft am Ende von
  `auswertung.py`): Einwohner 2015–2027 aus der Tabelle „Entwicklung der Verschuldung“ aller Vorberichte (47 Werte, keine Abweichung
  zwischen Plänen), Aufwand der zehn Hilfearten je Einwohner 2016–2027 (70 → 206 EUR Ist 2025 → 261 EUR Plan 2027), Zuschuss
  Teilbudget 07 je Einwohner 2019–2027 (179 → 289 → 355 EUR), Kosten je Fall je Hilfeart 2016–2025 mit fünf Prüfregeln (P1 Kleinzahl,
  P2 gegenläufiger Sprung, P3 Rangfolge, P4 Stetigkeit, P5 Planbezug) und UMA-Sonderprüfung S. 649. `BERICHT.md` Abschnitt 1.2 neu,
  Auf einen Blick Punkt 5, Abschnitt 12 und 13 ergänzt; Tabellen in `TABELLEN_NORMIERUNG.md` (N1–N6).

- **Vergleich Nachbarkreise (04.12.2026, Freigabe Christian 13:10 über Koordinator):** neuer Abschnitt 1.3 im Bericht,
  `nachbarkreise.py`, `TABELLEN_NACHBARKREISE.md`, `out/nachbarkreise.csv`, `out/nachbarkreise_posten.csv` (279 gelesene
  Kontozeilen mit Seite), Schlüssel `nachbarkreise` in `out/jugendhilfe_atlas.json` (Struktur mit T11 abgestimmt; Atlas zeichnet
  selbst, SVGs nur für den Bericht). Abgrenzung: Konten 533 in HzE + junge Volljährige/Inobhutnahme/§ 35a, ohne Personal, ohne UMA.
  Quellen: HH 2027 Saalekreis/ABI/MSH, HH 2026 BLK (Entwurf 2027 nicht veröffentlicht, T1), Ist 2024 aus HH 2026 (SK, MSH).
  Ergebnis 2027 je Einwohner: SK 249 €, ABI 252 €, BLK 235 € (Finanzplanung), MSH 428 €; Anstieg Ist 2025 → 2027: SK +25 %,
  ABI +13 %, MSH +31 %. Fallzahlen nur im SK-Plan; Kosten je Fall zwischen Kreisen nicht vergleichbar.

## Ergebnisse (Dateien)
| Datei | Inhalt |
|---|---|
| `analysen/jugendhilfe/BERICHT.md` | Briefing-Abschnitt 1 mit Kernaussagen, Belegen, Befunden, gekennzeichneter Bewertung |
| `analysen/jugendhilfe/TABELLEN.md` | alle Tabellen T1–T11 mit Belegspalte (maschinell erzeugt) |
| `analysen/jugendhilfe/faktencheck_zitate.csv` | Zitate der Verwaltung mit Seite und Faktencheck-Stufe |
| `analysen/jugendhilfe/abfragen.sql` | benannte SQL-Abfragen auf `db/haushalt.sqlite` |
| `analysen/jugendhilfe/zeitreihen.py` | Zeitreihen je Hilfeart, Grafiken, Blöcke im Bericht (läuft am Ende von `auswertung.py`) |
| `analysen/jugendhilfe/out/zeitreihen_hilfearten.*`, `out/grafiken/*.svg` | Fälle und Aufwand je Fall je Hilfeart, Grafiken |
| `analysen/jugendhilfe/auswertung.py` | Auswertung: `python3 -I analysen/jugendhilfe/auswertung.py` |
| `analysen/jugendhilfe/out/*.csv` | Hilfearten, Zerlegung, Produkte, Vorbericht S. 81, Stellen, Befunde |
| `analysen/jugendhilfe/vorjahre.py`, `TABELLEN_VORJAHRE.md` | Vorjahre 2016–2025, Plan-Ist, Teilbudget 07, Entscheidungsspur, § 12a KiFöG (V1–V9) |
| `analysen/jugendhilfe/out/vorjahre_hilfearten.csv`, `budget07.csv`, `plan_ist_hilfearten.csv`, `zerlegung_langfrist.csv`, `kita_landkreiszuweisung.csv`, `vorjahre_abweichungen.csv`, `grafiken/plan_ist_jugendhilfe.svg` | Daten der Vorjahre (lang, mit Beleg) |
| `analysen/jugendhilfe/normierung.py`, `TABELLEN_NORMIERUNG.md` | Einwohner, je Einwohner, Kosten je Fall mit Prüfregeln, UMA-Prüfung (N1–N6) |
| `analysen/jugendhilfe/out/einwohner.csv`, `je_einwohner.csv`, `plausibilitaet_je_fall.csv`, `uma_pruefung.csv` | Daten der Normierung (mit Beleg) |
| `analysen/jugendhilfe/out/jugendhilfe_atlas.json` | Datenpaket für die Ansicht „Schwerpunkt Jugendhilfe“ im Haushaltsatlas (T2) |

## Befunde (→ T0, für `docs/05_OFFENE_PUNKTE.md`)
Fakten aus der Quelle, keine Bewertung. Details: `analysen/jugendhilfe/out/befunde.csv`.
1. HH2027_T1 S. 645: Aufwand ambulante HzE 2027 „6.928.000“ ohne Minuszeichen (Druckfehler; Betrag ist Aufwand).
2. HH2027_T1 S. 649: Kopf der UMA-Kennzahl 2024–2029 statt 2025–2030; Kennzahl 6.330 €/Monat passt nur 2026 zu Fallzahl und Aufwand
   (2027: +19,9 %, 2025: −17,5 %).
3. HH2027_T1 S. 628 vs. S. 76: Kita-Elternbeiträge 2029/2030 Produktblatt 1.400 Kinder, Vorbericht 1.350 (Aufwand gleich).
4. HH2027_T1 S. 625 vs. S. 74: UVG Kosten je Zahlfall 2029 Produktblatt 4.603 €, Vorbericht 4.630,00 €.
5. Vorbericht S. 81 vs. Produktblätter Ist 2025: vier kleine Abweichungen (Pflegekinder, Inobhutnahmen; max. 601 €).
6. HH2027_T1 S. 15: Produkt 36363 gehört zum Teilhaushalt 07, ist aber keinem Berechtigungsbudget zugeordnet.
7. Vorbericht S. 81: Text „trotz sinkender Fallzahlen“ (UMA) vs. Fallzahl 55 → 66 (S. 649).
8. Kreisumlage 61111.418200 Ergebnis 2025 177.070,3 TEUR bei Schlüsselzuweisungen 0 (S. 765): Vergleichbarkeit mit den Ansätzen
   2026 ff. klären (T2/T0), bevor Zeitreihen ab 2025 gebildet werden.
9. REG_2025_Beschluss_HH_Plan_Teil_I S. 72: Spalte Ergebnis 2023 der Hilfen für junge Volljährige wiederholt 2022 (stationär
   683,2 TEUR/14,25 Fälle; HH2027_T1 S. 81: 420,1/7,83); ambulant 25,25 statt 20,92 Fälle.
10. EGH stationär 2023: 3.115,1 TEUR (REG_2025… S. 73) vs. 3.159,9 (HH2027_T1 S. 81); 2024: 3.405,0 (HH2026_T1 S. 666) vs. 3.435,0 (S. 81).
11. raw/text/2022_plan.txt S. 65/66: HzE stationär 2020 12.866,4 statt 12.886,4 TEUR; JV Pflege 2020 190,4 statt 188,5 TEUR.
12. HH2026_T1: Vorbericht S. 78 und Produktblatt S. 653 weichen bei HzE 2025/2026 ab (2026: 30,9 vs. 29,7 Mio. EUR; stationär 2025
    19,3 vs. 17,3 Mio. EUR). Vermutung: Vorbericht mit Nachtrag 2025 und Änderungen zum Entwurf (HH2026_ANL2), Produktblätter ohne → Kämmerei.
13. Ansatz 2024 Teilbudget 07: 43.754,0 TEUR (REG_2024… Kurzfassung S. 63) vs. 43.672,8 TEUR (REG_2025… S. 65).
14. HH2027_T1 S. 649: UMA Ergebnis 2025 4.449.506 € / 65 Hilfen = 5.704 €/Monat [R], gedruckt 4.704 € (genau 1.000 € weniger).
    Plan 2026: S. 649 55 Hilfen/25 Inobhutnahmen, HH2026_T1 S. 657 66/75 bei gleichen Beträgen. UMA-IO 2025: 12 Fälle, 41.390 € je IO
    (2024: 70, 11.932 €) → Frage Jugendamt.
15. Einwohner Ist 2023 = Ist 2022 = 183.974 in HH 2025–2027 (REG_2025… S. 5 „Stand 31.12.2022“, S. 30; HH2027_T1 S. 36): 2023 vermutlich
    fortgeschrieben.
16. Ambulante Eingliederungshilfe: je Fall +19 % je Jahr 2020–2025, Ansatz 2027 nochmals +16 % je Jahr (REG_2025… S. 73, HH2027_T1
    S. 658); Grund im Plan nicht genannt → Frage Jugendamt.

## Nächster Schritt
- PR Textmuster/Faktencheck: Prüfung durch P, danach Merge durch P. Faktencheck-Stufen ggf. in den Atlas übernehmen (T2, `faktencheck_zitate.csv`).
- JSON-Format `out/jugendhilfe_atlas.json` stabil halten (T2 baut die Atlas-Ansicht darauf); neue Felder nur zusätzlich.
- Ansicht „Schwerpunkt Jugendhilfe“ im Haushaltsatlas mit T2 abstimmen (Datenpaket liegt vor).
- PR #117 (Nachtschicht Vorjahre + D3) von P geprüft und gemergt (03.12.2026 23:02). Folge-PR: Kennzeichnung „Ist 2025 = Ergebnis laut HH 2027“ im Bericht (Hinweis P).
- D3 erledigt und gemergt (PR #117) bis auf zwei Punkte (unten).

**Nicht lösbar in der Nachtschicht (Grund):**
- Beschlussfassungen HH 2021, 2022, 2023 fehlen als PDF (nur Entwurf 2021 als Textfassung, 2022/2023 als Teilextrakte ohne
  Planstand); Christians PC ist aus, T1 kann nicht beschaffen. Werte daraus sind als Textfassung/Teilextrakt gekennzeichnet.
- HH 2020: Planstand ungeklärt (Register Entwurf, Manifest Beschluss); Teilbudget-Tabelle nur als Saldo „Teilabschluss“, Abgrenzung
  zu den späteren Tabellen nicht prüfbar → Zuschuss 2018–2020 nicht im Plan-Ist.
- HH 2026 Vorbericht enthält nur die Tabelle der Hilfen zur Erziehung; für junge Volljährige, Inobhutnahmen und
  Eingliederungshilfe stammen die Werte 2026 aus den Produktblättern.
- Unterhaltsvorschuss, Kita-Elternbeiträge und UMA: Fallreihen erst ab Ist 2023/2024 (ältere Vorberichte haben andere
  Tabellenformen); als Nächstes möglich, wenn gewünscht.
- D3 externe Vergleichswerte und Einwohner unter 21 Jahren: Statistisches Landesamt Sachsen-Anhalt (Statistischer Bericht 6K501
  „Kinder- und Jugendhilfe … Ausgaben“ 2023; Bevölkerung nach Altersjahren je Kreis) und Destatis sind aus der Cloud gesperrt
  (statistischebibliothek.de, statistik.sachsen-anhalt.de, destatis.de, regionalstatistik.de; Test 03.12.2026). Weg: Download über
  Christians Rechner nach `raw/pdf`, dann Abgleich je Hilfeart (Ausgaben ÷ Hilfen) und Zuschuss je Einwohner unter 21 mit Seitenbeleg.
- Jahresabschlüsse 2023/2024 weisen keine Hilfearten und kein Teilbudget ohne Querbudgets aus; ein Abgleich Ist (JA) gegen
  „Ergebnis“-Spalte ist für diese Größen nicht möglich.

## Anfragen an andere Threads
- **T2:** (a) Tabelle Vorbericht S. 81 (Hilfearten mit Erträgen, Ist 2023–2025, Plan 2026–2030) und die Kennzahltabellen S. 74/76
  als `kennzahl` (tabelle „Vorbericht Jugendhilfe“) in die DB übernehmen; Parser-Vorlage in `auswertung.py`.
  (b) Ansicht „Schwerpunkt Jugendhilfe“ im Haushaltsatlas aus `out/jugendhilfe_atlas.json` oder direkt aus der DB.
  (c) Befunde 1–6 in `pruefung` aufnehmen.
