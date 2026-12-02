# 00 – Projektauftrag: Haushaltsmodell Landkreis Saalekreis

> **Leitdokument.** Änderungen nur bewusst und mit Eintrag in `03_ENTSCHEIDUNGEN.md`.
> Jede Session (claude.ai oder Claude Code) beginnt mit dem Lesen dieses Dokuments.

## Ziel
Die Haushaltssatzungen und Haushaltspläne des Landkreises Saalekreis über mehrere Jahre **möglichst vollständig** in einer
Datenbank abbilden, sodass die in Zahlen **und** Texten hinterlegten Entwicklungen im Detail ausgewertet, verstanden und
dargestellt werden können.

Leitgedanke: **Tiefes Verständnis statt Oberflächenkennzahlen.** Jede Zahl ist auf Dokument und Seite rückführbar.

## Inhaltliche Schwerpunkte (Priorität)
1. **Stellenplan / Personal** – Dauerstellen, befristete Stellen, Projektstellen, Besetzungsquote, Personalaufwand,
   Stellenmehrungen nach Ämtern und Begründungen.
2. **Jugendhilfe (Budget 07, Produktbereich 36)** – Hilfen zur Erziehung, Eingliederungshilfe, Inobhutnahmen, UMA,
   Fallzahlen, Kosten je Fall, Erstattungen, Begründungstexte.
3. **Alle Haushaltspositionen, die nicht unmittelbar als Pflichtleistung abbildbar sind** – freiwillige Leistungen,
   Zuschüsse/Projektförderung, Standards oberhalb des Pflichtniveaus, Sperrvermerke. Dazu gehört eine **eigene,
   begründete Einstufung** jeder Position (Tabelle `aufgabenart`), da der Haushaltsplan diese Unterscheidung nicht enthält.
4. Gesamtentwicklung: Ergebnis- und Finanzplan, Kreisumlage, FAG, Investitionen, VE, Kredite, Rücklagen.

## Zeitlicher Umfang
- **Stufe 1:** Haushaltsjahre **2024–2027** vollständig (Plan, Nachträge, Ist aus Jahresabschlüssen soweit verfügbar).
- **Stufe 2:** Erweiterung rückwirkend ab 2020 (ggf. früher), sobald Stufe 1 trägt.

## Leitfragen
- Wie haben sich Aufwand, Ertrag und Zuschussbedarf je Budget/Produkt entwickelt – Plan vs. Ist?
- Wie treffsicher plant die Verwaltung (Planstände desselben Jahres im Zeitverlauf)?
- Welche Positionen sind gestaltbar (freiwillig / Standard), wie groß ist dieser Spielraum in EUR?
- Was treibt die Jugendhilfe: Fallzahl, Kosten je Fall, Hilfeart, Erstattungen?
- Wie entwickeln sich Stellen und Personalaufwand, und wie werden Mehrungen begründet?

## Ergebnisse (Deliverables)
- `db/haushalt.sqlite` – geprüfte Datenbank (Schema: `db/schema.sql`, Erläuterung: `02_DATENMODELL.md`)
- Reproduzierbare Pipeline `scripts/` (PDF → Text → Tabellen → DB)
- Auswertungen/Dashboard in claude.ai auf Basis der DB
- Prüfprotokoll offener Befunde (`05_OFFENE_PUNKTE.md`, Tabelle `pruefung`)

## Qualitätsgrundsätze
1. **Belegpflicht:** Kein Wert ohne `dokument_id` (+ Seite, sobald Volltext-PDF vorliegt).
2. **Plausibilität:** Summen- und Differenzprüfungen bei jedem Import (z. B. Vorjahr + Differenz = Planjahr).
3. **Keine Sekundärquellen als Datenbasis:** Eigene frühere KI-Analysen (z. B. NotebookLM) sind nur Hinweise, nie Quelle.
4. **Trennung Fakt / Einstufung / Bewertung:** Haushaltszahlen (Fakt) ≠ Pflicht/freiwillig-Einstufung (begründete Annahme)
   ≠ politische Bewertung (nicht Teil der DB).
5. **Neutralität der Datenbasis:** Die DB bildet ab; Interpretation erfolgt in den Auswertungen und ist als solche gekennzeichnet.

## Abgrenzung (vorerst nicht im Umfang)
- Wirtschaftspläne der Beteiligungsunternehmen (Teil II) – nur Eckdaten, Detail ggf. später
- Haushalte der kreisangehörigen Gemeinden – nur soweit für Kreisumlage relevant (Anl. 3 zur BV)

## Rollen
- **Christian** – Auftraggeber, fachliche Abnahme, politische Einordnung
- **claude.ai** – Recherche, Analyse, Auswertungen, Dashboards, Pflege der Leitdokumente
- **Claude Code (lokal)** – Download aus Ratsinformationssystem, PDF-Parsing, DB-Aufbau, Tests
