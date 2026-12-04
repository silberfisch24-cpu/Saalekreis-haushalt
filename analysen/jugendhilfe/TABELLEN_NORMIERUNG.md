# Jugendhilfe: Normierung und Plausibilität (T3, Nachtschicht D3)

Erzeugt von `normierung.py`. Fakt = gedruckte Zahl mit Beleg; [R] = eigene Rechnung; Einstufung nach Prüfregeln P1–P5.
Teilextrakte 2022/2023 sind als solche zitiert. Ist 2025 = Ergebnis laut HH 2027 (Vorlage), Jahresabschluss 2025 liegt noch nicht vor.

## N1 Einwohner des Landkreises (Zeile „Einwohner“ der Tabelle „Entwicklung der Verschuldung“)

| Jahr | Einwohner | Art | Beleg |
|---|---:|---|---|
| 2015 | 186.431 | Ist | raw/text/2022_plan.txt (Teilextrakt) S. 34 |
| 2016 | 185.951 | Ist | raw/text/2023_plan.txt (Teilextrakt) S. 31 |
| 2017 | 185.494 | Ist | REG_2024_Beschluss_HH_Plan_Kurzfassung S. 30 |
| 2018 | 184.582 | Ist | REG_2025_Beschluss_HH_Plan_Teil_I S. 30 |
| 2019 | 183.815 | Ist | HH2026_T1 S. 32 |
| 2020 | 183.434 | Ist | HH2026_T1 S. 32 |
| 2021 | 182.814 | Ist | HH2027_T1 S. 36 |
| 2022 | 183.974 | Ist | HH2027_T1 S. 36 |
| 2023 | 183.974 | Ist | HH2027_T1 S. 36 |
| 2024 | 182.451 | Ist | HH2027_T1 S. 36 |
| 2025 | 181.327 | Ist | HH2027_T1 S. 36 |
| 2026 | 179.789 | Prognose (Plan) | HH2027_T1 S. 36 |
| 2027 | 178.534 | Prognose (Plan) | HH2027_T1 S. 36 |

Abgleich: Alle Ist-Werte stimmen in allen Plänen, die sie ausweisen, überein.
Auffälligkeit: Ist 2022 und Ist 2023 sind in allen Plänen ab HH 2025 gleich (183.974); HH 2025 nennt diesen Wert auf dem Deckblatt mit „Stand 31.12.2022“ (REG_2025_Beschluss_HH_Plan_Teil_I S. 5). Für 2023 ist also vermutlich der Vorjahreswert fortgeschrieben. Die Prognosen der Pläne lagen regelmäßig unter dem späteren Ist (z. B. Plan 2024 im HH 2025: 178.748; Ist 2024: 182.451).

## N2 Jugendhilfe je Einwohner [R]

| Jahr | Einwohner | Zehn Hilfearten, Aufwand | je Einwohner | Zuschuss Teilbudget 07 (ohne Querbudgets) | je Einwohner |
|---|---:|---:|---:|---:|---:|
| 2016 | 185.951 | 13,1 Mio. € | 70 € | – | – |
| 2017 | 185.494 | 14,9 Mio. € | 80 € | – | – |
| 2018 | 184.582 | 17,9 Mio. € | 97 € | – | – |
| 2019 | 183.815 | 21,6 Mio. € | 117 € | 32,9 Mio. € (Ist) | 179 € |
| 2020 | 183.434 | 24,9 Mio. € | 136 € | 36,2 Mio. € (Ist) | 198 € |
| 2021 | 182.814 | 27,5 Mio. € | 150 € | 39,1 Mio. € (Ist) | 214 € |
| 2022 | 183.974 | 27,3 Mio. € | 149 € | 39,1 Mio. € (Ist) | 213 € |
| 2023 | 183.974 | 29,3 Mio. € | 159 € | 42,7 Mio. € (Ist) | 232 € |
| 2024 | 182.451 | 31,8 Mio. € | 174 € | 46,0 Mio. € (Ist) | 252 € |
| 2025 | 181.327 | 37,3 Mio. € | 206 € | 52,4 Mio. € (Ist) | 289 € |
| 2026 Plan | 179.789 | 42,5 Mio. € | 237 € | 59,5 Mio. € (Nachtrag) | 331 € |
| 2027 Plan | 178.534 | 46,6 Mio. € | 261 € | 63,4 Mio. € (Ansatz) | 355 € |

Belege: Einwohner wie N1; Hilfearten wie TABELLEN_VORJAHRE.md V2 (Vorberichte 2020–2025, HH2027_T1 S. 645–658); Teilbudget 07 wie TABELLEN_VORJAHRE.md V4. Plan 2026 = Nachtrag 1 (HH2026_NT1 S. 12).
Nicht möglich: Zuschuss je Einwohner unter 21 Jahren. Die Pläne nennen nur die Gesamteinwohnerzahl; die Altersgliederung (Statistisches Landesamt Sachsen-Anhalt, Bevölkerung nach Altersjahren je Kreis) liegt nicht im Repo und ist aus der Cloud nicht abrufbar.

## N3 Kosten je Fall: Prüfregeln

| Regel | Prüfung |
|---|---|
| P1 Kleinzahl | Durchschnittlich weniger als 20 Fälle im Jahr: ein einzelner teurer Fall verschiebt den Wert je Fall stark; der Wert je Fall wird nicht bewertet. |
| P2 Gegenläufiger Sprung | Kosten je Fall ändern sich in einem Jahr um mehr als 15 % und die Fallzahl gleichzeitig um mehr als 10 % in die Gegenrichtung: Hinweis auf Nenner-Effekt (Fälle gezählt, Kosten aus Vorjahresfällen) oder geänderte Abgrenzung. |
| P3 Rangfolge | Ein Monat stationärer Hilfe (Unterbringung rund um die Uhr) muss mehr kosten als ein Monat Vollzeitpflege und als ein Monat ambulanter Hilfe; gilt für HzE, junge Volljährige und Eingliederungshilfe. Pflege gegen ambulant wird nur beobachtet: beide liegen in derselben Größenordnung, eine feste Rangfolge folgt nicht aus dem Leistungsinhalt. |
| P4 Stetigkeit | Jahresveränderung der Kosten je Fall 2020–2025 im Mittel (geometrisch) gegen den Mittelwert aller zehn Hilfearten; mehr als doppelt so hoch = auffällig. |
| P5 Planbezug | Ansatz 2027 je Fall gegen Ist 2025 je Fall; mehr als 15 % je Jahr = Planannahme begründungsbedürftig. |

## N4 Kosten je Fall je Hilfeart 2016–2025 mit Einstufung [R]

Je Fall = Aufwand ÷ Fallzahl (Monat: ÷ 12; Inobhutnahme: je Inobhutnahme). Ab 2021 zählt der Kreis die im Monat laufenden Hilfen statt eines Stichtags (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70).

| Hilfeart | Fälle 2016 → 2020 → 2025 | je Fall 2016 → 2020 → 2025 | je Jahr 2016–20 | je Jahr 2020–25 | Ansatz 2027 je Fall | Einstufung | Befunde |
|---|---|---|---:|---:|---:|---|---|
| HzE ambulant (Monat) | 290 → 332 → 265 | 739 → 972 → 1.777 € | +7 % | +13 % | 2.062 € | plausibel | – |
| HzE stationär (Monat) | 171 → 233 → 247 | 3.145 → 4.612 → 6.525 € | +10 % | +7 % | 7.618 € | plausibel | – |
| Vollzeitpflege Minderjährige (Monat) | 214 → 226 → 225 | 868 → 1.091 → 1.603 € | +6 % | +8 % | 1.679 € | plausibel | – |
| Junge Volljährige ambulant (Monat) | 10 → 14 → 19 | 546 → 744 → 1.204 € | +8 % | +10 % | 1.140 € | nicht belastbar (Kleinzahl) | P1 Kleinzahl; P2 2020 (+19 % je Fall, −21 % Fälle); 2023 (+32 % je Fall, −17 % Fälle) |
| Junge Volljährige stationär (Monat) | 3 → 8 → 15 | 2.534 → 4.369 → 5.050 € | +15 % | +3 % | 6.864 € | nicht belastbar (Kleinzahl) | P1 Kleinzahl |
| Junge Volljährige Vollzeitpflege (Monat) | 8 → 16 → 10 | 983 → 1.013 → 1.396 € | +1 % | +7 % | 1.806 € | nicht belastbar (Kleinzahl) | P1 Kleinzahl |
| Inobhutnahmen Einrichtung (Inobhutnahme) | 38 → 117 → 89 | 1.813 → 2.850 → 8.164 € | +12 % | +23 % | 9.000 € | auffällig | P2 2019 (−31 % je Fall, +13 % Fälle); 2020 (−26 % je Fall, +52 % Fälle); 2021 (+28 % je Fall, −46 % Fälle); 2024 (+91 % je Fall, −32 % Fälle); 2025 (−16 % je Fall, +82 % Fälle); P4 +23 % je Jahr (Mittel +11 %) |
| Inobhutnahmen Pflegefamilie (Inobhutnahme) | 24 → 6 → 15 | 1.662 → 1.133 → 2.414 € | −9 % | +16 % | 4.545 € | nicht belastbar (Kleinzahl) | P1 Kleinzahl; P2 2017 (+30 % je Fall, −62 % Fälle); 2021 (−53 % je Fall, +67 % Fälle) |
| Eingliederungshilfe ambulant (Monat) | 52 → 97 → 135 | 622 → 722 → 1.692 € | +4 % | +19 % | 2.258 € | auffällig | P5 Ansatz 2027 +16 % je Jahr |
| Eingliederungshilfe stationär (Monat) | 16 → 39 → 31 | 5.522 → 7.051 → 8.323 € | +6 % | +3 % | 10.273 € | plausibel | – |

Mittel aller zehn Hilfearten 2020–2025: +11 % je Jahr (geometrisch, ungewichtet) [R]. Belege je Zeile in out/plausibilitaet_je_fall.csv (2016: REG_2020_HH_Plan_Textfassung S. 57–60; 2020: REG_2025_Beschluss_HH_Plan_Teil_I S. 72–73; 2025: HH2027_T1 S. 645–658).
P3 Rangfolge: in allen Jahren eingehalten.
Beobachtung Pflege gegen ambulant (HzE): ein Monat ambulanter Hilfe kostet seit 2021 mehr als ein Monat Vollzeitpflege (2021, 2022, 2023, 2024, 2025), vorher weniger. Der Wechsel fällt mit der neuen Zählweise ab 2021 zusammen; zugleich sanken die ambulanten Fälle (2021: 333, 2025: 265). Ob weniger, aber intensivere ambulante Hilfen oder die Zählweise den Wert treiben, lässt der Plan offen (Frage).

## N5 UMA: Grundzahlen gegen gedruckte Kennzahl (Produkt 36332)

| Plan | Jahr | Hilfen | Aufwand Hilfen | je Hilfe/Monat [R] | Kennzahl gedruckt (Spalte) | Inobhutnahmen | Aufwand IO | je IO [R] |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| HH 2026 S. 657 | Ergebnis 2024 | 74 | 3.571.699 € | 4.022 € | 4.022 € (2024) | 70 | 835.260 € | 11.932 € |
| HH 2026 S. 657 | Plan 2025 | 66 | 4.180.000 € | 5.278 € | 5.278 € (2025) | 75 | 540.000 € | 7.200 € |
| HH 2026 S. 657 | Plan 2026 | 66 | 4.180.000 € | 5.278 € | 5.278 € (2026) | 75 | 540.000 € | 7.200 € |
| HH 2026 S. 657 | Plan 2027 | 66 | 4.180.000 € | 5.278 € | 5.278 € (2027) | 75 | 540.000 € | 7.200 € |
| HH 2026 S. 657 | Plan 2028 | 66 | 4.180.000 € | 5.278 € | 5.278 € (2028) | 75 | 540.000 € | 7.200 € |
| HH 2026 S. 657 | Plan 2029 | 66 | 4.180.000 € | 5.278 € | 5.278 € (2029) | 75 | 540.000 € | 7.200 € |
| HH 2027 S. 649 | Ergebnis 2025 | 65 | 4.449.506 € | 5.704 € | 4.704 € (2024) | 12 | 496.676 € | 41.390 € |
| HH 2027 S. 649 | Plan 2026 | 55 | 4.180.000 € | 6.333 € | 6.330 € (2025) | 25 | 540.000 € | 21.600 € |
| HH 2027 S. 649 | Plan 2027 | 66 | 4.180.000 € | 5.278 € | 6.330 € (2026) | 25 | 540.000 € | 21.600 € |
| HH 2027 S. 649 | Plan 2028 | 66 | 4.180.000 € | 5.278 € | 6.330 € (2027) | 25 | 540.000 € | 21.600 € |
| HH 2027 S. 649 | Plan 2029 | 66 | 4.180.000 € | 5.278 € | 6.330 € (2028) | 25 | 540.000 € | 21.600 € |
| HH 2027 S. 649 | Plan 2030 | 66 | 4.180.000 € | 5.278 € | 6.330 € (2029) | 25 | 540.000 € | 21.600 € |

Ergebnis 2025 Produkt 36332: Erträge 4.846.973,77 €, davon Kostenerstattung des Landes 4.809.851,70 €; Ergebnis −313.965,27 € (HH2027_T1 S. 650–651).

## N6 Externe Vergleichswerte

Nicht eingearbeitet. Gesucht: Ausgaben und Fälle je Hilfeart für Sachsen-Anhalt und die Landkreise (Statistisches Landesamt Sachsen-Anhalt, Statistischer Bericht „Kinder- und Jugendhilfe – Erzieherische Hilfen … Ausgaben“ 2023, Kennung 6K501; Destatis, Kinder- und Jugendhilfestatistik). Die Hosts statistischebibliothek.de, statistik.sachsen-anhalt.de, destatis.de und regionalstatistik.de sind aus der Cloud gesperrt (Test 03.12.2026). Weg: Download über Christians Rechner in raw/pdf, dann Abgleich je Hilfeart (Ausgaben ÷ Hilfen) mit Seitenbeleg.
