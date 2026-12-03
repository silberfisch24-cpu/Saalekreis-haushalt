# T3–T6 – Analyse- und Darstellungs-Threads (starten nach T2, Phase 3–5)

Diese Threads starten erst, wenn die DB Volltextdaten enthält (Version ≥ 0.3); nach E-007 zunächst nur HH 2027.
Start und Freigabe durch den Koordinator.
Bis dahin dürfen sie mit der Prototyp-DB 0.1 **vorbereiten** (Fragestellungen, Abfragen, Gliederung), aber keine Endergebnisse liefern.

## T3 – Analyse Jugendhilfe
- Zeitreihe Zuschussbedarf je Produkt 36xxx (Plan vs. Ist, Planstände im Zeitverlauf)
- Zerlegung der Kostenentwicklung: Fallzahl-Effekt vs. Kosten-je-Fall-Effekt je Hilfeart
- Erstattungen (Land, andere Jugendämter, UMA) und Netto-Belastung
- Begründungstexte der Verwaltung je Jahr gegenüberstellen
- Ergebnis: `analysen/jugendhilfe/BERICHT.md` + Abfragen `analysen/jugendhilfe/*.sql`

## T4 – Analyse Stellenplan & Personal
- Dauerstellen / befristete / Projektstellen je Jahr und Amt; Mehrungen mit Begründung
- Personalaufwand vs. Stellen (Kosten je Stelle, Tarifeffekte, „Fluktuationsannahme“)
- Besetzungsquote Soll/Ist; Plan-Ist-Abweichung Personalbudget
- Ergebnis: `analysen/personal/BERICHT.md`

## T5 – Freiwillige Leistungen & Einstufung
- Jede Produkt-/Kontoposition 2024–2027 einstufen (Kategorien siehe `docs/02_DATENMODELL.md`), mit Rechtsgrundlage und Begründung
- Besonders: Zuschüsse/Projektförderung, Standards oberhalb Pflichtniveau, Sperrvermerke, Mitgliedschaften, Kultur/Sport/Tourismus/Wirtschaftsförderung
- Summen „gestaltbar“ in EUR je Jahr
- Ergebnis: `data/aufgabenart.csv` (Import durch T2) + `analysen/aufgabenart/BERICHT.md`
- **Erweiterung (Auftrag Christian, 03.12.2026): Detailauswertung freiwillige Leistungen und Zuwendungen HH 2027** – je Objekt
  (Einrichtung, Zuwendung, Mitgliedschaft) Konten 2025–2030, Personal, Investitionen, Kennzahlen und Fundstellen als Steckbrief;
  textliche Auswertung mit Fakt / Einordnung getrennt; offene Punkte als Befunde an T0.
  Ergebnis: `analysen/aufgabenart/freiwillig/` (u. a. `AUSWERTUNG.md`, `STECKBRIEFE.md`, `objekte.csv`, `kennzahlen.csv`)

## T6 – Dashboard & Darstellung
- Interaktives Dashboard auf Basis der DB (Gesamtentwicklung, Drilldown Budget → Produkt → Konto, Schwerpunkte T3–T5)
- Jede Zahl mit Beleg (Dokument/Seite) per Tooltip
- Ergebnis: `dashboard/` (ggf. zusätzlich als veröffentlichtes Artefakt)
