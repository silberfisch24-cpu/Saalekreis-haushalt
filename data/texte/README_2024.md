# Verwaltungstexte Haushaltsplan 2024 – `texte_2024.jsonl`

Stand: 16.12.2026 · Thread „Verwaltungstexte 2024 erfassen“ · Schema und Feldauslegung nach Vorgabe P
(`/mnt/project-files/texte/SCHEMA_EINHEITLICH.md`, Referenz PR #229).

## Kernaussage
Für 2024 liegt nur die **Kurzfassung (Teil I)** vor (`HH2024_KF`, `quelle_pdf` = 2024_Beschluss_HH-Plan_Kurzfassung.pdf, 318 S.,
PDF-Seite = gedruckte Seite). Daraus sind **151 Textabschnitte (rund 160.000 Zeichen)** wörtlich erfasst, dazu **103 Tabellen** (Markdown) und
**12 Abbildungen/Bild-Tabellen** aus Vorbericht und Anlagen 1–4 (Nachtrag 16.12., Auftrag Christian 22:14) – insgesamt 266 Datensätze. Die Kurzfassung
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
| Anlagen 1–4 zum Vorbericht (Erhaltung, Investitionsprogramm, bewegl. Vermögen, Zuschüsse Vereine) | 84–112 | ja, als Tabelle je Seite (mit Spalten Maßnahmen/Bemerkungen) | Vorbericht / Tabelle |
| Produktübersicht, Gesamthaushalt | 113–120 | nein (Tabellen) | – |
| Stellenplan | 121–272 | nein (Tabelle; Spalte „Erläuterungen“ = Vermerke ku/kw, Fall T4) | – |
| Teilhaushalte Budget 1–10: Deckblätter (Produktgruppen, Produkte, Budgeteinheiten) | 273, 277, 281, 285–287, 291, 295–297, 301–302, 305, 309–310, 313 | ja | Teilhaushalt / Beschreibung |
| Teilhaushalte: Teilergebnis-/Teilfinanzpläne | übrige S. 274–315 | nein (Zahlen, in DB) | – |
| Anlagen Verbindlichkeiten, Rücklagen, Fraktionszuwendungen | 316–318 | nein (Tabellen) | – |

Verteilung Textabschnitte: Vorbericht 135 (davon 44 mit Produktbezug) · Teilhaushalt 16.

## Lücken
- **Keine Teil-II-Produktseiten 2024** (Beschreibung, Ziele, Auftragsgrundlage, Kennzahlen je Produkt) – im Bestand nur
  Kurzfassung. Die Dateien `2024_Beschluss_HH-Plan_Teil-II-WP_Teil-1…3.pdf` sind **Wirtschaftspläne/Jahresabschlüsse der
  Beteiligungen** (Teil II laut Inhaltsverzeichnis), keine Produktbeschreibungen; nicht erfasst.
- Produkttexte gibt es 2024 nur für die im Vorbericht eigens erläuterten Produkte (u. a. 12711, 24111, 311xx, 35172,
  54711, 34111, 36111, 362xx/363xx, 53710/53711). Alle übrigen Produkte: nur Zuordnung auf den Teilhaushalt-Deckblättern.
- Tabellen und Grafiken stehen als eigene Datensätze (`abschnitt` = "Tabelle" bzw. "Abbildung"), nicht im Fließtext.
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
- Text wörtlich; Drucksteuerzeilen (gespiegelter Druckvermerk S. 9/10, z. B. „9102.90.21 mov )C1F0…( trm.…“) entfernt; Silbentrennung am Zeilenende aufgelöst, Aufzählungszeichen vereinheitlicht (• ► →). Leere Werte = null.

## Tabellen und Abbildungen (abschnitt „Tabelle“ / „Abbildung“)
- Tabellen mit Linienraster (S. 19–112) per pdfplumber `find_tables` → Markdown (Kopf + alle Zeilen). **Ein Betrag je Zelle:**
  Zellen mit mehreren untereinander stehenden Beträgen (v. a. Anlagen 1/2: mehrere Maßnahmen je Objekt) werden in eigene Zeilen
  aufgelöst; Textzellen mit gleicher Zeilenzahl werden mit aufgeteilt, sonst bleiben sie in der ersten Zeile (Umbrüche als `<br>`).
- Anlage 3 (S. 108–110, ohne Linienraster): Spalten über Wortpositionen (x-Mitte der Jahresköpfe 2023–2027), Spalten Bezeichnung |
  Produkt | Sachkonto | Plan 2023 | Plan 2024 | Finanzplan 2025–2027 | Bemerkung; Summenzeilen („Gesamtausgaben …:“) als eigene Zeilen.
- Verbleibende Zellen mit mehr als einer Zahl (13) sind Text in Bemerkungs-/Maßnahmenspalten, in denen die Verwaltung
  Teilbeträge im Satz nennt (z. B. „Georedundanz Leitstelle (267,0 T€), …“, S. 61 „Beteiligung Bund … 100,0 v.H.“); bewusst nicht zerlegt.
  Zuordnung th/budget/amt/produkt nach Lage auf der Seite; steht der Unterbudget-Kopf (z. B. „01-2 …“) in der Tabelle selbst,
  gilt dieses Unterbudget. `ueberschrift` = Abschnittsüberschrift + „(Tabelle)“; Anlagen: Anlagentitel.
- Bewusst aufgenommen sind auch die Budget-Kopftabellen (Erträge/Aufwendungen/Zuschuss je Unterbudget, Ergebnis 2022 / Plan 2023 /
  Plan 2024): Diese Unterbudget-Summen stehen nicht als eigene Größe in der DB.
- Verrutschte Spalten (verbundene Zellen, Seitenumbruch) sind am Seitenbild korrigiert und in `ueberschrift` mit
  „[Spalten am Seitenbild korrigiert]“ markiert: S. 21 (Eigenkapital, Bilanzkennzahlen), S. 24/25 (FAG-Leistungen, Kopf und
  Fortsetzung), S. 26 (Kabelsketal am Seitenumbruch), S. 64 (UVG-Kennzahlen), S. 66 (Kita-Kennzahlen), S. 67 (36251).
  Kontrolle: Summe S. 24 Plan 2024 = 68.677.900 nachgerechnet. Die übrigen Tabellen sind automatisch übernommen; bei Tabellen ohne
  Markierung ist die Spaltenlage nicht einzeln am Bild geprüft.
- Rasterbilder (S. 33, 35, 65, 67, 71) enthalten Tabellen; diese sind von Hand aus dem Seitenrender abgeschrieben
  (`[Bild-Tabelle, abgeschrieben]`). S. 65 oben bei 300 dpi gelesen und über die abgedruckten Steigerungsraten gegengerechnet (keine offene Ziffer).
- Diagramme: Datenbeschriftungen übernommen, wo vorhanden (S. 36, 37, 64); `[aus Grafik abgelesen]` = an den Achsen geschätzt
  (S. 31 Verschuldung, S. 54 Asyl, S. 80 Abfallmengen); `[Werte wie Tabelle]` = Grafik zeigt die Tabelle derselben Seite (S. 21, 22, 23, 31, 51, 52).
- Zahlenabdeckung S. 19–112: 1.444 Zeilen mit Dezimalzahlen, davon 1.432 vollständig im Ergebnis; Rest = Achsenbeschriftungen
  (S. 51, 52, 54) und eine Zeile am Seitenumbruch (S. 26 Kabelsketal, inzwischen von Hand ergänzt).

## Prüfung
- Hinweis P (S. 66, u. a. „12.202“): kein fehlender Betrag. Im PDF-Textlayer sind die Spaltenköpfe von S. 66 als
  gespiegelte Zeichenfolge gespeichert („per 2 0 3 2 1 2 .1 2. 2 …“ = „per 31.12.2022“); Bruchstücke wie „12.202“ stammen aus
  diesen Datumsköpfen. Alle Werte der beiden Tabellen S. 66 sind erfasst (am Seitenbild geprüft).
- Vollständigkeit gegen Inhaltsverzeichnis: Tabelle oben.
- Fließtext-Abdeckung S. 19–83: 1.723 Zeilen in Fließtextschrift, davon 1.722 im Ergebnis (inkl. Tabellen); die fehlende Zeile ist
  eine Gemeindezeile am Seitenumbruch S. 26 (jetzt in der korrigierten Tabelle S. 26).
- Seitenbelege, automatisch (Textabschnitte): bei 145 von 151 Abschnitten steht der Textanfang (40 Zeichen) wörtlich auf der angegebenen Seite;
  die 6 übrigen beginnen mit einem Grafiklabel derselben Seite (siehe Lücken).
- Stichprobe Sätze: 20 zufällige Abschnitte, je ein Satz gegen die Seite geprüft: 17 von 18 prüfbaren Sätzen wörtlich auf der
  Seite; der eine Rest wurde nicht wörtlich gefunden (vermutlich Leselage, nicht einzeln nachgeprüft).
- Manuell gegen PDF gesichtet: S. 32 (Personalbudget), 38–39 (01-1, 01-2, 02-1, 02-2), 42 (Rettungsdienst), 51 (SGB XII), 69 (HzE).

## Erzeugung
`python3 -I data/texte/build_texte_2024.py` aus dem Repo-Root (pdfplumber, ca. 90 s) erzeugt die jsonl byte-gleich neu
(zweimal ausgeführt, identischer MD5). Methode: Zeilen mit Schriftart/-größe; Fließtext 9,3 pt, Überschriften fett 9,3–11,3 pt,
Unterbudget-Köpfe fett 7,5 pt; Tabellen-, Diagramm- und Zahlenzeilen werden verworfen.
