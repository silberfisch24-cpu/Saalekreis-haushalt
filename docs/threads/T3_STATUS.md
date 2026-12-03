# T3 – Status

**Stand:** 03.12.2026 · Thread „T3 – Analyse Jugendhilfe“ · Branch `claude/project-thread-21oyrv`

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

## Nächster Schritt
- PR Textmuster/Faktencheck: Prüfung durch P, danach Merge durch P. Faktencheck-Stufen ggf. in den Atlas übernehmen (T2, `faktencheck_zitate.csv`).
- JSON-Format `out/jugendhilfe_atlas.json` stabil halten (T2 baut die Atlas-Ansicht darauf); neue Felder nur zusätzlich.
- Ansicht „Schwerpunkt Jugendhilfe“ im Haushaltsatlas mit T2 abstimmen (Datenpaket liegt vor).
- Abschnitt 2 / Entscheidungsspur Jugendhilfe 2024–2027 (E-013), sobald Christian die Vorjahres-PDFs freigibt (E-007).

## Anfragen an andere Threads
- **T2:** (a) Tabelle Vorbericht S. 81 (Hilfearten mit Erträgen, Ist 2023–2025, Plan 2026–2030) und die Kennzahltabellen S. 74/76
  als `kennzahl` (tabelle „Vorbericht Jugendhilfe“) in die DB übernehmen; Parser-Vorlage in `auswertung.py`.
  (b) Ansicht „Schwerpunkt Jugendhilfe“ im Haushaltsatlas aus `out/jugendhilfe_atlas.json` oder direkt aus der DB.
  (c) Befunde 1–6 in `pruefung` aufnehmen.
