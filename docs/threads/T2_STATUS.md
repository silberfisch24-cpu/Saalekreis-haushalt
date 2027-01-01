# T2 – Status

**Stand:** 03.12.2026 · Thread „T2 – Parser & Datenbank (HH 2027)“ · Branch `claude/project-thread-y98hhy`

## Erledigt
- **HH 2027 (Beschlussvorlage BV 062/2026, Kreistag 09.12.2026) vollständig erfasst**, Planstand `Beschlussvorlage`
  (P-07); Entwurfswerte der in Anl. 2 geänderten Positionen zusätzlich als Planstand `Entwurf` (P-05).
- Alle Vergleichsspalten des Plans 2027: Ergebnis 2025, Ansatz 2026, Ansatz 2027, Finanzplanung 2028–2030, VE (Sp. 7)
  und VE-Fälligkeiten; Stellenplan mit Soll 2027, Soll 2026 (Vorjahr) und Ist-Besetzung 30.06.2026; Kennzahlen mit allen
  gedruckten Jahren; Vorbericht-Zeitreihe Stellen 2022–2027.
- Schema 0.2 (mehrjahresfähig: `planjahr` + `planstand` je Wert; Vorjahre kommen als weitere Planstände ohne Umbau dazu).
  Vorjahres-Dokumente aus `raw/pdf/MANIFEST.csv` sind nur **registriert** (`dokument.geladen = 0`), keine Datenaufnahme (E-007).
- Neu: Ämter/Stabsstellen (Berechtigungsbudgets lt. S. 15) mit Produktzuordnung → Auswertung je Amt (Ergebnis, Stellen).
- Recherche: Volltextsuche über Seiten, Produktinformationen und Objekte (Produkt, Sachkonto, Amt, Maßnahme, Anlagenzeile);
  Kommandozeile `scripts/suche.py`.
- Prüfungen: 106 automatische Plausibilitätsprüfungen (0 Fehler, Quellbefunde dokumentiert), unabhängige Stichprobe
  (1.350 Werte, zweites Werkzeug pdftotext, mit Spalten-/Jahresprüfung) und Vollerhebung aller Anlagenzeilen.

## Ergebnisse (Dateien)
| Datei | Inhalt |
|---|---|
| `db/haushalt.sqlite` | Datenbank (Schema 0.2), inkl. Tabelle `pruefung` mit allen Prüfergebnissen |
| `db/schema.sql` | Schema 0.2 mit Sichten `v_produkt_ergebnis`, `v_amt_ergebnis`, `v_amt_produkt_ergebnis`, `v_amt_stellen`, `v_stellen_produkt` |
| `data/dokumente_2027.csv` | 9 Dokumente der BV 062/2026 mit Ratsinfo-URL und Datei |
| `data/hh2027/*.csv, *.jsonl` | Extrakte (Pläne, Produkte, Produktinfos, Kennzahlen, Stellenplan, Anlagen, Ämter, Anl. 2, Gemeinden, Vorbericht) |
| `data/hh2027/ocr/` | OCR-Hilfsfassung der Seiten ohne Textebene (nur Volltextsuche, keine Zahlen daraus) |
| `data/hh2027/pruefberichte/stichprobe.md` | Unabhängige Stichprobe + Vollerhebung Anlagen |
| `data/hh2027/pruefberichte/quellseiten.md` | Quellseitenliste je Datensatz |
| `scripts/extract_2027.py` | Ruft alle Extraktoren auf (`extract_plaene`, `_produkte`, `_stellenplan`, `_anlagen`, `_aemter`, `_vorbericht`, `_bv_anlagen`) |
| `scripts/build_db.py` | Baut die DB und schreibt die Prüfergebnisse (alter Prototyp: `build_db_v01_prototyp.py`) |
| `scripts/suche.py` | Recherche: `suche.py <Begriff>`, `suche.py produkt 36331`, `… konto 533100`, `… amt 07`, `… budget 07` |
| `tests/test_plausibilitaet.py`, `tests/stichprobe.py` | Prüfungen (Exit-Code ≠ 0 bei Fehlern) |

Umfang: 53.014 Werte (`wert`), 5.706 Stellenwerte, 3.008 Kennzahlwerte, 147 Produkte, 486 Sachkonten, 24 Ämter + 9 Querbudgets,
1.033 Produktinfo-Abschnitte, 1.258 Seitentexte.

Ablauf (Repo-Root): `python3 -I scripts/extract_2027.py` → `python3 -I scripts/build_db.py` →
`python3 -I tests/test_plausibilitaet.py` → `python3 -I tests/stichprobe.py` → `python3 -I scripts/bericht_quellseiten.py`.

### Was die Prüfungen absichern
- Ergebnisplan: alle Zeilenidentitäten (5.682), Sachkonten → Produktzeile (5.490), Produkte → Teilhaushalt (1.500),
  Teilhaushalte → Gesamtplan (150); Finanzplan: Identitäten (420), Teilfinanzpläne → Gesamtfinanzplan (114).
- Abgleich mit der Vorlage BV 062/2026: Erträge, Aufwendungen, Fehlbetrag, Investitionsauszahlungen, VE, Kreditaufnahme – identisch.
- Stellenplan: Summenzeilen je Spalte, Teilstellenpläne = Gesamtstellenplan, Vorbericht-Übersicht = Stellenplan,
  Produktblatt-VbE = Teilstellenplan (131 von 135 identisch).
- Anlagen: Anl. 2 Objektsummen (32), Anl. 4 Gesamtsummen, Anl. 3 Gesamteinnahmen Hochbau, VE-Übersicht = Teilfinanzpläne.
- Anlagen (neu nach Prüf-Thread P): Anl. 1 Σ Einzelposten = Gesamtzuschuss (3 Jahre) und Obersumme 41431 = Σ darunter;
  Anl. 2 Tiefbau Σ = „5221 Summe“; Anl. 3 je Maßnahme Ausgaben − Zuweisungen = „Zuschuss“ (35 Maßnahmen Hoch- und Tiefbau),
  Tiefbau-Rekapitulation je Sachkonto und „Zuschuss Tiefbau gesamt“; Maßnahmen-Nr. steht in der eigenen Kopfzeile und
  keine Bezeichnung trägt eine fremde Nummer (267 Zeilen).
- Stichprobe: 1.348 von 1.350 Werten automatisch bestätigt, 2 manuell (Umbruch im Druck, Druckfehler); Anlagen 655/655 Zeilen.

## Korrekturen nach unabhängiger Prüfung (Thread P, 03.12.2026)
Nur Zuordnungen/Bezeichnungen der Anlagenzeilen; alle 2.915 Anlagenwerte (Beträge, Jahre) vor und nach der Korrektur identisch.
- Anl. 2 Hochbau (S. 97–102): Objektüberschriften ohne Kennung (Schulen, Museen, Hallen) als Kontext erkannt (106 Zeilen trugen
  fälschlich „VG Burg-Café - 18 (Wettin)“); Zeile „521102 Erhöhter Erhaltungsaufwand“ S. 98 erhält Produkt 24321.
- Anl. 2 Tiefbau (S. 103–105) und Anl. 3 Tiefbau (S. 110–112): Blocksatz je Maßnahme – Maßnahmen-Nr. und Sachkonto stammen
  aus der eigenen Kopfzeile (vorher teils Nummer der Nachbarzeile, z. B. 16,2 TEUR jetzt 02.0059; 865,0 TEUR jetzt 02.0002 K 2064;
  S. 103 Konto 522100 statt 522110); Maßnahme 02.0080 läuft über den Seitenwechsel; Rekapitulationszeilen ohne Maßnahme.
- Anl. 1 Zuschüsse (S. 95–96): „Gesamtzuschuss für freiwillige Aufgaben“ und Obersumme „41431 Gesundheitshilfe – freiwillige
  Leistungen“ als Summe (Σ Einzelposten 2027 = 3.590.950 € wie gedruckt; die Obersumme 94.700 € = Σ der fünf darunter-Zeilen,
  daher bleiben die darunter-Zeilen Einzelposten); Sachkonto aus „Produkt.Sachkonto“ (74 Zeilen ergänzt); eingerückte Posten
  ohne eigene Kennung stehen unter Produkt/Sachkonto der Zeile darüber.
- Anl. 3 Hochbau: Objektüberschrift, die im Druck in der „Zuschuss“-Zeile der vorigen Maßnahme steht, als Kontext der nächsten Zeile.
- Entwurf (F4): Anl. 2 BV nennt Maßnahmebeträge, keine Kontosummen. Entwurf je Sachkonto wird jetzt abgeleitet als
  Ansatz 2027 der Vorlage − Σ Änderungen des Kontos (53 Konten, eindeutig je Konto, Herleitung im Feld `hinweis`).
  Investitions-, Finanzierungs- und VE-Änderungen stehen nur in `planaenderung` (Teilfinanzplan ohne Sachkontenebene).
  Quellbefund: 41411.414003 und 41441.531809 (je +25.000 €, Maßnahme 13.0172) haben keine Zeile im Teilergebnisplan.
- Anl. 2 Hochbau (F5): Finanzierungszeile 11171.414107 ÖGD-Pakt (S. 97) und „Zuschuss“ der Schlussübersicht S. 102
  nicht mehr als Einzelposten (Nachrichtlich bzw. Summe).
- Nebenbefunde P: Stellenplan Nachwuchs S. 278 ohne doppelte Bezeichnungen (N1); Beamte „Summe/insgesamt“ ohne
  Laufbahngruppe (N2); 14 unlesbare Kennzahlwerte als Druckfehler in `pruefung` (N4, `kennzahlen_verworfen.csv`);
  Annahme TEUR für Anl. 3 Anh. 2 dokumentiert (N7). Offen: N3 Spaltenzählung S. 700/742, N5 geteilte Kennzahlnamen.
- Neuer Quellbefund: Anl. 3 Tiefbau Rekapitulation S. 112 – FAG-Zeile 2028 = 2.421,1 + 2.754,1 TEUR (= Zeile „Stadt und Land“);
  „Zuschuss Tiefbau gesamt“ stimmt nur ohne gesonderten Abzug der Stadt-und-Land-Zeile.

## Befunde (→ T0, für `docs/05_OFFENE_PUNKTE.md`)
Alle Befunde sind Fakten aus der Quelle (Dokument + Seite), keine Bewertung.
1. **Rücklagen (zu P-01):** Übersicht Rücklagen, HH2027_T1 S. 769: „Rücklage aus Überschüssen des ordentlichen Ergebnisses“
   Stand Beginn 2026 **36.485,6 TEUR**, voraussichtlich Beginn 2027 **24.600,0 TEUR** (Fußnote: steht zum Haushaltsausgleich
   zur Verfügung). Die Vorlage nennt 19,6 Mio. EUR lt. Jahresabschluss 2025 – drei verschiedene Bezugsgrößen, Abgleich offen.
2. **Ämterzuordnung (S. 15):** Produkte 36363 (Ausgaben für sonstige Maßnahmen) und 41442 (Impfzentrum) haben Teilergebnispläne,
   sind aber keinem Berechtigungsbudget zugeordnet; 31332 und 31352 sind dem Ausländeramt zugeordnet, haben aber kein Produktblatt.
3. **Medienzentrum 24322:** Produktblatt Personaleinsatz 1,00 VbE (S. 462), Teilstellenplan Soll 2027 = 6,0 Stellen (S. 201).
4. **Anl. 3 Investitionsprogramm, „Gesamtausgaben Hochbau“ (S. 109):** Σ der Ausgabenzeilen (ohne Grunderwerb 032100)
   2028 und 2029 identisch mit dem Druck; 2026: Σ 3.977,9 vs. gedruckt 4.067,9 TEUR (+90,0); 2027: Σ 17.926,3 vs. 17.661,3 TEUR
   (−265,0 = Konto 081100, Gleisanlage Übungszwecke, S. 106). Einzelzeilen sind vollständig gegen den Druck bestätigt;
   Abgrenzung der gedruckten Gesamtsumme manuell klären. Gesamteinnahmen Hochbau stimmen exakt.
5. **Druckfehler in Kennzahltabellen:** S. 645 (36331, Aufwendungen ambulante HzE 2027 ohne Minus: 6.928.000), S. 450 (23111,
   Jahreskopf „205“), S. 628 (36111), S. 635 (36251, „2027“ doppelt), S. 617 (54711, „2029“ doppelt), S. 649 (36332, Kopf der
   Kennzahlen 2024–2029 gegenüber Grundzahlen 2025–2030). Werte unverändert übernommen, Spalte (`kennzahl.spalte`) maßgeblich.
6. **Anl. 3 Anh. 2 BV (Gemeinden):** Bad Lauchstädt 2025 Druckbild „1.530.4“ (als 1.530,4 TEUR gelesen).
7. **Gesamtfinanzplan Z30 2028 (S. 122):** 1 € Rundungsdifferenz im Druck (Anfangsbestand centgenau, übrige Zeilen gerundet).
8. **Seiten ohne Textebene:** Teil I S. 1, 2, 8, 119, 125, 302, 348, 532, 620, 706, 760 sind Deckblätter/Zwischentitel/Leerseiten
   (OCR geprüft) – keine fehlenden Zahlen. Anl. 3 Anh. 3 (Abfrage Gemeinden) liegt nur als Scan vor; OCR nur für die Suche.
9. **Dateinamen (P-07, E-013):** erledigt durch T1 (PR #11, `2027_Vorlage_…`, inkl. `data/dokumente_2027.csv` und
   `scripts/extract_2027.py`); die DB wird im Folge-PR mit den neuen Namen gebaut.
10. **Ortsangaben ohne Gemeinde:** „Nähe Friedrichsbad“ (K 2145, S. 104) bleibt „Ort offen“. „Zachswitzsch“ (K 2127, S. 110)
   wird auf Weisung von Christian (03.12.2026) als Druckform von Zaschwitz (Wettin-Löbejün) geführt; Hinweis in `ort_zuordnung`.

## Folge-PR nach PR #6 (03.12.2026)
- **E-010 Gemeinde/Ort:** Tabellen `gemeinde` (20 Gemeinden aus Anl. 3 Anh. 2), `ortsteil` (325 Einträge aus
  `data/orte/ortsteile.csv`, je Eintrag Quelle: Wikipedia-Gliederung der Gemeinde, abgerufen 03.12.2026; für 18 Gemeinden,
  Schraplau nennt keine Ortsteile, Nemsdorf-Göhrendorf hat keine), `ort_zuordnung` (Fundstelle je Anlagenzeile und Feld,
  Rang 1 Kopf/Bezeichnung, 2 Bemerkung, 3 Produktstandort). Sichten `v_ort_objekt` (eine Zeile je Objekt) und
  `v_wert_gemeinde` (jeder Wert genau einmal: Gemeinde der Anlagenzeile → Produktstandort → „kreisweit“). Regeln in
  `scripts/orte.py`; Prüfliste `data/hh2027/pruefberichte/ort_zuordnung_pruefliste.csv`. Mehrdeutige Ortsnamen (Ostrau,
  Trebitz, Naundorf, Zscherben …) werden nur über weitere eindeutige Orte derselben Zeile aufgelöst, sonst „Ort offen“.
- **T5 Aufgabenart:** Tabelle `aufgabenart` um `spielraum`, `querschnitt`, `sicherheit` erweitert; `data/aufgabenart.csv`
  (aus PR #8, Einstufung T5) wird geladen, wenn vorhanden.
- **E-013:** Planstand heißt `Vorlage`; die 53 abgeleiteten Entwurfswerte (F4) sind entfernt. Anl. 2 bleibt Differenzposten in
  `planaenderung`; Sicht `v_aenderung_vorlage` stellt jeden Posten neben den Ansatz der Vorlage (55 von 57 Ergebnisplan-Konten
  gefunden, 2 als Quellbefund).
- **Anl. 3 Hochbau:** Objektüberschriften, die im Druck über der Kennung der nächsten Maßnahme stehen, hingen an der
  vorigen Zeile (S. 106–109, 8 Zeilen, z. B. „SK "Prof. Otto Schmeil" Gröbers“ bei 21619 statt 21621). Korrigiert;
  Beträge unverändert (2.915 Werte identisch).
- **S. 98:** Kontext „VG Kirchplan Querfurt - 1 H3H-Vermerk …“ → „VG Kirchplan Querfurt - 13“.
- **N3/N5 Kennzahlen:** Spalten fortlaufend 1–6 (S. 314, 317, 700, 701, 735, 742); mehrzeilige Bezeichnungen vollständig
  (u. a. S. 700, 735, 742, 745, 748, 757). Alle 2.924 Kennzahlwerte unverändert.
- Nach Prüfung P (PR #13): S. 745/748 Kennzahl-Bezeichnung korrigiert (mittig gesetzte Bezeichnung); Sicht
  `v_gemeinde_anlagen` (nur Einzelzeilen der Anl. 1–4, getrennt nach Aufwand/Auszahlung und Ertrag/Einzahlung) und
  Warnhinweis an `v_wert_gemeinde` (alle Ebenen nebeneinander, Summen nur mit Ebenenfilter).
- Nach Merge von #8/#10/#11: DB mit Dateinamen `2027_Vorlage_…` und T5-Einstufung gebaut; Blocksummen = T5
  (A 86.691.800, B 32.651.500, C 117.429.400, D −201.752.800 €, Ansatz 2027).
- Prüfungen: 117, 0 fehlgeschlagen. Stichprobe unverändert 1.348/1.350.

## PR #19 und Atlas-Erweiterung (03.12.2026)
- **PR #19 (gemergt):** Vorbericht-Tabellen Jugendhilfe S. 74/76/81 als `kennzahl` (tabelle „Vorbericht Jugendhilfe“,
  54 Zeilen, 432 Werte; Summenprüfung Hilfeart = Σ Unterarten, Toleranz 1,5 €). Befunde T3 als Quellbefunde in `pruefung`,
  darunter Befund 5: Vorbericht S. 81 gegen die Produktblätter S. 645/652/655 (4 Abweichungen, nur Ist 2025).
  Stellenplan-Vermerke auf S. 278–280 entdoppelt (Befund T4). Nach Befund P gilt das nur dort; die echten Doppelvermerke auf
  S. 173 und S. 248 bleiben erhalten (zwei Prüfungen dazu). Stand: 129 Prüfungen, 0 fehlgeschlagen.
- **Haushaltsatlas:** `scripts/export_suche.py` übernimmt zusätzlich, nur lesend, `analysen/personal/ergebnis_2027/*.csv`
  (T4) und `analysen/jugendhilfe/out/jugendhilfe_atlas.json` (T3).
  - Ansicht „Personal“ (#stellen): je Amt, Stellenänderungen, Nachwuchs-/Projektstellen.
  - Personalblock je Amt und Produkt; 04-2 verweist auf 04-1.
  - Ansicht „Jugendhilfe“ (#jugendhilfe): Hilfearten, Menge/Preis, Befunde.
  - Spalten `einst_*` und Muster sind als „Einstufung T4“ gekennzeichnet, Rechnungen T3 als „Auswertung T3“.
- DB neu gebaut mit der T5-Einstufung aus PR #18.

## Nächster Schritt
- Nach Abnahme durch den Prüf-Thread: Merge; danach Auswertungs-Threads (T3–T6) können auf `db/haushalt.sqlite` aufsetzen.
- Nach dem Kreistag 09.12.2026: Beschlussfassung als Planstand `Beschluss` nachtragen (Änderungen in der Sitzung).
- Teil II (Wirtschaftspläne der Beteiligungen) ist nur als Seitentext durchsuchbar, nicht tabellarisch erfasst – bei Bedarf beauftragen.
- Vorjahre: Extraktoren sind über `dokument_id`/`planjahr` parametrisiert; Start erst nach Freigabe der PDFs durch Christian (E-007).

## Anfragen an andere Threads
- **T0 – Entscheidung Schema 0.2 (Nummer vergibt T0):** „Schema 0.2: Jeder Wert trägt `planjahr` (HH-Jahr des Plans) und
  `planstand` (Entwurf/Beschlussvorlage/Beschluss/Nachtrag/Jahresabschluss); Vergleichsspalten eines Plans (Ergebnis hj-2,
  Ansatz hj-1, Ansatz hj, Finanzplanung hj+1…hj+3) werden mit ihrem Bezugsjahr `jahr` und `art` gespeichert. Ämter =
  Berechtigungsbudgets (`budget.art='Berechtigungsbudget'`) mit Zuordnung `budget_produkt`; Mehrfachzuordnungen erlaubt
  (Schulen: 04-1 und 04-2). Vorjahre kommen als weitere Planstände hinzu, ohne Schemaänderung.“ – bitte in
  `docs/03_ENTSCHEIDUNGEN.md` aufnehmen und `docs/02_DATENMODELL.md` auf Schema 0.2 nachziehen (T2 liefert gern den Text).
- **T0 → `docs/05_OFFENE_PUNKTE.md`:** Befunde 1–4 oben; P-03/P-04 für HH 2027 erledigt (Voll-PDF, neue Parser).
- **T1:** Falls die 2027-Dateien umbenannt werden (P-07), Bescheid an T2 (Anpassung `data/dokumente_2027.csv`).

## Befund P: Anl. 4 Folgezeilen (03.12.2026)
- Anl. 4 bewegliches AV (HH2027_T1 S. 113–116): Produktnummer steht im Druck nur in der ersten Zeile eines Produkts.
  90 Folgezeilen hatten `produkt_nr` NULL; jetzt aus der letzten Produktzeile vererbt (über Seitenwechsel, Abschluss
  an Summenzeilen). Ausgaben 2027 ohne Produkt vorher 5.723.900 €, jetzt 0 €; Summe Anl. 4 unverändert 6.955.600 €.
- Bemerkung: reine Bemerkungszeilen gehören zur Wertezeile darüber (Ausnahme mittig gesetzte Zelle, ≤ 4 pt darunter).
  25 Bemerkungen korrigiert, u. a. S. 114 Museum 061100 „Ankäufe für die Sammlungen“ statt KatS-Text.
- Anl. 3 (S. 106–112): kein Fall, alle Einzelzeilen haben Produkt. Anl. 2 Tiefbau (S. 103–105): 38 Zeilen ohne
  Produkt, dort ist im Druck keine Produktnummer gedruckt (nur Projekt 02.xxxx) – bewusst nicht ergänzt.
- 2 neue Prüfungen (131, 0 fehlgeschlagen).

## Atlas: Lesbarkeit und T5-Ergänzungen (03.12.2026, DV 2026-12-03-1235)
- Aufklappbereiche über die volle Tabellenbreite: Freiwillige Leistungen (Kennzahlenleiste, Auffälligkeiten in Sätzen,
  Kontentabelle mit vollen Kontonamen und Seitenbeleg), Pflicht/freiwillig (Begründung), Anlagen-Bemerkungen,
  Stellenplan-Hinweise, Stellenänderungen, befristete Stellen. Personal als Kennzahlenleiste. Keine Pfeilketten mehr.
- Export `freiwillig_zusatz` (PR #43 T5): Faktencheck und Analysesätze je Objekt, Kultur-Fundstellen, Verteilung auf
  Gemeinden mit Einzelnachweis. faktencheck.csv Zeile 26311 hat „;“ statt „|“ vor der Bewertung – Export rückt das zurecht.

## Atlas: Jugendhilfe-Diagramme, Gemeinden über Jahre, aktive Filter (03.12.2026, DV 2026-12-03-1345)
- Jugendhilfe: je Hilfeart Diagramme Fallzahl und Aufwand je Fall 2023–2030 (Daten T3 PR #51/#53, keine Exportänderung nötig).
- Freiwillige Leistungen: Abschnitt „Leistungen an und für die Gemeinden über mehrere Jahre“ mit Jahresumschaltung und
  Summe über gewählte Jahre (T5 PR #52; Export transfer/gemeinde_jahr/ausreisser, Summen nur zeitreihe=ja und zaehlt_in_summe=ja).
- Aktiver Filter/Tab sichtbar: gewählter Chip gefüllt in Akzentfarbe mit Haken, aktiver Navigationspunkt unterstrichen.

## 2026-12-03 – Atlas: Bereich „Schulden & Rücklagen“ (T10)
- `scripts/export_suche.py`: `schulden_sv()` liefert zusätzlich `berichte.v1/v2` (Markdown aus `analysen/verbindlichkeiten_ruecklagen/`, nur gelesen).
- Atlas (Datenversion 2026-12-03-1815): eigener Bereich `#schulden` mit Kernaussagen, Abschnitten V1/V2 und Faktencheck in voller Breite, Tabellen in T€.
- Ordentliche Rücklage Beginn 2027: beide Werte als ungeklärter Widerspruch gezeigt, Vorbericht HH2027_T1 S. 92 (19.666,1 T€) und Rücklagenübersicht HH2027_T1 S. 769 (24.600,0 T€), Differenz [R] +4.933,9 T€; Hinweis auf HH2027_VORLAGE S. 1. Keine Auflösung durch T2.
- Übersicht: Karte T10 verlinkt in den neuen Bereich.


## 2026-12-03 – Vorjahr 2026 eingearbeitet (Beschluss BV 871/2025)
- Entscheidung (Christian/Koordinator): Plan 2026 = Beschluss vollständig; Nachtrag 1/2026 (BV 973/2026) folgt als Änderungsebene (`planaenderung`).
- Eine DB je Planjahr, gleiches Schema: `db/haushalt.sqlite` (2027 Vorlage), `db/haushalt_2026.sqlite` (2026 Beschluss). Aufbau: `python3 -I scripts/build_db.py 2026`, Prüfung: `python3 -I tests/test_plausibilitaet.py db/haushalt_2026.sqlite`.
- Quellen: `data/dokumente_2026.csv` (HH2026_T1, _T2WP, _ANL2, _ANL3, _ANL3_ANH1–3, NT1-Vorlage und Lesefassung); Zwischendaten `data/hh2026/`.
- Umfang: 54.679 Werte, 149 Produkte, 5.957 Stellenzeilen, 20 Gemeinden.
- Kernprüfungen 2026 ohne Abweichung: Ergebnisplan-Identitäten (5.754), Kontensummen (5.496), Produkt→Budget (1.500), Budget→Gesamt (150), Finanzplan.
- Parser leicht verallgemeinert (Anl. 2 Erhaltung „20xx bis 20xx“, „keine Planung“ in Anh. 2); 2027-Ausgaben unverändert, 2027-Tests 132/0.
- **Offen 2026 (Parser-Lücken, Zahlen dort noch nicht verwenden):** Stellenplan-Abschnitt Sondervermögen nicht erkannt (6 Beamte in Kernverwaltung), Summenzeile Arbeitnehmer liest 0, Projektstellen 25,8 statt 21,8; Anl. 2 Erhaltung (komprimiertes Layout, 61 Summenabweichungen, Folgezeilen ohne Produkt); Anl. 4 Druck-Summen nicht gefunden; Anl. 3 Rekapitulationen; Anl. 2 Änderungen zum Entwurf nicht gelesen. Übrige Testfehler sind 2027-spezifische Seitenprüfungen.

## 2026-12-03 – Nachtrag 1/2026 als Änderungsebene
- `scripts/extract_nachtrag.py` liest „Änderungen zum Plan 2026 – 1. Nachtrag“ (HH2026_NT1 S. 20–24) → `data/hh2026/nachtrag_aenderungen.csv` (74 Einzelzeilen).
- In `planaenderung` mit stand_alt „Beschluss“, stand_neu „Nachtrag1“, getrennt nach Erträge/Aufwendungen bzw. Ein-/Auszahlungen.
- Sicht `v_nachtrag_konto`: Ansatz Beschluss + Änderung = Ansatz nach Nachtrag je Konto (Ergebnisplan). „Plan 2026“ im Nachtrag ist teils je Maßnahme, nicht je Konto; deshalb rechnet die Sicht mit dem Konto-Ansatz aus dem Beschluss. Ohne Konto-Ansatz: Werterhaltung (WE, ohne Produkt), 11141/501999 (pauschale Personalkürzung), 12261/545200.
- Prüfungen: Σ Einzeländerungen = gedruckte „Veränderung durch Nachtrag“ in allen 5 Teilen; Plan neu = alt + Änderung in allen Zeilen. Anker: Jahresergebnis alt −35.456.100 € und Saldo Investitionstätigkeit alt −15.337.900 € stimmen mit HH2026_T1 S. 128/129.

## 2026-12-03 – Atlas: Jahresvergleich 2026/2027 (DV 2026-12-03-1950)
- Neuer Bereich `#jahre` „2026/2027“: Gesamtergebnisplan und alle Produkte (Zeile 25) mit Ergebnis 2024, Plan 2026 Beschluss, Nachtrag, Plan 2026 nach Nachtrag, Plan 2027 und Veränderung; dazu die 74 Nachtragspositionen mit Beleg.
- Befund (Fakt): „Ansatz 2026“ im HH 2027 = Plan 2026 nach 1. Nachtrag (alle 4 Gesamtzeilen). Je Produkt weichen 21 Produkte ab, zusammen +289.300 € = Saldo der Werterhaltungszeilen ohne Produkt (NT1 S. 21); die Personalkürzung −1 Mio. € steht im HH 2027 bei 61211 statt 11141.
- Export: `vorjahr()` in export_suche.py liest db/haushalt_2026.sqlite; Seitentexte nur für zitierte 2026-Seiten. Stellenplan und Anl. 2–4 2026 werden nicht exportiert (P: noch nicht verwenden).
- Nachtrag-Zeilen tragen Lesart-Vermerke (P-Hinweise zu 11141/501999 und 14.0025).

## 2026-12-03 – Atlas: Stellen-Zeitreihe T4 (DV 2026-12-03-2115)
- Bereich Personal: Stellenübersicht 2021–2027 (Vorbericht, je Zeile Beleg) und Tabelle je Amt mit Soll 2025–2027, Ist 30.06.2025/2026 und Personalaufwand 2024–2027.
- Produktseiten: Zeile „Stellen und Personalaufwand 2025 bis 2027“ mit Belegen auf die Teilstellenpläne HH 2026 und HH 2027.
- Quelle: analysen/personal/zeitreihe/ergebnis (T4, PR #95 von P geprüft). Einstufungen T4 sind gekennzeichnet. Zitierte HH2026-Seiten sind als Seitentext enthalten.

## 2026-12-03 – Atlas: Hauptbefund A4 Mittelabfluss (DV 2026-12-03-2130)
- Übersicht/Hauptbefunde: vierte Karte A4 mit Kernaussage aus `analysen/hauptbefunde/A4_MITTELABFLUSS.md`, Grafik `out/a4_mittelabfluss.svg` (als Bild eingebettet) und aufklappbarer Jahrestabelle aus `out/a4_mittelabfluss.csv`.
- A4 steht nicht in `hauptbefunde_atlas.json`; der Export ergänzt die Karte aus den T9-Dateien, sobald dort kein A4-Eintrag ist (ein späterer JSON-Eintrag von T9 hat Vorrang).

## 2026-12-03 Nachtschicht – Zeitreihen Plan-Ist und wandernde Finanzplanung (H5/H6)
- `scripts/zeitreihe.py` liest alle `db/haushalt*.sqlite` und schreibt nach `data/zeitreihe/`:
  - `zeitreihe_werte.csv`: jeder gedruckte Wert ohne Sachkonto (Ergebnis- und Finanzplan; Gesamt, Budget, Produkt) mit Quellplan, Art, Beleg.
  - `plan_ist.csv`: Ansatz eines Jahres (aus dem Plan des Jahres und aus der Vorjahresspalte des Folgeplans) gegenüber dem Ergebnis aus dem Plan zwei Jahre später; Differenz = Rechnung.
  - `fp_wandernd.csv`: Wert eines Zieljahres nacheinander laut HH-Plänen (Finanzplanung → Ansatz), mit Beleg je Plan.
- Stand jetzt: aus HH 2026 und HH 2027 (Plan-Ist 2025 nur mit Ansatz laut Folgeplan HH 2026). Nach Aufnahme HH 2025 einfach neu laufen lassen.

## 2026-12-03 Nachtschicht – HH 2025 (H2)
- `db/haushalt_2025.sqlite` (Beschluss BV 724/2024/1, HH2025_T1, 778 S.): 150 Produkte, Ist 2023, Ansatz 2024/2025, FP 2026–2028. Aufbau: Extraktoren wie 2026 nach `data/hh2025/`, dann `build_db.py 2025`.
- Kernprüfungen ohne Abweichung: Ergebnisplan-Identitäten (5.790), Konten → Produkt (5.628), Produkt → Budget (1.500), Budget → Gesamt (150), Finanzplan (114/420).
- 1. Nachtrag 2025 (BV 833/2025, HH2025_NT1 S. 18–19) als Änderungsebene: 27 Einzelzeilen, alle 5 Teilsummen stimmen mit dem Druck (Erträge −978.600, Aufwendungen +4.686.300, Inv. Ein +85.000, Inv. Aus +412.500, Liquiditätskredit +2.000.000). `extract_nachtrag.py` hat dafür ein zweites Druckbild („2025“).
- Anker: Jahresergebnis Ansatz 2025 = +17.166.700 € (HH2025_T1 S. 122) = „bisheriger Ansatz“ NT1 S. 20; nach Nachtrag +11.501.800 € = Ansatz 2025 laut HH2026_T1 S. 128.
- **Nicht gelöst / noch nicht verwenden (2025):** Stellenplan wie 2026 (Sondervermögen nicht erkannt, Summenzeile Arbeitnehmer 0, Projektstellen) – für Stellen die T4-Zeitreihe nutzen; Anl. 2 Erhaltung/Anl. 3/Anl. 4 Summenprüfungen; kein Gemeindeverzeichnis (Anl. 3 Anh. 2 ist 2025 eine Scan-Abfrage, keine Saldo-Tabelle) → keine Ortszuordnung; Vorbericht-Jugendhilfe 2025 nicht gelesen (2027-Seitenlogik). Übrige Testfehler sind 2027-spezifische Seitenprüfungen.
- `zeitreihe.py` neu gelaufen (jetzt HH 2025–2027); Spalten nach Hinweis P: `ergebnis_lt_plan`, Stand je Ansatz, Abbruch bei mehreren Planständen je DB.

## 2026-12-03 Nachtschicht – HH 2024 Kurzfassung (H3) und Freigabe-Kennzeichen
- `db/haushalt_2024.sqlite` aus HH2024_KF (Kurzfassung, 318 S.; BV 575/2023/1): Gesamtergebnisplan (S. 116), Gesamtfinanzplan (S. 117–118) und Teilergebnispläne der Budgets 01–09 (S. 274–311); Ergebnis 2022, Ansatz 2023/2024, FP 2025–2027; dazu Ämter/Budgets S. 15. Keine Produkte, Konten, Stellen, Anlagen (in der Kurzfassung nicht enthalten).
- **Nicht lösbar:** Budget 10 (S. 314–315) ist ein Scan ohne Textebene; OCR-Werte gehen nach Regel nicht in Faktentabellen. Rechnerisch (Gesamt − Σ Budgets 01–09) ergibt sich für 2024 genau der Ansatz von Budget 10 laut HH2025_T1 (Erträge 183.896.300, Aufwendungen −785.700, Ergebnis 184.682.000) [R].
- Anschluss: Ansatz 2024 laut HH2024_KF S. 116 = Ansatz 2024 laut HH2025_T1 S. 122 (Erträge 427.657.200, Aufwendungen 429.768.400, Jahresergebnis −2.111.200). Budgets 02 und 09 weisen in HH 2025 für 2024 andere Ansätze aus (Verschiebung 1.317.000 € Aufwand von 02 nach 09, Summe gleich) – Fakt aus beiden Drucken, Ursache nicht erläutert.
- Freigabe maschinenlesbar (Hinweis P): `pruefung` enthält je DB Zeilen `pruef_art='Freigabe'`, `ergebnis='nicht freigegeben'` für ungeprüfte Tabellen (2025/2026: stelle, anlage_zeile, kennzahl; 2024: wert „freigegeben mit Einschränkung“, Budget 10 fehlt). Konfiguration `NICHT_FREI` in build_db.py.
- `data/zeitreihe/` umfasst jetzt HH 2024–2027.

## 2026-12-03 Nachtschicht – Eckwerte Jahresabschlüsse 2023/2024 (H4)
- `scripts/extract_ja.py` → `data/ja/ja_eckwerte.csv` (354 Werte): Bilanz (alle Positionen Aktiva/Passiva mit Vorjahr; u. a. Rücklagen, Sonderposten, Rückstellungen, Verbindlichkeiten), Ergebnisrechnung (ordentlich/außerordentlich/Jahresergebnis, Plan/Ergebnis/Abweichung), Finanzrechnung (lfd. Verwaltung, Investition, Finanzierung; Plan/Ist). dokument_id nach T9-Konvention `REG_<Datei>`, Seite = PDF-Seite.
- Prüfungen in `data/ja/ja_pruefungen.txt`: 21/21 ok (Aktiva = Passiva je Stichtag, Bilanz 2024 Vorjahresspalte = Bilanz 2023, Erträge − Aufwendungen = Ergebnis, Ein − Aus = Saldo).
- `plan_ist.csv` hat jetzt `ist_lt_jahresabschluss` (Gesamtzeilen 9/17/18/22, 2023/2024). Jahresergebnis: 2023 −1.232.562,31 €, 2024 +5.481.490,00 € (JA) = Ergebnisspalte der Pläne.
- Druckfehler Quelle: Bilanz 2023 Pos. 2.3.2 „3.249.331.11“ (Punkt statt Komma), als 3.249.331,11 gelesen.
- Druckbild-Befund (Hinweis P zu #107): `ja_pruefungen.txt` führt ihn jetzt als Zeile „HINWEIS Druckbild“ (REG_2023_JA_Jahresabschluss S. 12).

## 2026-12-03 Nachtschicht – Atlas-Sammelrunde (B15), DV 2026-12-03-2200
- Leuna & Kreisumlage: neuer Abschnitt „Langfristreihe 2019–2027“ aus T7 (#103, `zeitreihe_kreisumlage.json` und `…_gemeinden.csv`): Grafik gesamt/Leuna/übrige 19, Tabelle mit Fundstelle je Jahr, aufklappbar je Gemeinde 2019–2027 mit Δ 2019–2026 [R]. Fundstellen außerhalb der HH-Pläne 2024–2027 stehen als Text.
- Jahresvergleich (#jahre, Menüpunkt jetzt „Jahresvergleich“): drei neue Abschnitte aus H4–H6: Plan-Ist 2023–2025 der Gesamtzeilen 9/17/18/22 (Ansatz, Ansatz lt. Folgeplan, Ergebnis lt. Plan, Ist lt. JA), wandernde Finanzplanung je Zieljahr 2025–2029 (HH 2024–2027), Bilanz 31.12.2022–2024 und Finanzrechnungssalden Plan/Ist 2023/2024. Zitierte Seiten aus HH2024_KF und HH2025_T1 sind im Atlas aufrufbar.
- T10 (#106): `t10_atlas.json` durch Neuexport übernommen. T8 (#104) war bei der Runde noch offen; nach Merge genügt ein Neuexport (keine Codeänderung nötig).
- H8 Investitionsprogramme: erledigt mit Verweis auf T10 #106 (`analysen/verbindlichkeiten_ruecklagen/out/vorjahresvergleich_modell.csv`); keine eigene Aufnahme durch T2.
- Nachtrag zur Runde: Personal-Seite mit T4-Langreihe (#111): Stellen 2018–2027 (Stellenübersicht, Beleg je Wert; Textfassungen als „Z.“), Personalbudget Plan/Ergebnis 2019–2027 mit Ausschöpfung [Einstufung T4], Personalaufwand in der Finanzplanung HH 2024–2027, Deckung Soll 2023–2025 [Einstufung T4], aufklappbar Soll und Quote je Amt 2019–2027.
- T3 #117 (Jugendhilfe ab 2016) folgt nach Merge per Neuexport; Format bleibt gleich.

## 2026-12-03 Nachtschicht – Atlas-Runde 2 (DV 2026-12-03-2215)
- Atlas Version 38 (DV 2026-12-03-2200) nach Merge #114 veröffentlicht.
- Übersicht: Hauptbefund A5 Treffsicherheit (T9 #112) als Karte mit Kernaussage und beiden Grafiken; A1–A3 mit Vorjahren über die JSON. Wie A4 ergänzt der Export A5 aus den T9-Dateien, solange die JSON keinen A5-Eintrag hat.
- Leuna: Kreisumlage je Einwohner 2019–2027 (T7 #115) mit Median, Spannweite, Faktor Leuna; Auffälligkeiten je Gemeinde; Einwohner mit Fundstelle beim Überfahren der Gemeindetabelle.
- Personal: Aufwand je besetzter Stelle 2023–2025 und Ansatz je Soll-Stelle 2024–2027 je Amt (T4 Abschnitt 6.1), Verweis auf den Bericht.
- Freiwillige Leistungen: Zuschussbedarf je Besucher/Schüler/Teilnehmer 2023–2030 (T5 normierung.csv) im Objekt-Detail; zitierte Planseiten mit exportiert.
- T8-Texte (#104) und T5-ID-Umbenennung (#118) durch Neuexport übernommen. T3 #117 noch offen.
- Nachtrag Runde 2 (DV 2026-12-03-2230): Jugendhilfe-Zeitreihen ab 2016 (T3 #117) durch Neuexport; neuer Abschnitt „Jugendhilfe je Einwohner 2016–2027“ (je_einwohner.csv). Belege der Zeitreihen zu Dokumenten ohne Seitentext im Atlas stehen jetzt als Text statt als toter Link; der Export übernimmt aus den Jahres-DBs nur geladene Dokumente.
- Letzte Runde der Nachtschicht (DV 2026-12-03-2245): Neuexport mit T8 #122 (D4 Zuschuss je Mengeneinheit in den Produkttexten); keine Codeänderung außer der Datenversion.
- Abschluss Nachtschicht (DV 2026-12-03-2300): Jugendhilfe-Seite mit Plausibilisierung Aufwand je Fall 2016/2020/2025 und Einstufung P1–P5 (T3 plausibilitaet_je_fall.csv); Neuexport mit T8 #125 (Belegtexte).

## 2026-12-04 Berichte im Atlas statt GitHub-Links (Auftrag Koordinator nach Christian, DV 2026-12-04-0600)
- Alle Berichte der Analyse-Threads (`analysen/**/*.md`, `docs/06_RECHTSGRUNDLAGEN.md`, 31 Dateien) werden unverändert nach `berichte.json` exportiert (SVG-Grafiken als data-URI) und im Atlas als eigene Seite `#b-<Pfad>` gerendert: Überschriften mit Anker (`#b-<Pfad>~<anker>`, GitHub-Schreibweise), Tabellen, Listen, Zitate, Grafiken. Die Datei wird erst beim ersten Aufruf geladen.
- „Ganze Analyse lesen“, „Ganzer Bericht“, „Steckbrief“, „Bericht T7/T4“, „Tabellen und Regeln T3“ öffnen jetzt diese Seiten. Keine Verweise mehr auf github.com in der Leseransicht.
- Links in Berichten und T8-Texten: auf andere `.md` → Atlas-Seite (auch absolute GitHub-Links des Repos und Dateinamen in Code-Schrift); auf CSV/Skripte → nur Text; fremde Seiten (z. B. Pressemitteilungen) weiter im neuen Fenster.
- Korrektur nach P (#131): Ankersprung wirkt auch beim ersten Öffnen (nach Laden von berichte.json); Links nur auf Berichte, die im Atlas enthalten sind (`berichte_pfade` in daten.json, eindeutiger Dateiende-Treffer als Rückfall, z. B. `ergebnis_2027/UEBERSICHT.md`); Pfade unter /mnt und nicht exportierte Dateien bleiben Text.

## 2026-12-21 – HH 2024 vollständig (Ist 2022 je Produkt)
- `db/haushalt_2024.sqlite` jetzt aus dem vollständigen Plan `HH2024_HP` (772 S., T29 #360) statt der Kurzfassung: 152 Produkte mit Konten, Kennzahlen, Stellenplan, Anlagen, Produktinformationen. Damit liegt das Ist 2022 je Produkt vor; die Lücke 2022 ist geschlossen (A-02 angepasst).
- Abgleich: Satzung 8/8, JA 2022 13/13, Ansatz 2024 = JA 2024 und Plan 2025; Gesamt-/Budgetwerte unverändert gegenüber der Kurzfassung. Budget 10 nur über Produkte (S. 764–765 Grafik), als bekannter Befund dokumentiert. Bericht: `data/hh2024/BERICHT_HH2024.md`.
- Überleitung 152 → 147 Produkte: `data/hh2024/ueberleitung_produkte_2024_2027.csv` (Generator in GENERATOREN).
- Folgeänderungen: `sammle_ketten.py`/`pruefe_zitate.py` auf HH2024_HP, `zeitreihe.py` und `build_chronologisch.py` neu gelaufen (2024 jetzt mit Produkten), `erzeuge_ab.py` (A-00/A-01: Ist je Produkt fehlt nur noch 2019/2020). Werte der Auswertungen unverändert, nur Belege HH2024_KF → HH2024_HP.

## 2026-12-21 – Ist 2019 je Produkt (vorläufig, Entwurf HH 2021)
- Auftrag Koordinator nach Christian: Lücke 2019 schließen. Spalte „Ergebnis 2019“ aus dem Entwurf HH 2021 (HH2021_E, 135 Produkte) als Planstand „Entwurf“ in `db/haushalt_2021.sqlite`; in sich stimmig, Abstand zu Beschluss-Druck und JA 2019 dokumentiert (Bericht `data/hh2020/BERICHT_HH2020_2021.md`).
- `build_db.py` liest zusätzlich `plaene_entwurf.csv`; `plausi_vorjahre.py` wählt das Hauptdokument im Hauptplanstand und prüft den Entwurf (Prüfung 7); `zeitreihe.py` lässt den Entwurf für 2021 aus. Teil A: Ist je Produkt fehlt nur noch 2020.

## 2026-12-21 – Vergleichbarkeit 2019–2027 (Produkte im Zuschnitt 2027)
- Auftrag Koordinator nach Christian („Vergleichbarkeit herstellen“), Freigaben: Ansatz 2021 aus Entwurf 2022, Kennzahlen Vorjahre, Texterkennung Teilfinanzpläne 2023.
- Neu: Ist 2020 und Ansatz 2021 je Produkt aus dem Entwurf HH 2022 (`HH2022_E`, Planstand „Entwurf“ in `db/haushalt_2022.sqlite`; Σ = Beschluss-Gesamtplan, Ansatz 2021 je TH = HH2021_T1 250/250). Teilfinanzpläne 2023 per geprüfter Texterkennung (1.920/1.920). Stellen je Produkt 2020–2023 (Teilstellenpläne), Kennzahlen 2020–2023.
- Überleitung aller Produkte auf die 147 Produkte 2027: `scripts/ueberleitung_produkte.py` → `data/zeitreihe/ueberleitung_produkte_2027.csv`, `ist_produkt_2027.csv` (2018–2025), `ansatz_produkt_2027.csv` (2020–2027).
- `plausi_vorjahre.py` Prüfung 7 allgemein für Entwurf-Ist und Entwurf-Ansatz; `zeitreihe.py` lässt den Entwurf auch 2022 aus; Teil A (A-00/A-01/A-02) nachgeführt. Bericht: `data/zeitreihe/BERICHT_VERGLEICHBARKEIT.md`.

## 2027-01-01 – Abgelaufene bekannte Befunde (Gate rot seit 01.01.2027)
- Ursache: 11 Einträge in `tests/bekannte_befunde.csv` mit Frist 31.12.2026 (9 Plausibilität Vorjahre, 2 Atlas). Alle geklärt, keine Frist verlängert, kein Datenfehler.
- 2025 [6] (8 Einträge): Ansatz 2025 im Plan 2025 ≠ „Ansatz Vorjahr“ im Plan 2026 erklärt der 1. Nachtrag 2025 vollständig (HH2025_NT1 S. 18/19). `plausi_vorjahre.py` Prüfung 6 rechnet die Nachtragsveränderungen jetzt ein, wenn der Nachtrag keine Gesamtzeilen hat (Kontenebene; im Finanzplan ohne zahlungsunwirksame Konten 416/547/57), und prüft zusätzlich Σ Einzelveränderungen = gedruckte Veränderungssumme. Ergebnis 2025: alle 9 Zeilen exakt. Einträge gestrichen.
- 2020 [1] (1 Eintrag): Quellbefund. HH2020_HP S. 103, Ergebnis 2018: Gesamtplan 42,00 EUR höher als Σ Budgets, Gesamtplan in sich stimmig, Σ Produkte = Budgets. Eintrag als dauerhafter Quellbefund ohne Frist (wie die übrigen Quellbefunde).
- Atlas (2 Einträge, T11): Satzzähler in `tests/atlas_konsistenz.js` zählte Initialen („J. J. Quantz“) und „5. Kap.“ als Satzende. Zähler korrigiert (Initialen, „Kap.“, Ordnungszahl vor Kap./Buch/Nachtrag …); t-05 jetzt 4, a-06-1 jetzt 3 Sätze. Grenze (6 Sätze) unverändert. Einträge gestrichen.
- Nebenbei: drei eigene Einträge (2023 [1], 2024 [1] ×2) hatten ein „;“ in der Begründung, wodurch „bis“ verrutschte. Korrigiert; `pruefen.py` meldet solche Zeilen (falsche Spaltenzahl oder ungültige Frist) künftig rot.
