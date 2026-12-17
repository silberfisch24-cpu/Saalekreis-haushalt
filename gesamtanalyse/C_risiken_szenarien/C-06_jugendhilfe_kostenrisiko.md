---
id: C-06
teil: C
titel: Kostenrisiko Jugendhilfe in der Finanzplanung
status: Entwurf
ampel: rot
massstab: [GG1, J1, J3]
quellenstand: original
---

## Kernaussage

Der Zuschussbedarf der Jugendhilfe ohne Personal wuchs im Ist 2020–2025 um 7,4 % im Jahr, die Finanzplanung 2027–2030 rechnet nur mit 5,4 % [R] (T19 S1). Wächst er weiter wie bisher, fehlen gegenüber dem Plan 2030 rund 4,3 und 2032 rund 7,5 Mio. EUR im Jahr [R]. Die Ansätze lagen schon in fünf von sieben Jahren unter dem Ist, 2025 um 15 % [R] (T3 Abschnitt 1.1).

![Jugendhilfe: Der Plan wächst langsamer als das Ist, 2032 fehlen 7,5 Mio. EUR](grafiken/C-06_1.svg)
Quelle: Teilergebnispläne TH 07 (HH2022_HP S. 291 bis HH2027_T1 S. 623); Korrektur T19 S1/S3 [R]; Daten `daten/C-06.json`.

## Befund

- Der Zuschussbedarf des Teilhaushalts Jugend steigt laut Plan von 74,0 Mio. EUR 2027 auf 85,0 Mio. EUR 2030 (HH2027_T1 S. 623). Größter Posten sind die stationären Hilfen zur Erziehung mit 268 Fällen und 24,5 Mio. EUR (S. 645).
- Langfristig treiben die Kosten je Fall: Seit 2020 erklären sie den ganzen Anstieg der zehn großen Hilfearten [R] (T3 Abschnitt 1.1). Der Plan senkt den Aufwand je stationärer Hilfe 2027 von 7.758 auf 7.618 EUR im Monat, nachdem er 2025 bis 2026 um 19 % stieg (S. 645) [R]; das ist ein Risiko schon für 2027 [KI].
- Hilfen zur Erziehung sind Pflicht mit Spielraum, aber Rechtsanspruch: Hebel nur über Preis und Hilfeform, nicht über Sperren ([Teil 0](../0_massstab/RECHTSBINDUNG.md), GG10).

## Fragen an die Verwaltung

1. Auf welcher Fallzahl und welchen Entgelten beruht der niedrigere Aufwand je stationärer Hilfe 2027?
2. Wie hoch ist der Aufwand der Hilfen zur Erziehung im Ist 2026 nach aktueller Hochrechnung?

## Chancen (Best Case)

- Gelingt es, das Wachstum auf das Niveau des Plans zu begrenzen (Fach- und Finanzcontrolling, Entgelte gemeinsam verhandeln: J1, J3 in [Teil 0](../0_massstab/MASSSTAB.md)), entfallen 2032 rund 7,5 Mio. EUR Mehrbedarf [R]. Einzelhebel folgen im Paket D07.

<details><summary>Weitere Details</summary>

### Rechenweg

- Ist [R]: Zuschussbedarf TH 07 (Zeile 18) ohne Personalaufwand (Zeile 10), Ergebnis je Jahr aus dem Plan zwei Jahre später (Seiten in `daten/C-06.json`, aus T19 `out/t19_bloecke.csv`).
- Plan [R]: Finanzplanung HH2027_T1 S. 623 bis 2030, 2031 und 2032 mit der Veränderung 2029 auf 2030 fortgeschrieben [M] (T19).
- Korrigiert [R]: ab 2028 +7,4 % je Jahr auf den Plan 2027 (T19 S1); Abstand 2028 1,7, 2030 4,3, 2032 7,5 Mio. EUR.
- Die Einzelrechnung je Hilfeart (Kosten je Fall, Ist 2021–2025 gegen Plan) steht in T3 Abschnitte 2–4.

### Belege

- HH2027_T1 S. 623, 645; T3 `analysen/jugendhilfe/BERICHT.md` Abschnitte 1, 1.1, 2; T19 `analysen/szenarien/out/TABELLEN.md` S1, S3, `out/t19_szenarien.csv`.

</details>
