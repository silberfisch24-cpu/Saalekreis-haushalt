---
id: D05-25212
teil: D
th: "05"
produkt: "25212"
titel: Burg Querfurt
rechtsbindung: freiwillig
zuschussbedarf_2027_mio: 1.72
hebel_real_mio: 0.14
hebel_best_mio: 0.54
hebel_ab: 2028
ampel: rot
massstab: [GG1, GG8, GG9]
status: QA
pruefstand: ""
---

## Kernaussage
**Die Burg Querfurt ist mit 1,72 Mio. EUR Zuschussbedarf im Plan 2027 der größte Posten der Kultur (S. 504). Der Plan 2027 wirkt günstiger, weil der Gebäudeunterhalt ab 2027 im Immobilienmanagement steht, und 2030 springt der Bedarf durch 1,2 Mio. EUR für das Fürstenhaus auf 2,91 Mio. EUR (S. 503–504) [R]. Die gemeldeten Besucherzahlen sind nicht belastbar, deshalb fehlt eine ehrliche Grundlage für Entscheidungen [E].**

![Die Sanierung des Fürstenhauses lässt den Zuschussbedarf 2030 springen](grafiken/D05-25212_1.svg)
Quelle: HH2023_HP S. 497, HH2025_T1 S. 519, HH2026_T1 S. 520, HH2027_T1 S. 504 (Zeile 25); blauer Strich = Plan 2030 abzüglich Hebel realistisch [M]

## Befund
- Der Gebäudeunterhalt (Konten 521100 und 521101) lag im Ist 2025 bei 0,16 Mio. EUR und im Plan 2026 bei 0,20 Mio. EUR; ab 2027 steht im Produkt 0 EUR (S. 503). Er ist verlagert, nicht gespart [R].
- Die gemeldeten Besucher stiegen von 24.515 (Ist 2023) auf 47.830 (Ist 2025); nach den Eintrittserlösen haben 2025 nur 27 bis 54 % davon bezahlt (HH2025_T1 S. 516; S. 501; T5) [R].
- Die Entgelte decken 8,8 % der Kosten von 2,32 Mio. EUR; ein Viertel der Kosten sind Abschreibungen (0,60 Mio. EUR) (S. 502–504) [R].

## Fragen an die Verwaltung
1. Wie werden Besucher gezählt (Museum, Burghof, Veranstaltungen), und wie viele haben 2025 Eintritt gezahlt?
2. Welcher Teil des Gebäudeunterhalts im Immobilienmanagement (11171) entfällt ab 2027 auf die Burg?
3. Ist die Sanierung des Fürstenhauses (1,2 Mio. EUR, 2030, S. 503) förderfähig, und was geschieht, wenn sie ausbleibt?

## Chancen (Best Case)
- Entgelte in fünf Stufen ab 2028 auf 15 % Kostendeckung: 0,14 Mio. EUR je Jahr ab 2032 [M].
- Best Case: zusätzlich ein Viertel des übrigen Zuschusses über ein Betriebs- und Veranstaltungskonzept mit Stadt, Förderverein und Tourismus, zusammen 0,54 Mio. EUR je Jahr [M]. Voraussetzung ist eine Zählung, die wir mit der Verwaltung festlegen können [E].

Maßstab: Teil 0 (`0_massstab/MASSSTAB.md`) GG1, GG8, GG9.

<details><summary>Weitere Details</summary>

### 1 Aufgabe und Rechtsbindung
Burg Querfurt mit Museum, Burghof und Veranstaltungen, 9,75 VbE (S. 501). Haushalt: „100 % freiwillige Aufgabe im eigenen Wirkungskreis“ (S. 501). Unser Verständnis: **freiwillig** (`0_massstab/RECHTSBINDUNG.md`); Denkmalpflichten des Eigentümers bleiben, der Museumsbetrieb ist gestaltbar [E].

### 2 Zahlen Ist 2020–2025, Plan bis 2030 (Menge/Preis)
Werte und Seiten in `daten/D05-25212.json`. Zuschussbedarf Ist 2021 1,32 Mio. EUR, Ist 2024 2,03 Mio. EUR, Ist 2025 1,70 Mio. EUR, Plan 2027 1,72 Mio. EUR, Plan 2030 2,91 Mio. EUR. Konto 521102 (Unterhaltung ohne Wertsteigerung) plant 1,2 Mio. EUR für 2030 (S. 503, Anlage S. 98). Menge: Besucher laut Produktblatt; je gemeldetem Besucher sinkt der Zuschuss von 55 EUR (2023) auf 36 EUR (2025) – nur weil die Zählung wächst [R].

### 3 Planungsqualität
Plan 2024 sah 30.000 Besucher und 220.000 EUR Eintritt vor, erreicht wurden 75.143 EUR (HH2025_T1 S. 516–517; T5). Ab 2026 plant die Verwaltung gleichbleibend 50.000 Besucher (S. 501) [R].

### 4 Verwaltungstext gegen Zahlen (Faktencheck)
„Sanierung Dicker Heinrich … 43 % Bund … 35 % Land … 22 % Eigenanteil“: Die Tranche 2026 (350 TEUR) steht ohne Förderung im Plan (S. 109) – widersprüchlich (T5, `faktencheck.csv`). „34,7 TEUR weniger für den Kassendienst“: bestätigt (S. 503).

### 5 Vergleich
Museum Schloss Merseburg (25211): Erlöse und Zählung passen dort zusammen (T5, `MAIN_FINDING_KULTUR.md`). Ein Vergleich je Besucher zwischen den Häusern ist wegen der Zählweise nicht belastbar [E].

### 6 Hebel realistisch / Best Case (Rechenweg [R]/[M], Annahmen)
Rechenweg in `daten/D05-25212.json` (Feld `hebel`). Realistisch [M]: 0,15 × Kosten 2,316 Mio. EUR − Entgelte 0,204 Mio. EUR = 0,143 Mio. EUR, fünf Stufen 2028–2032 (Vorgabe Christian, wie T19 H2). Best Case [M]: + 0,25 × (1,723 − 0,143) = 0,395 Mio. EUR. Fürstenhaus und Investitionen sind nicht als Hebel gerechnet.

### 7 Prüfung gegen Maßstab Teil 0
GG1: Besucherplan ohne Bezug zum Ist [E]. GG8 (Wirkung messen): Kennzahl je Besucher ungeeignet, solange die Zählregel fehlt [E]. GG9 (Offenlegen): Gebäudeunterhalt je Gebäude ab 2027 nicht mehr sichtbar [E].

### Belege
- HH2027_T1 S. 98, 108–109 (Anlagen), S. 501–504 (Produkt 25212)
- HH2026_T1 S. 517–520; HH2025_T1 S. 516–519; HH2023_HP S. 497
- T5: `analysen/aufgabenart/freiwillig/MAIN_FINDING_KULTUR.md`, `gegencheck_besucher.csv`, `faktencheck.csv`

</details>
