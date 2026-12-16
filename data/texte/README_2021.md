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
