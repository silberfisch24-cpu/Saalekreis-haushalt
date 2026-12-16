# Verwaltungstexte Haushaltsplan 2024 – `texte_2024.jsonl`

Stand: 16.12.2026 · Thread „Verwaltungstexte 2024 erfassen“ · Schema und Feldauslegung nach Vorgabe P
(`/mnt/project-files/texte/SCHEMA_EINHEITLICH.md`, Referenz PR #229).

## Kernaussage
Für 2024 liegt nur die **Kurzfassung (Teil I)** vor (`HH2024_KF`, `quelle_pdf` = 2024_Beschluss_HH-Plan_Kurzfassung.pdf, 318 S.,
PDF-Seite = gedruckte Seite). Daraus sind **151 Textabschnitte (rund 160.000 Zeichen)** wörtlich erfasst. Die Kurzfassung
enthält **keine Produktbeschreibungen, Ziele, Auftragsgrundlagen oder Kennzahlen-Texte je Produkt** (Teil II eines
Vollplans fehlt). Die Begründungen der Verwaltung stehen 2024 fast vollständig im Vorbericht-Kapitel
„Erläuterungen zu den Budgets – Ergebnishaushalt“ (S. 32–80), dort je Teilbudget, Unterbudget (z. B. 01-1, 06-3) und
teilweise je Produkt.

## Erfasste Teile (Vollständigkeit gegen Inhaltsverzeichnis S. 2–3)
| Teil laut Inhaltsverzeichnis | Seiten | erfasst | Ebene / Abschnitt |
|---|---|---|---|
| Allgemeine Angaben zum Landkreis | 5–8 | ja (S. 8 ohne Text) | Vorbericht / Beschreibung |
| Haushaltssatzung 2024 | 9–10 | ja | Vorbericht / Rechtsbindung |
| Budgetierungsrichtlinie | 11–14 | ja | Vorbericht / Auftragsgrundlage |
| Berechtigungsbudgets | 15–16 | ja | Vorbericht / Auftragsgrundlage |
| Abkürzungsverzeichnis | 17–18 | nein (kein Verwaltungstext) | – |
| Vorbericht I.–II. (Rückblick, Ergebnis-/Finanzplan, FAG, Kreisumlage, Investitionen, Verschuldung) | 19–31 | ja | Vorbericht |
| Erläuterungen zu den Budgets (Querbudgets 99-1/99-8, Teilbudgets 01–10) | 32–80 | ja | Vorbericht (mit th/budget/amt/produkt) |
| Vorbericht III. Mittelfristige Finanzplanung | 81–83 | ja | Vorbericht |
| Anlagen 1–4 zum Vorbericht (Erhaltung, Investitionsprogramm, bewegl. Vermögen, Zuschüsse Vereine) | 84–112 | nein – reine Tabellen; Spalte „Bemerkungen“ (Anl. 4) nicht als Text erfasst | – |
| Produktübersicht, Gesamthaushalt | 113–120 | nein (Tabellen) | – |
| Stellenplan | 121–272 | nein (Tabelle; Spalte „Erläuterungen“ = Vermerke ku/kw, Fall T4) | – |
| Teilhaushalte Budget 1–10: Deckblätter (Produktgruppen, Produkte, Budgeteinheiten) | 273, 277, 281, 285–287, 291, 295–297, 301–302, 305, 309–310, 313 | ja | Teilhaushalt / Beschreibung |
| Teilhaushalte: Teilergebnis-/Teilfinanzpläne | übrige S. 274–315 | nein (Zahlen, in DB) | – |
| Anlagen Verbindlichkeiten, Rücklagen, Fraktionszuwendungen | 316–318 | nein (Tabellen) | – |

Verteilung: Vorbericht 135 (davon 44 mit Produktbezug) · Teilhaushalt 16 Abschnitte.

## Lücken
- **Keine Teil-II-Produktseiten 2024** (Beschreibung, Ziele, Auftragsgrundlage, Kennzahlen je Produkt) – im Bestand nur
  Kurzfassung. Die Dateien `2024_Beschluss_HH-Plan_Teil-II-WP_Teil-1…3.pdf` sind **Wirtschaftspläne/Jahresabschlüsse der
  Beteiligungen** (Teil II laut Inhaltsverzeichnis), keine Produktbeschreibungen; nicht erfasst.
- Produkttexte gibt es 2024 nur für die im Vorbericht eigens erläuterten Produkte (u. a. 12711, 24111, 311xx, 35172,
  54711, 34111, 36111, 362xx/363xx, 53710/53711). Alle übrigen Produkte: nur Zuordnung auf den Teilhaushalt-Deckblättern.
- Tabellen, Diagrammbeschriftungen und Zahlenzeilen (z. B. Kreisumlage je Gemeinde S. 25–26, Finanzmittelbestand S. 30)
  sind bewusst nicht im Text – sie gehören in die Zahlen-DB.
- `ueberschrift` der Unterabschnitte stammt aus fett gesetzten Zeilen; in 6 Abschnitten (S. 53, 61, 62, 63, 69, 80) steht am
  Textanfang ein Grafik-/Tabellenlabel vor dem Fließtext (Leselage der PDF).

## Zuordnungsregeln (wie im Original 2024, keine Überleitung)
- `dokument` = "Kurzfassung"; `quelle_pdf` nur Dateiname; `seite` = PDF-Seite = gedruckte Seite. Geht ein Abschnitt über eine
  Seitengrenze, wird er je Seite als eigener Datensatz mit gleicher Überschrift geführt (Seitenbeleg exakt).
- `ebene` = Fundort: alles aus S. 5–83 → "Vorbericht" (auch Budget-, Amts- und Produktabschnitte der „Erläuterungen zu den
  Budgets“); TH-Deckblätter S. 273–313 → "Teilhaushalt". Produktseiten gibt es 2024 nicht.
- Teilbudget „Teilbudget NN – …“ bzw. Deckblatt „Budget N …“ → `th` = `budget` = "NN" (2024 heißt der Teilhaushalt Budget/Teilbudget).
- Unterbudget-Köpfe „NN-x Name“ (z. B. „02-4 Amt für IT …“) → `th` = "NN", `budget` = "NN-x", `amt` = Name wie im Original
  (2024 sind die Unterbudgets die Organisationseinheiten). „04 Amt für Bildung und Ausbildungsförderung“ ohne Unternummer → `budget` = "04".
- Querbudgets → `th` = null, `budget` = "99-1" (`amt` = "Personal") bzw. "99-8" (`amt` = "IT Miete & Wartung").
- `amt` = null bei Abschnitten auf Teilbudget-Ebene ohne Unterbudget-Kopf (u. a. ganz Teilbudget 07 Jugendamt und 10 Zentrale
  Finanzleistungen, die 2024 nicht nach Unterbudgets gegliedert sind) und bei allgemeinen Vorberichtsteilen.
- Produktüberschriften („Produkt 54711 – ÖPNV“, „31161 – …“) → `produkt_nr`/`produkt_name`; `budget`/`amt` = umgebendes
  Unterbudget laut Reihenfolge im Dokument. Sammelüberschrift S. 69 → `produkt_nr` "36321; 36331; 36341; 36342; 36343".
- `abschnitt`: Erlaeuterung (Standard), Personal (Querbudget 99-1, Personalaufwendungen), Investitionen (Investitionshaushalt,
  VE, Anlagevermögen, Sonderrücklage), Kennzahlen (Bilanzkennzahlen), Beschreibung (Allgemeine Angaben, TH-Deckblätter),
  Auftragsgrundlage (Budgetierungsrichtlinie, Berechtigungsbudgets), Rechtsbindung (Haushaltssatzung).
- Text wörtlich; nur Silbentrennung am Zeilenende aufgelöst, Aufzählungszeichen vereinheitlicht (• ► →). Leere Werte = null.

## Prüfung
- Vollständigkeit gegen Inhaltsverzeichnis: Tabelle oben.
- Fließtext-Abdeckung S. 19–83: 1.723 Zeilen in Fließtextschrift, davon 1.699 im Ergebnis; die 24 fehlenden sind
  ausschließlich Zahlentabellen (Kreisumlage je Gemeinde, Finanzmittelbestand, Zahlenzeilen S. 79).
- Seitenbelege, automatisch: bei 145 von 151 Abschnitten steht der Textanfang (40 Zeichen) wörtlich auf der angegebenen Seite;
  die 6 übrigen beginnen mit einem Grafiklabel derselben Seite (siehe Lücken).
- Stichprobe Sätze: 20 zufällige Abschnitte, je ein Satz gegen die Seite geprüft: 17 von 18 prüfbaren Sätzen wörtlich auf der
  Seite; der eine Rest wurde nicht wörtlich gefunden (vermutlich Leselage, nicht einzeln nachgeprüft).
- Manuell gegen PDF gesichtet: S. 32 (Personalbudget), 38–39 (01-1, 01-2, 02-1, 02-2), 42 (Rettungsdienst), 51 (SGB XII), 69 (HzE).

## Erzeugung
`python3 -I data/texte/build_texte_2024.py` aus dem Repo-Root (pdfplumber, ca. 40 s) erzeugt die jsonl byte-gleich neu
(zweimal ausgeführt, identischer MD5). Methode: Zeilen mit Schriftart/-größe; Fließtext 9,3 pt, Überschriften fett 9,3–11,3 pt,
Unterbudget-Köpfe fett 7,5 pt; Tabellen-, Diagramm- und Zahlenzeilen werden verworfen.
