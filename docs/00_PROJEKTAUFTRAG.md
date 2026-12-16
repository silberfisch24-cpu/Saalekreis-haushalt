# 00 – Projektauftrag

> **Leitdokument (≤ 3 KB).** Änderungen nur bewusst und mit Eintrag in `03_ENTSCHEIDUNGEN.md`.
> Langfassung bis 16.12.2026: `docs/archiv/00_PROJEKTAUFTRAG_bis_2026-12-16.md`.

## Ziel
Haushaltssatzungen und -pläne des Landkreises Saalekreis über mehrere Jahre **möglichst vollständig** in einer Datenbank
abbilden, sodass Entwicklungen in Zahlen **und** Texten im Detail ausgewertet, verstanden und dargestellt werden können.
Leitgedanke: **Tiefes Verständnis statt Oberflächenkennzahlen.** Jede Zahl ist auf Dokument und Seite rückführbar.

## Schwerpunkte (Priorität)
1. **Stellenplan / Personal** – Stellenarten, Besetzung, Personalaufwand, Mehrungen und Begründungen.
2. **Jugendhilfe (Budget 07, PB 36)** – HzE, Eingliederungshilfe, Inobhutnahmen, UMA, Fälle, Kosten je Fall, Erstattungen.
3. **Nicht-pflichtige Positionen** – freiwillige Leistungen, Zuschüsse, Standards über Pflichtniveau, Sperrvermerke; eigene begründete
   Einstufung je Position (Tabelle `aufgabenart`).
4. Gesamtentwicklung: Ergebnis-/Finanzplan, Kreisumlage, FAG, Investitionen, VE, Kredite, Rücklagen.

## Zeitlicher Umfang
- **Stufe 1:** HH 2024–2027 (Plan, Nachträge, Ist aus Jahresabschlüssen). Datenaufnahme freigegeben (E-007:
  2026 am 03.12.2026 19:24, 2024/2025 am 03.12.2026 22:27). Stand je Jahr: `01_PHASENPLAN.md`.
- **Stufe 2:** rückwirkend ab 2020, sobald Stufe 1 trägt – braucht eigene Freigabe Christians.

## Leitfragen
- Wie entwickeln sich Aufwand, Ertrag und Zuschussbedarf je Budget/Produkt – Plan vs. Ist?
- Wie treffsicher plant die Verwaltung (Planstände im Zeitverlauf)?
- Welche Positionen sind gestaltbar, wie groß ist der Spielraum in EUR?
- Was treibt die Jugendhilfe: Fallzahl, Kosten je Fall, Hilfeart, Erstattungen?
- Wie entwickeln sich Stellen und Personalaufwand, wie werden Mehrungen begründet?

## Qualitätsgrundsätze
1. **Belegpflicht:** kein Wert ohne `dokument_id` und Seite.
2. **Plausibilität:** Summen- und Differenzprüfungen bei jedem Import.
3. **Keine Sekundärquellen** als Datenbasis (frühere KI-Analysen nur als Hinweis).
4. **Fakt ≠ Einstufung ≠ Bewertung** strikt trennen; Bewertung ist nicht Teil der DB.
5. **Neutralität der Datenbasis;** Interpretation nur gekennzeichnet in Auswertungen.

## Abgrenzung
Wirtschaftspläne der Beteiligungen nur Eckdaten; Gemeindehaushalte nur soweit für die Kreisumlage nötig.

## Ergebnisse
`db/haushalt.sqlite` (+ `haushalt_2024–2026.sqlite`), Pipeline `scripts/`, Berichte `analysen/`, Haushaltsatlas `dashboard/`,
offene Befunde `05_OFFENE_PUNKTE.md`. Rollen und Arbeitsweise: `docs/threads/00_THREAD_PROTOKOLL.md`.
