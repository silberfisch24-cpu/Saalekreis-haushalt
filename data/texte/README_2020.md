# Verwaltungstexte Haushaltsplan 2020 – `texte_2020.jsonl`

Stand 16.12.2026. Gemeinsames Schema aller Jahresdateien `texte_JAHR.jsonl` (2020–2027), eine Zeile je Textabschnitt und Seite.
Texte **wörtlich** aus dem PDF (pdfplumber, seitenweise), keine Zusammenfassung, Zuordnung wie im Original 2020 (keine Überleitung).

## Quellen
| dokument | quelle_pdf | Seiten | erfasst |
|---|---|---|---|
| Plan | `raw/pdf/2020_Beschluss_HH-Plan.pdf` (696 S.) | Teil I S. 4–66, Teil II ab S. 250 | Teil I vor dem Vorbericht, Vorbericht, Budgetseiten, Produkttexte |
| Nachtrag | `raw/pdf/2020_NT1_Haushaltsplan.pdf` (119 S.) | S. 9–27, 69–118 | Vorbericht 1. Nachtrag, Budgetseiten |

**`seite` = PDF-Seite** (1-basiert). In Teil I ist das gleich der gedruckten Seite. In Teil II gilt: gedruckte Seite = PDF-Seite − 98
(Beispiel: Produkt 01-11111, PDF S. 253 = gedruckt S. 155).

## Umfang (1.046 Zeilen, rund 468.000 Zeichen)
| dokument | ebene | Zeilen | Inhalt |
|---|---|---|---|
| Plan | Vorbericht | 91 | Überblick, Satzung, Budgetierungsrichtlinie, Abkürzungen (abschnitt `Sonstiges`), Vorbericht I–IV mit Teilbudgets 1–9 und darin genannten Produkten (`th`/`budget`/`produkt_nr` gesetzt) |
| Plan | Teilhaushalt | 17 | Budget-Einleitungsseiten 1–10 (Produktgruppen und Produkte je Budget, Budgeteinheiten) |
| Plan | Produkt | 878 | 133 Produkte: Produktverantwortung/Personaleinsatz (`Personal`), Produktbeschreibung, Auftragsgrundlage, Rechtsbindungsgrad, Zielgruppe (`Sonstiges`), Ziele, Erläuterungen, Kennzahlen-Tabellen |
| Nachtrag | Vorbericht | 43 | Vorbericht zum 1. NT mit Teilbudgets 1–10 und Unterbudgets (z. B. „02-1 Personalamt“ → `budget` `02-1`, `amt` `Personalamt`) |
| Nachtrag | Teilhaushalt | 17 | Budget-Einleitungsseiten 1–10 |

Feldauslegung nach `SCHEMA_EINHEITLICH` (Referenz PR #229): `ebene` = Fundort, `th` und `budget` nur Kennziffer (`04`, im NT `06-4`, `99-1`),
`amt` nur Bezeichnung. `amt` ist im Plan 2020 immer `null`, weil der Plan 2020 keine Ämter ausweist (Produkte hängen direkt am Budget);
nur der Nachtrags-Vorbericht nennt Unterbudgets mit Bezeichnung. Drei dort umbrochene Bezeichnungen sind im Skript vervollständigt
(„Stabstelle Soziale Steuerung“, „Grundsicherung für Arbeitsuchende“, „IT Miete & Wartung“). `ueberschrift` = gedruckte Abschnittsüberschrift.
Mehrseitige Abschnitte: eine Zeile je Seite, Folgeseiten mit Zusatz „(Forts.)“.

## Prüfung
- **Vollständigkeit Produkte:** Budgetseiten nennen 133 Produktnummern, Produkttexte liegen für alle 133 vor (keine Lücke, kein Überhang).
  132 Produkte haben eine Produktbeschreibung. 31131 (Eingliederungshilfe, ab 2020 im Produkt 31411) hat nur die Kopfseite.
- **Budgets:** 10 von 10 (Plan und Nachtrag).
- **Seitenbelege (Stichprobe):** 20 zufällige Zeilen (Seed 2020) gegen die unabhängige Textfassung `raw/text/2020_HH-Plan_Textfassung.txt`
  bzw. `…NT1…`: 20/20 gefunden. Erweiterte Stichprobe 100 Zeilen: 97/100 (Abweichungen nur durch Silbentrennung und Tabellenumbruch).
  Händisch geprüft: Produkt 01-11111 auf PDF S. 253, Vorbericht „Teilbudget 7 – Jugend“ ab PDF S. 53.

## Lücken (bewusst nicht erfasst)
- Zahlenseiten (Teilergebnis-/Teilfinanzpläne, 263 Seiten) und Anlagen zum Vorbericht (S. 67–98, Tabellen).
- Erläuterungen im Stellenplan (Teil II S. 10–151) – keine Budgettexte.
- Teil III (Wirtschaftspläne, `2020_Beschluss_HH-Plan_Teil-3-WP.pdf`), Beschlussvorlage und Anlagen 1–5 zum Beschluss (u. a. Abwägung Kreisumlage).
- Bekannte Unschärfen: Produkttexte setzen bei Spiegelstrichen kein Leerzeichen („-Leitung“ statt „- Leitung“) wie pdfplumber es liest;
  im Vorbericht ist auf S. 49 eine Tabellenzeile („31161 - Grundsicherung im Alter/“) als Überschrift erkannt; im NT-Vorbericht S. 13
  ist „99-8 IT Miete & Wartung keine Ergebnisse,“ als Unterbudget-Überschrift erkannt.

## Verfahren
`python3 -I data/texte/build_texte_2020.py` (aus dem Repo-Root, ca. 2 Minuten) erzeugt `texte_2020.jsonl` byte-gleich neu (zweimal geprüft).
Seitenweise Extraktion mit pdfplumber; Abschnittsgrenzen an den gedruckten Überschriften (Produktseiten: feste Feldüberschriften;
Vorbericht: römische Gliederung, „Teilbudget N –“, „Produkt NNNNN –“; Nachtrag zusätzlich „TT-n Name“). Kopfzeilen (Druckvorlagenpfad,
„Teilergebnisplan“, Seitenzahl) entfernt.
