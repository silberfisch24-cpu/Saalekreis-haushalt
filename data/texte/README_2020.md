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

## Umfang (1.192 Zeilen: 998 Textabschnitte + 194 Tabellen/Abbildungen)
| dokument | ebene | Zeilen | Inhalt |
|---|---|---|---|
| Plan | Vorbericht | 91 | Überblick, Satzung, Budgetierungsrichtlinie, Abkürzungen (abschnitt `Sonstiges`), Vorbericht I–IV mit Teilbudgets 1–9 und darin genannten Produkten (`th`/`budget`/`produkt_nr` gesetzt) |
| Plan | Teilhaushalt | 17 | Budget-Einleitungsseiten 1–10 (Produktgruppen und Produkte je Budget, Budgeteinheiten) |
| Plan | Produkt | 878 | 133 Produkte: Produktverantwortung/Personaleinsatz (`Personal`), Produktbeschreibung, Auftragsgrundlage, Rechtsbindungsgrad, Zielgruppe (`Sonstiges`), Ziele, Erläuterungen; Kennzahlen als 48 Tabellen (siehe unten) |
| Nachtrag | Vorbericht | 43 | Vorbericht zum 1. NT mit Teilbudgets 1–10 und Unterbudgets (z. B. „02-1 Personalamt“ → `budget` `02-1`, `amt` `Personalamt`) |
| Nachtrag | Teilhaushalt | 17 | Budget-Einleitungsseiten 1–10 |

Feldauslegung nach `SCHEMA_EINHEITLICH` (Referenz PR #229): `ebene` = Fundort, `th` und `budget` nur Kennziffer (`04`, im NT `06-4`, `99-1`),
`amt` nur Bezeichnung. `amt` ist im Plan 2020 immer `null`, weil der Plan 2020 keine Ämter ausweist (Produkte hängen direkt am Budget);
nur der Nachtrags-Vorbericht nennt Unterbudgets mit Bezeichnung. Drei dort umbrochene Bezeichnungen sind im Skript vervollständigt
(„Stabstelle Soziale Steuerung“, „Grundsicherung für Arbeitsuchende“, „IT Miete & Wartung“). `ueberschrift` = gedruckte Abschnittsüberschrift.
Mehrseitige Abschnitte: eine Zeile je Seite, Folgeseiten mit Zusatz „(Forts.)“.

## Tabellen und Abbildungen (Folgeauftrag 16.12.2026, abschnitt `Tabelle` / `Abbildung`)
| Fundort | Zeilen | Verfahren |
|---|---|---|
| Plan Teil I + Vorbericht (PDF S. 4–66) | 42 Tabellen | pdfplumber-Tabellenerkennung → Markdown (Kopf + alle Zeilen wörtlich); `ueberschrift` = Textzeile über der Tabelle; th/budget/produkt aus dem Textabschnitt der Seite |
| Plan Anlagen 1–4 zum Vorbericht (S. 67–97, Querformat) | 31 Tabellen | Markdown über Spaltenpositionen (siehe unten); S. 98 enthält nur die Seitenzahl |
| NT Vorbericht (S. 9–27) | 24 Tabellen | wie Vorbericht Plan |
| NT Anlagen zum Vorbericht (S. 29–63, Querformat) | 35 Tabellen | wie Anlagen Plan |
| Bildtabellen (Plan S. 61 UMA-Kennzahlen, NT S. 22 Kennzahlen HzE und Inobhutnahmen) | 3 Tabellen | Seitenrender gesichtet und abgeschrieben, Kennzeichnung „[aus Grafik abgelesen]“ |
| Grafiken (Plan S. 6, 22, 23, 30, 41, 57–60, 64) | 11 Abbildungen | Seitenrender gesichtet: Titel, Beschriftung, Werte. S. 30 Werte aus der Datentabelle der Grafik (exakt); S. 22 und S. 64 Werte abgelesen (Näherung, gekennzeichnet); übrige Diagramme stellen eine Tabelle derselben Seite dar (Verweis) |

| Kennzahlen der Produktblätter (47 Seiten) | 48 Tabellen | `ebene` Produkt, `abschnitt` Tabelle. Spalten über die rechtsbündige x-Position der Werte, Kopf aus „Ergebnis/Plan“ + Jahr. Prüfung: alle Dezimalwerte jeder Seite identisch mit dem Seitentext. Die bisherigen Textzeilen `Kennzahlen` entfallen (keine Doppelerfassung). |

**Ein Betrag je Zelle** (Vorgabe Koordinator): Mehrzeilige Zellen werden auf eigene Zeilen mit eigener Bezeichnung verteilt, verwaiste
Einzelwerte (separat erkannte Spalte „Veränderung“) in ihre Zeilen einsortiert, versetzte Leerspalten zusammengelegt.

**Anlagen und unklare Vorbericht-Tabellen über Spaltenpositionen** (Hinweis P zu #244): Querformatseiten werden mit pdfplumber
spiegelverkehrt gelesen, daher Grundlage `pdftotext -layout`. Je Zeile werden die Beträge über ihre Zeichenposition den Zahlenspalten
zugeordnet (Spaltenmitten aus den vollständig besetzten Zeilen, monotone Zuordnung mit minimalem Abstand; „VE“-Beträge behalten ihr
Kennzeichen). Textspalten links (Objekt, Produkt, Sachkonto) und rechts (Maßnahmen/Bemerkung) über Startpositionen; umbrochene Texte gehen
links an die folgende, rechts an die nächstgelegene Betragszeile; Gliederungszeilen (z. B. „VG Vorschloss - 02“) bleiben eigene Zeilen.
Folgeseiten ohne Kopf übernehmen den Kopf der Vorseite bei gleicher Spaltenzahl. Gegenprobe je Seite: jeder Betrag des Seitentexts steht
genau einmal in der Tabelle; sonst bleibt der Spaltentext.

Kopfzeile: Jahreszeilen plus angrenzende Kopfwort-Zeilen (Plan/Nachtrag/Finanzplan/Sach-konto …). Fortsetzungsseiten ohne Kopf
übernehmen den Kopf der Anlage (Zahlenspalten und Maßnahmen/Bemerkung), auch wenn die Zahl der Textspalten abweicht. Text unter der
letzten Betragszeile (Legende, z. B. Plan S. 7 „EG Einheitsgemeinde … Fläche in qkm zum 31.12.2018“) steht in eigenen Zeilen.

**Als Codeblock (Spaltentext wie gedruckt) verbleiben 7 Tabellen**, bei denen die Gegenprobe scheitert (Beträge außerhalb der
Spaltenraster, mehrzeilige Kopf-/Gliederungsblöcke):
- Plan: S. 81 (Anlage 1 Tiefbau), S. 86 (Anlage 2 Hochbau), S. 91 (Anlage 2 Tiefbau)
- Nachtrag Vorbericht: S. 17 (Teilbudget 4), S. 24 (09-2 Bauamt, Werterhaltung)
- Nachtrag Anlagen: S. 30 (Anlage 1 Hochbau), S. 48 (Anlage 1 Tiefbau)

Prüfzählung: 0 Markdown-Zellen mit mehr als einem Betrag außerhalb von Fließtext. Zellen in Maßnahmen-/Bemerkungsspalten enthalten
teils Beträge im Wortlaut (z. B. „Fettabscheider (15,0 T€) zzgl. Lüftung (20,0 T€)“); das ist gedruckter Text, keine Spaltenwerte.
Ausgelassen: Ergebnis-/Finanzplan, Teilergebnis- und Teilfinanzpläne (stehen in der DB), Stellenplan Teil II.
Seit P-Hinweis zu #225: `th` bei Querbudgets (99-x) ist `null`, `budget` bleibt `99-x`.

## Prüfung
- **Vollständigkeit Produkte:** Budgetseiten nennen 133 Produktnummern, Produkttexte liegen für alle 133 vor (keine Lücke, kein Überhang).
  132 Produkte haben eine Produktbeschreibung. 31131 (Eingliederungshilfe, ab 2020 im Produkt 31411) hat nur die Kopfseite.
- **Budgets:** 10 von 10 (Plan und Nachtrag).
- **Seitenbelege (Stichprobe):** 20 zufällige Zeilen (Seed 2020) gegen die unabhängige Textfassung `raw/text/2020_HH-Plan_Textfassung.txt`
  bzw. `…NT1…`: 20/20 gefunden. Erweiterte Stichprobe 100 Zeilen: 97/100 (Abweichungen nur durch Silbentrennung und Tabellenumbruch).
  Händisch geprüft: Produkt 01-11111 auf PDF S. 253, Vorbericht „Teilbudget 7 – Jugend“ ab PDF S. 53.

## Lücken (bewusst nicht erfasst)
- Zahlenseiten (Teilergebnis-/Teilfinanzpläne, 263 Seiten).
- Erläuterungen im Stellenplan (Teil II S. 10–151) – keine Budgettexte.
- Teil III (Wirtschaftspläne, `2020_Beschluss_HH-Plan_Teil-3-WP.pdf`), Beschlussvorlage und Anlagen 1–5 zum Beschluss (u. a. Abwägung Kreisumlage).
- Bekannte Unschärfen: Produkttexte setzen bei Spiegelstrichen kein Leerzeichen („-Leitung“ statt „- Leitung“) wie pdfplumber es liest;
  im Vorbericht ist auf S. 49 eine Tabellenzeile („31161 - Grundsicherung im Alter/“) als Überschrift erkannt; im NT-Vorbericht S. 13
  ist „99-8 IT Miete & Wartung keine Ergebnisse,“ als Unterbudget-Überschrift erkannt.

## Verfahren
`python3 -I data/texte/build_texte_2020.py` (aus dem Repo-Root, ca. 2 Minuten) erzeugt `texte_2020.jsonl` byte-gleich neu (zweimal geprüft). Benötigt pdfplumber und `pdftotext` (poppler-utils).
Seitenweise Extraktion mit pdfplumber; Abschnittsgrenzen an den gedruckten Überschriften (Produktseiten: feste Feldüberschriften;
Vorbericht: römische Gliederung, „Teilbudget N –“, „Produkt NNNNN –“; Nachtrag zusätzlich „TT-n Name“). Kopfzeilen (Druckvorlagenpfad,
„Teilergebnisplan“, Seitenzahl) entfernt.
