# Verwaltungstexte Haushaltsplan 2021 – `texte_2021.jsonl`

Stand 16.12.2026. Schema und Feldauslegung einheitlich für 2020–2027 (Vorgabe P, `/mnt/project-files/texte/SCHEMA_EINHEITLICH.md`, Referenz PR #229): eine Zeile je Textabschnitt,
Felder `jahr, dokument, quelle_pdf, seite, ebene, th, budget, amt, produkt_nr, produkt_name, abschnitt, ueberschrift, text`.
Text wörtlich (Zeilenumbrüche wie Extrakt), keine Zusammenfassung. Zuordnungen wie im Original 2021, keine Überleitung.

## Kernaussage

1.060 Textabschnitte: Vorbericht vollständig (76 Abschnitte, S. 21–74), alle 10 Budget-Deckblätter (17 Seiten)
und die Produkttexte aller **135 Produkte** des Plans (967 Abschnitte). Lücke: Produkttexte stammen aus dem **Entwurf**,
weil der beschlossene Plan 2021 sie nicht enthält (siehe unten).

## Quellen

| Teil | dokument | quelle_pdf | Seiten | Hinweis |
|---|---|---|---|---|
| Vorbericht | Plan | `2021_Beschluss_HH-Plan_Teil-I.pdf` (raw/pdf) | 21–74 | beschlossene Fassung (Kreistag, kvonr 3179) |
| Budget-Deckblätter (ebene Teilhaushalt) | Plan | dto. | 259–299 (17 S.) | Produktgruppen, Produkte, Budgeteinheiten je Budget 1–10 |
| Produkte | Entwurf | `2021_Entwurf_HH-Plan_Textfassung.txt` (raw/text, kein PDF im Repo) | 158–606 | Beschluss Teil I S. 4: „Produkthaushalte und Produktbeschreibungen sind im Haushaltsplanentwurf enthalten“; Änderungen zum Entwurf betreffen nur Produktsachkonten (Anl. 2 zur Beschlussvorlage) |

`seite`: Beim Beschluss-PDF ist PDF-Seite = gedruckte Seitenzahl. Bei der Entwurfs-Textfassung (kein PDF vorhanden) ist `seite` die gedruckte Seitenzahl des Entwurfs, wie sie in der Textfassung steht. In der Entwurfs-Textfassung sind die Seiten durchgehend 1–609 nummeriert
(Seitenzahl steht am Seitenende); S. 397 ist im Text nicht erkannt und mit S. 398 verschmolzen (dort keine Produkttexte).
Für 2021 gibt es keinen Nachtrag (lt. Vorbericht). Vorbericht 2021 war in `data/vorbericht_abschnitte.jsonl` nicht enthalten.

## Feldbelegung 2021

- `ebene`: `Vorbericht` (S. 21–74), `Teilhaushalt` (Budget-Einleitungsseiten S. 259 ff.), `Produkt`.
- `th` = „01“ … „10“ (Produkte und Teilhaushalt-Seiten), im Vorbericht `null`.
- `budget` = Kennziffer: „04“ bei Produkten und Teilhaushalt-Seiten; im Vorbericht „04“ unter „Teilbudget 04 – …“,
  „06-1“ usw. unter Amtsüberschriften, „99-1“/„99-8“ unter Querbudgets.
- `amt` = Bezeichnung ohne Kennziffer, nur im Vorbericht, wo er nach Teilbudgets/Ämtern gliedert („Sozialamt“, „Personal“ bei 99-1).
  Sonst `null`: Der Produktplan 2021 nennt keine Ämter, nur Produktverantwortliche (stehen im Abschnitt `Personal`).
- `produkt_nr` 5-stellig; im Vorbericht gesetzt, wo ein Produkt eigene Überschrift hat (z. B. 12711, 24111, 54711, 24321).
- `abschnitt` Produkte: Produktverantwortung/Personaleinsatz → Personal · Produktbeschreibung → Beschreibung · Auftragsgrundlage(n) →
  Auftragsgrundlage · Rechtsbindungsgrad → Rechtsbindung · Ziele → Ziele · Erläuterungen → Erlaeuterung ·
  Grund-/Kennzahlen-Tabellen → Kennzahlen · Zielgruppe(n) → Sonstiges (Überschrift „Zielgruppe“).
- `abschnitt` Vorbericht: nach Überschrift (Personal/Stellen → Personal, Investition → Investitionen, sonst Erlaeuterung).
  Überschriften = fett gesetzte Zeilen; Tabellen im Vorbericht bleiben als Text im jeweiligen Abschnitt.

## Prüfung

- **Vollständigkeit Produkte:** 135 von 135 Produktnummern mit Produktkopf im Entwurf erfasst. 133 mit Produktbeschreibung;
  11181 und 31131 sind aufgelöste Produkte (nur Hinweis „ab … im Produkt … enthalten“, als `Sonstiges/Fortsetzung`).
- **Vollständigkeit Budgets:** 10 von 10 Budgets (Inhaltsverzeichnis: Budget 1 bis 10, S. 259–301).
- **Vollständigkeit Vorbericht:** 99,7 % der Zeichen der Seiten 21–74 in den Abschnitten (Rest: Seitenzahlen).
- **Stichprobe Seitenbelege:** 8 zufällige Zeilen (Seed 2021) gegen Seitentext geprüft, 8/8 gefunden.

## Bekannte Schwächen / Lücken

- Überschriftenerkennung im Vorbericht über Fettdruck: einzelne Tabellenzeilen erscheinen als eigene Kleinabschnitte
  (z. B. S. 39 Entgeltgruppen „E 9c“); Abschnitt „Werterhaltung“ S. 41 trägt noch budget 99-1 / amt „Personal“
  (Querbudget-Überschrift Werterhaltung nicht als solche erkannt).
- Nicht erfasst: Budgetierungsrichtlinie (S. 11–16), Anlagen 1–4 zum Vorbericht (Maßnahmenlisten), Stellenplan, Teil II Beteiligungen.
- Textfassung Entwurf: Spalten teils zusammengezogen (Kennzahlen-Tabellen als Fließtext).

Skript: `data/texte/build_texte_2021.py` – `python3 -I data/texte/build_texte_2021.py` aus dem Repo-Root erzeugt die jsonl byte-gleich neu.

## Tabellen und Abbildungen (Folgeauftrag 16.12.2026)

Zusätzlich 260 Zeilen mit `abschnitt` = `Tabelle` (254) bzw. `Abbildung` (6). Die bisherigen Textzeilen bleiben unverändert,
Tabellen im Vorbericht stehen also weiterhin auch als Fließtext im jeweiligen Abschnitt. Gesamt jetzt 1.320 Zeilen.

| Bereich | Zeilen | Verfahren |
|---|---|---|
| Vorbericht S. 21–74, Tabellen auf Textebene | 78 | `pdftotext -layout`, Tabellenblöcke = Zeilen mit ≥ 2 Spaltenabständen und Zahlen; Spalten aus gemeinsamen Leerspalten der Datenzeilen; `ueberschrift` = Zeile über der Tabelle; budget/amt/produkt vom umgebenden Vorbericht-Abschnitt |
| Anlagen 1–4 zum Vorbericht S. 75–106 (Erhaltungsaufwand, Investitionsprogramm, bewegliches Anlagevermögen, Zuschüsse an Vereine) | 32 | je Seite eine Tabelle, Fortsetzungszeilen der Bemerkungsspalte angehängt |
| Kennzahlen-/Grundzahlentabellen der Produkte (Entwurf) | 144 | aus den `Kennzahlen`-Zeilen: Bezeichnung, Einheit, Werte je Jahr |
| Bild-Tabellen (S. 64 Bevölkerung 0–21 J., S. 65 Erziehungsberatung, S. 67 UMA-Kennzahlen) | 3 | vom Seitenrender (200 dpi) abgeschrieben |
| Grafiken (S. 25 Kreisdiagramm Erträge, S. 37 Abb. 3 und 4, S. 38 Abb. 5, S. 61 Rückgriff UVG, S. 72 Abfallmengen) | 6 | Titel, Legende, im Diagramm beschriftete Werte; S. 72 hat keine Datenbeschriftung → Werte geschätzt, `ueberschrift` mit „[aus Grafik abgelesen]“ |

Ausgelassen: reine Haushaltszahlentabellen (Gesamt-/Teilergebnis- und Finanzpläne, S. 107–112, 260 ff., Teilpläne im Entwurf), Stellenplan.

Kopfzeilen und Spalten (Nachbesserung 16.12.): Jede Tabelle hat genau **eine** Kopfzeile, jede Zelle höchstens **einen** Betrag.
Vorbericht: Spalten über Wortpositionen. Betragsspalten = rechte Enden der Zeile mit den meisten Beträgen, Beträge werden der Reihe nach
zugeordnet (auch bei Einzelleerzeichen getrennt; „10,95 %“ und „+ 0,50“ bleiben ein Betrag). Textspalten = Häufungen der Textanfänge.
Mehrzeilige Köpfe werden zu einer Zeile zusammengeführt. Spalten ohne Daten entfallen, nie gemeinsam belegte Nachbarspalten werden zusammengelegt.
Anlagen 1–4: fester Kopf je Anlage (aus dem gedruckten Kopf übernommen), Zeilen werden als Bezeichnung | Beträge | Text zerlegt
(Anlage 3 zusätzlich Produkt und Sachkonto, Anlage 4 SK), Fortsetzungszeilen an die Textspalte angehängt.
Restschwächen: S. 24 Eigenkapital und Bilanzkennzahlen stehen in einem Block mit zwei Rastern (leere Zwischenspalten). In einzelnen Vorbericht-Tabellen mit sehr gedrängtem Kopf (z. B. S. 25 „Aufwendungen 2020/2021“) stehen
Jahreszahlen noch in der Nachbarspalte. Mehrzeilige Bezeichnungen (Anlage 2, Tiefbau) stehen teils als eigene Zeile über
der Zeile mit den Beträgen. Abbildung 1, 2 und 6 (S. 34, 36, 39) sind Vektortabellen und als `Tabelle` erfasst.
Nicht angesehen: Kreisdiagramm Aufwendungen S. 26 (Werte stehen in der Tabelle „Aufwendungen“ S. 25).
Stichprobe: Tabellen S. 24 (Eigenkapital), S. 25 (Aufwendungen), S. 75 (Anlage 1), S. 103 (Anlage 3) gegen Seitenbild geprüft, Werte stimmen.
Das Skript braucht `pdftotext` (poppler-utils).

## Bekannte Quellfehler der Entwurfs-Textfassung (Kennzahlentabellen)

Für den Entwurf 2021 liegt kein PDF im Repo, nur die Textfassung `2021_Entwurf_HH-Plan_Textfassung.txt`. Gegenprüfen am Original ist deshalb nicht möglich.
Die folgenden Fehler stammen aus der Textfassung. Sie sind 1:1 übernommen, außer wo „bereinigt“ steht.

| Seite | Produkt | Befund | Behandlung |
|---|---|---|---|
| 335 u. a. | div. | doppeltes Minus („--431.500,00“) | bereinigt zu „-431.500,00“ |
| 319 | 21913 | Einheit und erster Wert verklebt („€0 0 -93.900,00 …“), dadurch alle Werte um eine Spalte verschoben | bereinigt: „€“, Ergebnis 2019 = 0, Plan 2020 = 0, Plan 2021–2024 = -93.900,00 (ebenso je Schüler / je qm) |
| 267 | 21614 | Plan 2020 „-92.200,000000“ (auch „-362,990000“, „-19,190000“), Spalten Plan 2021–2024 leer. Vermutlich sind Plan 2020 und vier Nullwerte zusammengeklebt, das ist aber nicht sicher. | unverändert übernommen |
| 313, 316, 322 | 21911, 21912, 22111 | Ergebnis 2019 der Bewirtschaftungskosten (und je qm, S. 313/316) **positiv**, alle übrigen Werte negativ. Vermutlich ein Vorzeichenfehler im Original. | unverändert übernommen |

Bei Auswertungen der Bewirtschaftungskosten 2019 diese Zeilen ausschließen oder das Vorzeichen per Betrag (|x|) angleichen.
