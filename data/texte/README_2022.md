# Verwaltungstexte Haushaltsplan 2022 – `texte_2022.jsonl`

Stand 16.12.2026 · 239 Zeilen: 124 Textabschnitte, 102 Tabellen, 13 Abbildungen · Schema identisch zu den übrigen Jahren (siehe Auftrag Koordinator).

## Quellen
| dokument | quelle_pdf | erfasste Seiten (PDF-Seite = gedruckte Seite) |
|---|---|---|
| Plan | `raw/pdf/2022_Beschluss_HH-Plan.pdf` (306 S.) | 5 (Landkreis im Überblick), 11–15 (Budgetierungsrichtlinie), 17 (Budgetübersicht Amt→Produkte), 21–76 (Vorbericht), 261–301 (Einleitungsseiten Budget 1–10) |
| Nachtrag | `raw/pdf/2022_NT1_HH-Plan_Lesefassung.pdf` (10 S.) | 5–7 (Vorbericht zum 1. Nachtrag) |

Text mit `pdfplumber` (0.11) seitenweise gelesen, wörtlich übernommen (inkl. Tabellenzeilen im Fließtext, Silbentrennung wie im PDF). Entfernt wurden nur Seitenzahlen und die Druck-Steuerzeilen der Formularseiten (`mov`, `trm…`, `<DOKMAPKEY>`).

## Zuordnung (einheitliches Schema `SCHEMA_EINHEITLICH.md`, Zuordnung wie im Original 2022)
- Erzeugung: `python3 -I data/texte/build_texte_2022.py` (aus dem Repo-Root, byte-gleich reproduzierbar). `quelle_pdf` = Dateiname in `raw/pdf/`.
- Ein Abschnitt endet an jeder Überschrift **und an jedem Seitenwechsel** → `seite` ist immer die exakte Belegseite; lange Abschnitte stehen als mehrere Zeilen mit gleicher `ueberschrift`.
- `ebene` = Fundort: alle Abschnitte des Vorberichts (auch Teilbudget-, Amtsbudget- und Produktabschnitte) = `Vorbericht`; Einleitungsseiten „Budget 1–10“ (S. 261–301) = `Teilhaushalt`. Ebene `Produkt` kommt 2022 nicht vor (keine Produktblätter).
- `th` = `01`–`10`; 2022 heißen die Teilhaushalte „Budget 1–10“, deshalb ist `budget` = `th`, wo es kein Amtsbudget gibt (z. B. TH 04, 05, 07, 10).
- `budget` = Amtsbudget `NN-N` (z. B. `06-3`) bzw. Querbudget `99-1`, `99-8` (dort `th` = null). `amt` = Bezeichnung aus der Überschrift; bei Teilbudget-Abschnitten `null`, weil die Überschrift dort den Teilhaushalt benennt, nicht ein Amt.
- Querbudget „Unterhaltung der Grundstücke und baulichen Anlagen sowie Kreisstraßen“ (S. 41) hat 2022 keine Kennziffer → `budget` = null, `amt` = `Werterhaltung` (Bezeichnung der Tabellenzeile).
- TH 03 hat im Vorbericht keine „Teilbudget“-Zeile, sondern die Zwischenüberschrift „Sicherheit und Ordnung“ (S. 43). Das Produkt ÖPNV 54711 steht 2022 im Budget 06-3 (Stabsstelle Soziale Steuerung).
- Produkte, die der Vorbericht **gemeinsam** erläutert (Überschriften direkt untereinander), stehen mit `; ` getrennt in `produkt_nr`/`produkt_name`: `36231; 36251; 36311` (S. 63–64) und `36321; 36331; 36341; 36343` (S. 65–68).
- `abschnitt`: `Erlaeuterung` (Vorbericht), `Personal` (Querbudget 99-1 einschl. Stellenplan-Erläuterung), `Beschreibung` (Budget-Einleitungsseiten: Produktgruppen, Budgeteinheiten), `Sonstiges` (Überblick, Budgetierungsrichtlinie, Budgetübersicht). Zwischenüberschriften im Fließtext (z. B. „Stellenentwicklung“) werden heuristisch erkannt und als eigene `ueberschrift` geführt.

## Prüfung
- **Vollständigkeit Zeichen:** Erfasste Seiten Plan 122.258 von 122.300 Zeichen (ohne Leerraum) = 99,97 %; einzige Abweichung S. 35: Überschrift „Erläuterungen zu den Budgets – Ergebnishaushalt“ ohne eigenen Text (bewusst nicht als leerer Abschnitt geführt). Nachtrag S. 5–7: 100 %.
- **Vollständigkeit Struktur:** alle 10 Teilhaushalte (Vorbericht + Einleitungsseite), alle 19 Amtsbudgets/Querbudgets mit Überschrift im Vorbericht, alle 16 Produktüberschriften des Vorberichts erfasst. Die Produktübersicht (S. 109–110) nennt 135 Produkte; nur diese 16 haben 2022 eigene Vorberichtstexte – Einzelproduktbeschreibungen (Ziele, Kennzahlen je Produkt) enthält der Plan 2022 **nicht** (Teilhaushalte S. 261–303 = Produktliste + Teilergebnis-/Teilfinanzplan).
- **Seitenbelege:** automatisch – Anfang (40 Zeichen) jedes Abschnitts liegt auf der angegebenen Seite: 124/124. Stichprobe manuell (S. 25, 59, 63, 74, 273) gegen Seitentext: korrekt.


## Tabellen und Abbildungen (Ergänzung 16.12.2026, Folgeauftrag Koordinator)
- `abschnitt="Tabelle"` (102): alle linierten Tabellen (`pdfplumber.find_tables`, ≥ 2 Zeilen × 2 Spalten) im Vorbericht S. 24–73 (71), in den Anlagen zum Vorbericht S. 77–107 (31: Anlage 1 Erhaltungsaufwand 20, Anlage 2 Investitionsprogramm 6, Anlage 3 bewegliches Anlagevermögen 4, Anlage 4 Zuweisungen/Zuschüsse 1) und im Nachtrags-Vorbericht S. 6 (2). `text` = Markdown, erste Zeile = Kopf, alle Zellen wörtlich (Zeilenumbrüche in Zellen → Leerzeichen).
  - `ueberschrift`: „Abbildung n …“ bei Tabellen, die der Plan selbst als Abbildung beschriftet (S. 35, 37, 38); „Budgettabelle NN-N …“ bei den Ergebnis-Tabellen je Budget/Produkt; sonst die Zeile über der Tabelle (z. B. „Entwicklung der Verschuldung“), ersatzweise „Tabelle S. n“. Anlagen: Name der Anlage.
  - Zuordnung `th/budget/amt/produkt_*`: Budget- bzw. Produktkennung aus den ersten Tabellenzeilen, sonst der Textabschnitt, der den Text direkt über der Tabelle enthält. Anlagen: ohne Zuordnung (`null`), Produkt-/Sachkonto steht in der Tabelle.
  - Alle Tabellen S. 21–102 und Nachtrag S. 6 zeilengenau (seit PR #243 auch Vorbericht, vorher fasste `find_tables` dort z. B. Erträge/Aufwendungen/Zuschuss in eine Zelle): Zeilen werden aus den Wortpositionen neu gebildet (Spalten = Zellgrenzen der Tabelle). Jede Druckzeile mit Beträgen ist eine Tabellenzeile; umbrochene Bezeichnungen werden der nächstgelegenen Betragszeile zugeschlagen (bzw. bei Trennstrich am Zeilenende der folgenden). Erhaltungsaufwand Tiefbau (S. 95–96): ein Projekt = eine Zeile (Beträge stehen dort unten im Projektblock). An Beträge geklebte Bemerkungen werden abgetrennt (z. B. „0,02021-2023:“, „0,02. BA …“). Prüfung: keine Zelle enthält mehr als einen Betrag (Ausnahme: Schreibweise „x / y“ im Original S. 67); alle 3.906 Tabellenbeträge stehen auf der Belegseite; 62 von 70 „gesamt“-Zeilen in Anlage 1 Hochbau sind exakt die Summe der Zeilen direkt darüber, die übrigen 8 schließen Zeilen der Vorseite ein oder haben im Original leere Betragszellen (geprüft S. 86, 92). Rest-Unschärfe: eine über zwei Zeilen umbrochene Maßnahmenbeschreibung in Anlage 2 Tiefbau kann mit ihrem zweiten Teil in der Folgezeile stehen (z. B. S. 100 „… (BM / des WAZV Saalkreis )“). Anlage 3 (S. 103–106) hat keine Linien → Seitentext zeilenweise.
  - Die Budget-Ergebnistabellen (Erträge/Aufwendungen/Zuschuss) stehen 2022 nicht in der DB und wurden deshalb aufgenommen. Teilergebnis-/Teilfinanzpläne S. 262–303 und Gesamtpläne S. 111–116 bleiben ausgelassen.
- `abschnitt="Abbildung"` (13): alle Grafiken des Vorberichts per Seitenrender gesichtet (S. 25, 26, 27, 34 ×2, 38 ×2, 46, 51 ×2, 61 ×2, 72). `text` = Titel, Achsen/Legende, Werte. Werte aus Datenbeschriftung übernommen (S. 38, 61) bzw. Verweis auf die gleichwertige Tabelle derselben Seite; geschätzte Werte nur S. 25 (Punkt EöB), S. 51 (BuT-Linien) und S. 72 (Abfallmengen 2014–2020), dort `ueberschrift` mit „[aus Grafik abgelesen]“.
- Die Tabellenzeilen stehen weiterhin auch im Fließtext der `Erlaeuterung`-Abschnitte (wörtlicher Seitentext); Auswertungen sollten Tabellen über `abschnitt="Tabelle"` lesen.
- Laufzeit Skript ca. 35 s; Ausgabe byte-gleich reproduzierbar (zweimal erzeugt, gleicher md5).

## Lücken (bewusst nicht erfasst)
- Stellenplan S. 117–260 (Stellentabellen je Produkt, keine Erläuterungstexte; Stellenplan gehört zu T4), Haushaltssatzung S. 9–10 und NT S. 3–4, Teil II (Wirtschaftspläne/JA 2020 Eigenbetriebe), Beschlussvorlagen und Abwägung Kreisumlage (`2022_Beschluss_Anl3*`).
