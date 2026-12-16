# Verwaltungstexte Haushaltsplan 2022 – `texte_2022.jsonl`

Stand 16.12.2026 · 124 Textabschnitte · Schema identisch zu den übrigen Jahren (siehe Auftrag Koordinator).

## Quellen
| dokument | quelle_pdf | erfasste Seiten (PDF-Seite = gedruckte Seite) |
|---|---|---|
| Plan | `raw/pdf/2022_Beschluss_HH-Plan.pdf` (306 S.) | 5 (Landkreis im Überblick), 11–15 (Budgetierungsrichtlinie), 17 (Budgetübersicht Amt→Produkte), 21–76 (Vorbericht), 261–301 (Einleitungsseiten Budget 1–10) |
| Nachtrag | `raw/pdf/2022_NT1_HH-Plan_Lesefassung.pdf` (10 S.) | 5–7 (Vorbericht zum 1. Nachtrag) |

Text mit `pdfplumber` (0.11) seitenweise gelesen, wörtlich übernommen (inkl. Tabellenzeilen im Fließtext, Silbentrennung wie im PDF). Entfernt wurden nur Seitenzahlen und die Druck-Steuerzeilen der Formularseiten (`mov`, `trm…`, `<DOKMAPKEY>`).

## Zuordnung (wie im Original 2022, keine Überleitung)
- Ein Abschnitt endet an jeder Überschrift **und an jedem Seitenwechsel** → `seite` ist immer die exakte Belegseite; lange Abschnitte stehen als mehrere Zeilen mit gleicher `ueberschrift`.
- `ebene=Teilhaushalt`: „Teilbudget NN – …“ im Vorbericht bzw. „Budget N …“-Einleitungsseiten (S. 261 ff.); `th` = zweistellige Nummer (2022 heißen die Teilhaushalte „Budget 1–10“).
- `ebene=Budget`: Amtsbudgets `NN-N` (z. B. `06-3`), `amt` = Bezeichnung laut Überschrift; Querbudgets `99-1 Personal`, `99-8 IT Miete und Wartung` und das unnummerierte Querbudget „Unterhaltung der Grundstücke … Kreisstraßen“ (`budget="Werterhaltung"`, Name aus der Tabellenzeile S. 41).
- `ebene=Produkt`: nur wo der Vorbericht eine Produktüberschrift hat (16 Produkte). Produkte, die der Vorbericht **gemeinsam** erläutert (Überschriften direkt untereinander), stehen als kommagetrennte Liste in `produkt_nr`: gemeinsam sind `36231,36251,36311` (S. 63–64) und `36321,36331,36341,36343` (S. 65–68).
- TH 03 hat im Vorbericht keine „Teilbudget“-Zeile, sondern die Zwischenüberschrift „Sicherheit und Ordnung“ (S. 43). TH 04, 05, 07, 10 haben keine Amtsbudgets `NN-N` → `budget`/`amt` = null; das Produkt ÖPNV 54711 steht 2022 im Budget 06-3 (Stabsstelle Soziale Steuerung).
- `abschnitt`: `Erlaeuterung` (Vorbericht/Budget/Produkt), `Personal` (Querbudget 99-1 einschl. Stellenplan-Erläuterung), `Beschreibung` (Budget-Einleitungsseiten: Produktgruppen, Budgeteinheiten), `Sonstiges` (Überblick, Budgetierungsrichtlinie, Budgetübersicht). Zwischenüberschriften im Fließtext (z. B. „Stellenentwicklung“, „Entwicklung der Verschuldung“) werden heuristisch erkannt und als eigene `ueberschrift` geführt.

## Prüfung
- **Vollständigkeit Zeichen:** Erfasste Seiten Plan 122.258 von 122.300 Zeichen (ohne Leerraum) = 99,97 %; einzige Abweichung S. 35: Überschrift „Erläuterungen zu den Budgets – Ergebnishaushalt“ ohne eigenen Text (bewusst nicht als leerer Abschnitt geführt). Nachtrag S. 5–7: 100 %.
- **Vollständigkeit Struktur:** alle 10 Teilhaushalte (Vorbericht + Einleitungsseite), alle 19 Amtsbudgets/Querbudgets mit Überschrift im Vorbericht, alle 16 Produktüberschriften des Vorberichts erfasst. Die Produktübersicht (S. 109–110) nennt 135 Produkte; nur diese 16 haben 2022 eigene Vorberichtstexte – Einzelproduktbeschreibungen (Ziele, Kennzahlen je Produkt) enthält der Plan 2022 **nicht** (Teilhaushalte S. 261–303 = Produktliste + Teilergebnis-/Teilfinanzplan).
- **Seitenbelege:** automatisch – Anfang (40 Zeichen) jedes Abschnitts liegt auf der angegebenen Seite: 124/124. Stichprobe manuell (S. 25, 59, 63, 74, 273) gegen Seitentext: korrekt.

## Lücken (bewusst nicht erfasst)
- Stellenplan S. 117–260 (nur Tabellen, keine Erläuterungstexte), Anlagen 1–4 zum Vorbericht S. 77–107 (Tabellen mit Stichwort-Erläuterungen je Maßnahme), Haushaltssatzung S. 9–10 und NT S. 3–4, Teil II (Wirtschaftspläne/JA 2020 Eigenbetriebe), Beschlussvorlagen und Abwägung Kreisumlage (`2022_Beschluss_Anl3*`).
- Extraktionsskript nicht eingecheckt (Auftrag: nur diese zwei Dateien); Verfahren oben beschrieben, bei Bedarf als `scripts/`-PR nachreichbar.
