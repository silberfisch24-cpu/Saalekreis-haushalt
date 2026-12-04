# Jugendhilfe im Haushalt 2027 (Teilhaushalt 07 Jugend)

> **Stand:** 03.12.2026 · Thread „T3 – Analyse Jugendhilfe“ · Grundlage: `db/haushalt.sqlite` auf `main`, Haushaltsplan 2027
> als **Vorlage** (BV 062/2026, Kreistag 09.12.2026). Ausgewertet werden die Vergleichsspalten des Plans 2027 (Ergebnis 2025,
> Ansatz 2026, Ansatz 2027, Finanzplanung 2028 bis 2030) und seit dem 03./04.12.2026 die Vorjahrespläne 2020 bis 2026 mit den
> Nachträgen 2025 und 2026 (E-007, E-013; Abschnitt 1.1). Ältere Pläne liegen teils nur als Textfassung oder Teilextrakt vor; ihre
> Belege tragen den Dateinamen bzw. die `dokument_id` mit diesem Vermerk. Tabellen dazu: [`TABELLEN_VORJAHRE.md`](TABELLEN_VORJAHRE.md).
>
> **Aufbau** nach der Mustervorlage von T8 (`/mnt/project-files/t8/MUSTERVORLAGE_ANALYSETEXT.md`): je Einheit ein Absatz in der
> Reihenfolge Kernaussage, Treiber, Gegenbewegung, Finanzplanung, Auffälligkeit; darunter der **Faktencheck** gegen den Vorbericht.
>
> **Belege:** „S.“ ohne Zusatz ist die PDF-Seite in `HH2027_T1` (Haushaltsplan 2027 Teil I); Belege aus anderen Plänen nennen die
> `dokument_id`. Die Tabellen mit Belegspalte stehen in
> [`TABELLEN.md`](TABELLEN.md); sie werden mit `auswertung.py` aus den Abfragen in `abfragen.sql` erzeugt.
>
> **Kennzeichnung:** Ohne Zusatz ist ein Satz ein **Fakt** aus dem Plan. **[R]** ist eine eigene Rechnung aus Planzahlen,
> **[E]** eine Einstufung von T5 (begründete Annahme), **[Muster]** ein regelbasierter Hinweis nach E-011 ohne Urteil. **[KI]** ist
> eine Einschätzung und steht nur in Abschnitt 10. Die politische Bewertung bleibt Christian vorbehalten.
>
> **Relevanz nach E-011:** Eine Änderung zählt ab 50 TEUR und zugleich 5 % oder ab 250 TEUR. In der Jugendhilfe zählt zusätzlich
> jede Änderung ab 5 % bei der Fallzahl oder beim Aufwand je Fall einer Hilfeart.
>
> **Ist 2025:** Werte für 2025 mit „Ist“ oder „Ergebnis“ sind überall die Spalte „Ergebnis 2025“ des Plans 2027 (Vorlage, HH2027_T1);
> der Jahresabschluss 2025 liegt noch nicht vor. Ist 2016 bis 2024 stammen aus den Plänen der Folgejahre (Rechnungsergebnis laut Plan).
>
> **Faktencheck-Stufen:** bestätigt, teilweise, widersprüchlich, nicht belegt, keine Aussage (Definition in der Mustervorlage).
> Die Beträge des Vorberichts gelten für das Budget **ohne Querbudgets** (ohne Personal, Abschreibungen und interne
> Leistungsverrechnung, S. 44). Jedes Zitat ist wörtlich gegen den Seitentext der Datenbank geprüft (TABELLEN T11).

## Auf einen Blick

1. Der Zuschussbedarf der Jugendhilfe steigt 2027 um 4,1 Mio. EUR auf 74,0 Mio. EUR (+6 %) und bis 2030 laut Finanzplanung auf
   85,0 Mio. EUR (S. 623).
2. Den Anstieg 2027 tragen mehr Fälle stärker als höhere Preise: Von 4,0 Mio. EUR Mehraufwand der zwölf SGB-VIII-Hilfearten gehen
   rechnerisch 3,2 Mio. EUR auf zusätzliche Fälle zurück, ohne die vom Land erstatteten UMA 2,4 Mio. EUR [R]. Mit Unterhaltsvorschuss
   und Kita-Elternbeiträgen (alle 14 Hilfearten, wie die Zerlegung im Atlas) sind es 2,8 von 4,3 Mio. EUR [R]. Der Vorbericht nennt
   dagegen die Entgelte als maßgeblichen Grund (S. 80).
3. Der größte Einzelposten sind die stationären Hilfen zur Erziehung mit 268 Fällen und 24,5 Mio. EUR Aufwand (S. 645).
4. Seit 2016 hat sich der Aufwand der zehn Hilfearten von 13,1 auf 37,3 Mio. EUR (Ist 2025) fast verdreifacht. Bis 2020 trugen
   mehr Fälle und höhere Kosten je Fall je etwa die Hälfte, seit 2020 allein die Kosten je Fall [R]. Die Ansätze lagen in fünf von
   sieben Jahren unter dem Ist, 2025 um 15 % (Abschnitt 1.1).
5. Je Einwohner stieg der Aufwand der zehn Hilfearten von 70 EUR (2016) auf 206 EUR (Ist 2025); die Kosten je Fall der großen
   Hilfearten sind in sich stimmig, auffällig sind die ambulante Eingliederungshilfe, die Inobhutnahmen und die UMA-Kennzahl
   (Abschnitt 1.2).
6. Von zwölf geprüften Aussagen der Verwaltung sind sieben bestätigt und fünf teilweise zutreffend (Abschnitt 8). Beim Abgleich mit dem Landesrecht widerspricht das Produktblatt der UMA dem eigenen Wirkungskreis nach
   § 1 Abs. 3 KJHG-LSA (S. 649).
7. Im Vergleich der Nachbarkreise plant der Saalekreis 2027 für Hilfen an junge Menschen 249 EUR je Einwohner, so viel wie
   Anhalt-Bitterfeld (252 EUR) und weit weniger als Mansfeld-Südharz (428 EUR); vom Ergebnis 2025 zum Ansatz 2027 steigt er um
   25 %, stärker als Anhalt-Bitterfeld (+13 %), schwächer als Mansfeld-Südharz (+31 %) (Abschnitt 1.3) [R].

## 1 Teilhaushalt 07 Jugend (gesamt)

Der Zuschussbedarf des Teilhaushalts steigt 2027 um 4,1 Mio. EUR auf 74,0 Mio. EUR (Vorjahr 69,9 Mio. EUR, +6 %; S. 623).
Den Anstieg tragen zu 85 % zwei Produkte, die Hilfen zur Erziehung mit 2,5 Mio. EUR mehr (S. 648) und die Eingliederungshilfe
mit 997 TEUR mehr (S. 660) [R]. Bis 2030 steigt der Zuschussbedarf laut Finanzplanung auf 85,0 Mio. EUR (+15 %), zu vier Fünfteln
durch die Hilfen zur Erziehung (S. 623, 648) [R]. Auffällig [Muster]: Die Erträge sinken 2027 um 1,8 Mio. EUR auf 69,8 Mio. EUR,
obwohl die Aufwendungen um 2,4 Mio. EUR auf 143,8 Mio. EUR steigen; der Rückgang liegt vor allem bei der Kindertagesbetreuung,
deren Erträge um 1,9 Mio. EUR sinken (S. 623, 631) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Der Zuschuss im Budget 07 erhöht sich zum Vorjahr um 3.893,0 TEUR.“ (S. 74).
- *Zahlen:* Laut Tabelle des Vorberichts steigt der Zuschuss des Budgets ohne Querbudgets von 59.520,6 TEUR (2026) auf
  63.413,6 TEUR (2027) (S. 74); die Aussage ist rechnerisch stimmig [R]. Mit Personal, Abschreibungen und interner
  Leistungsverrechnung steigt der Zuschussbedarf des Teilhaushalts um 4,1 Mio. EUR (S. 623), also um 233 TEUR mehr [R].
- *Bewertung:* **bestätigt**. Richtung und Größenordnung stimmen; der Unterschied kommt aus den Querbudgets.

*Einstufung:* Alle 17 Produkte sind laut Produktblatt „100 % Pflichtaufgabe“ (z. B. S. 644). T5 stuft 13 davon als Pflicht ohne
Spielraum und vier als Pflicht mit gestaltbarem Umfang ein, nämlich 36231, 36251, 36311 und 36321 [E].
Tabellen: TABELLEN T1 (Teilhaushalt) und T2 (Produkte; die Summe der 17 Produkte stimmt in jedem Jahr auf den Cent).

## 1.1 Entwicklung seit 2016, Treffsicherheit der Planung und Entscheidungsspur 2024–2027

Der Zuschussbedarf des Jugendamts (Teilbudget 07 ohne Querbudgets) ist von 32,9 Mio. EUR im Ist 2019 auf 52,4 Mio. EUR im Ist
2025 gestiegen (+59 %; REG_2021_Entwurf_HH_Plan_Textfassung S. 60, S. 74) [R]; für 2027 sind 63,4 Mio. EUR veranschlagt (S. 74).
Den Anstieg treiben die zehn Hilfearten der Hilfen zur Erziehung, der Eingliederungshilfe, der Hilfen für junge Volljährige und der
Inobhutnahmen. Ihr Aufwand hat sich von 13,1 Mio. EUR im Ist 2016 auf 37,3 Mio. EUR im Ist 2025 fast verdreifacht
(REG_2020_HH_Plan_Textfassung S. 57–60, S. 645–658) [R]. Von 2016 bis 2020 kamen 6,0 Mio. EUR des Mehraufwands aus mehr Fällen und
5,8 Mio. EUR aus höheren Kosten je Fall, von 2020 bis 2025 kamen 12,5 Mio. EUR aus den Kosten je Fall, während die Fälle in der
Summe gleich blieben [R]. Der größte Posten sind die stationären Hilfen zur Erziehung mit 171 Fällen und 6,4 Mio. EUR im Ist 2016
und 247 Fällen und 19,3 Mio. EUR im Ist 2025; der Aufwand je Fall hat sich von 3.145 auf 6.525 EUR im Monat mehr als verdoppelt [R].
Gegenläufig sinken seit 2021 die ambulanten Hilfen zur Erziehung von 333 auf 265 Fälle und seit 2020 die stationären
Eingliederungshilfen von 39 auf 31 Fälle (REG_2025_Beschluss_HH_Plan_Teil_I S. 72, 73; S. 645, 658). Auffällig [Muster]: Die
Ansätze für die zehn Hilfearten lagen in fünf von sieben Jahren unter dem Ist, 2024 um 9 % und 2025 um 15 %; der Zuschuss des
Teilbudgets lag 2022 und 2023 unter, 2024 und 2025 je 5 % über dem Ansatz [R].

**Ansatz im Plan des Jahres und Ist**

<!-- VORJAHRE:planist -->
![Jugendhilfe: Ansatz im Plan des Jahres und Ist](out/grafiken/plan_ist_jugendhilfe.svg)

Mio. EUR. Ansatz = Ansatz im Haushaltsplan des jeweiligen Jahres (Planstand in TABELLEN_VORJAHRE V1), Ist = Rechnungsergebnis laut
späterem Plan. Hilfen = Summe der zehn Hilfearten (HzE ambulant, stationär, Pflege; junge Volljährige ambulant, stationär,
Pflege; Inobhutnahmen in Einrichtungen und Pflegefamilien; Eingliederungshilfe ambulant und stationär) [R].

| Jahr | Ansatz Hilfen | Ist Hilfen | Abweichung | Ansatz Zuschuss TB 07 | Ist Zuschuss TB 07 | Abweichung |
|---:|---:|---:|---:|---:|---:|---:|
| 2019 | 17,2 | 21,6 | +25 % | – | 32,9 |  |
| 2020 | 21,1 | 24,9 | +18 % | – | 36,2 |  |
| 2021 | 25,0 | 27,5 | +10 % | 39,3 | 39,1 | ±0 % |
| 2022 | 28,2 | 27,3 | −3 % | 41,6 | 39,1 | −6 % |
| 2023 | 29,9 | 29,3 | −2 % | 44,0 | 42,7 | −3 % |
| 2024 | 29,3 | 31,8 | +9 % | 43,8 | 46,0 | +5 % |
| 2025 | 32,4 | 37,3 | +15 % | 49,8 | 52,4 | +5 % |
| 2026 | 37,6 | – |  | 56,3 | – |  |
| 2027 | 46,6 | – |  | 63,4 | – |  |

Belege: Ansätze Hilfen REG_2020_HH_Plan_Textfassung, REG_2021_Entwurf_HH_Plan_Textfassung, REG_2024_Beschluss_HH_Plan_Kurzfassung, REG_2025_Beschluss_HH_Plan_Teil_I, raw/text/2022_plan.txt (Teilextrakt), raw/text/2023_plan.txt (Teilextrakt) und für 2026/2027 die Produktblätter HH2026_T1 S. 653–666 und HH2027_T1 S. 645–658; Ist Hilfen wie TABELLEN_VORJAHRE V2. Zuschuss Teilbudget 07: 2021: Ansatz REG_2021_Entwurf_HH_Plan_Textfassung S. 60; 2022: Ansatz raw/text/2022_plan.txt (Teilextrakt) S. 59; 2023: Ansatz raw/text/2023_plan.txt (Teilextrakt) S. 58; 2024: Ansatz REG_2024_Beschluss_HH_Plan_Kurzfassung S. 63; 2025: Ansatz REG_2025_Beschluss_HH_Plan_Teil_I S. 65; 2026: Ansatz HH2026_T1 S. 69; 2027: Ansatz HH2027_T1 S. 74; Ist 2019: REG_2021_Entwurf_HH_Plan_Textfassung S. 60; 2020: raw/text/2022_plan.txt (Teilextrakt) S. 59; 2021: raw/text/2023_plan.txt (Teilextrakt) S. 58; 2022: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 63; 2023: REG_2025_Beschluss_HH_Plan_Teil_I S. 65; 2024: HH2026_T1 S. 69; 2025: HH2027_T1 S. 74. Der Zuschuss 2019/2020 hat keinen vergleichbaren Ansatz, weil HH 2020 nur den „Teilabschluss“ ausweist (V4).
<!-- /VORJAHRE -->

**Entscheidungsspur 2024–2027** (E-013): Für 2025 beschloss der Kreistag einen Zuschuss von 49,8 Mio. EUR
(REG_2025_Beschluss_HH_Plan_Teil_I S. 65). Der 1. Nachtrag 2025 erhöhte ihn um 1,5 Mio. EUR auf 51,3 Mio. EUR
(REG_2025_NT1_HH_Plan_Lesefassung S. 12), darin 2,0 Mio. EUR mehr für die stationäre Heimerziehung (HH2026_T1 S. 76); das Ist
lag mit 52,4 Mio. EUR noch 1,1 Mio. EUR darüber (S. 74) [R]. Für 2026 beschloss der Kreistag 56,3 Mio. EUR (HH2026_T1 S. 69),
der 1. Nachtrag 2026 erhöhte um 3,2 Mio. EUR auf 59,5 Mio. EUR, davon 1,9 Mio. EUR für die Hilfen zur Erziehung und 730 TEUR für
die Eingliederungshilfe (HH2026_NT1 S. 12). Der Plan 2027 übernimmt den Nachtragsstand für 2026 (S. 74). Für die zehn Hilfearten
sah die Finanzplanung des Plans 2026 im Jahr 2027 38,2 Mio. EUR vor (HH2026_T1 S. 653–666), der Plan 2027 veranschlagt
46,6 Mio. EUR, 22 % mehr (S. 645–658) [R]. Die Ansätze wurden damit Jahr für Jahr nach oben an das Ist angepasst, und in beiden
Jahren 2025 und 2026 war ein Nachtrag nötig.

<!-- VORJAHRE:spur -->
TEUR; Hilfen = Summe der zehn Hilfearten, HH 2026 nach Produktblättern; Ist = Rechnungsergebnis laut späterem Plan.

| Plan (Planstand) | Größe | 2024 | 2025 | 2026 | 2027 | Beleg |
|---|---|---:|---:|---:|---:|---|
| HH2024 (Beschluss) | Hilfen | 29.315 |  |  |  | REG_2024_Beschluss_HH_Plan_Kurzfassung S. 69, S. 70 |
| HH2025 (Beschluss) | Hilfen | 29.200 | 32.365 |  |  | REG_2025_Beschluss_HH_Plan_Teil_I S. 72, S. 73 |
| HH2026 (Beschluss) | Hilfen | 31.798 (Ist) | 33.465 | 37.615 | 38.227 (FP) | HH2026_T1 S. 653, S. 660, S. 663, S. 666 |
| HH2027 (Vorlage) | Hilfen | 31.828 (Ist) | 37.269 (Ist) | 42.525 | 46.565 | HH2027_T1 S. 645, S. 652, S. 655, S. 658, S. 81 |
| HH2024 (Beschluss) | Zuschuss Teilbudget 07 | 43.754 |  |  |  | REG_2024_Beschluss_HH_Plan_Kurzfassung S. 63 |
| HH2025 (Beschluss) | Zuschuss Teilbudget 07 | 43.673 | 49.792 |  |  | REG_2025_Beschluss_HH_Plan_Teil_I S. 65 |
| HH2025 (Nachtrag 1) | Zuschuss Teilbudget 07 |  | 51.322 |  |  | REG_2025_NT1_HH_Plan_Lesefassung S. 12 |
| HH2026 (Beschluss) | Zuschuss Teilbudget 07 | 46.028 (Ist) | 51.319 | 56.311 |  | HH2026_T1 S. 69 |
| HH2026 (Nachtrag 1) | Zuschuss Teilbudget 07 |  |  | 59.521 |  | HH2026_NT1 S. 12 |
| HH2027 (Vorlage) | Zuschuss Teilbudget 07 |  | 52.381 (Ist) | 59.521 | 63.414 | HH2027_T1 S. 74 |
<!-- /VORJAHRE -->

*Faktencheck:* Die Aussage, solide Planansätze seien für die Hilfeprodukte nicht möglich (S. 79), steht seit dem Plan 2022 in
jedem Vorbericht (z. B. REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70); Abschnitt 2 prüft sie jetzt gegen die Vorjahre.

*Datenlage:* Die Hilfearten-Tabelle des Vorberichts gibt es in jedem Plan seit 2020 mit vier Ist- und zwei Planjahren. Seit 2021
zählen die Fälle die im Monat laufenden Hilfen statt des Stichtags am Monatsende (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70);
Zeitvergleiche über 2020/2021 enthalten diesen Bruch. Weichen Pläne beim gleichen Ist-Jahr voneinander ab, gilt der jüngste; die
Abweichungen stehen in Abschnitt 12 und TABELLEN_VORJAHRE V3.

## 1.2 Je Einwohner und je Fall: Normierung und Plausibilität

Je Einwohner hat sich der Aufwand der zehn Hilfearten von 70 EUR im Ist 2016 auf 206 EUR im Ist 2025 fast verdreifacht; der
Zuschussbedarf des Teilbudgets 07 (ohne Querbudgets) stieg von 179 EUR (Ist 2019) auf 289 EUR (Ist 2025) und soll 2027 355 EUR
erreichen [R]. Die Einwohnerzahl sank in dieser Zeit nur leicht, von 185.951 auf 181.327 (−2 %; raw/text/2023_plan.txt
(Teilextrakt) S. 31, S. 36) [R]; der Anstieg je Einwohner kommt also fast vollständig aus den Ausgaben. Treiber sind die Kosten je
Fall: Ein Monat stationärer Hilfe zur Erziehung kostete im Ist 2016 3.145 EUR, im Ist 2025 6.525 EUR, das sind rund 78.300 EUR je
Fall und Jahr (REG_2020_HH_Plan_Textfassung S. 57, S. 645) [R]. Die Prüfung nach fünf Regeln (Kleinzahl, gegenläufige Sprünge,
Rangfolge stationär vor Pflege und ambulant, Stetigkeit, Planbezug) ergibt für die vier großen Hilfearten (Hilfen zur Erziehung
ambulant, stationär, Vollzeitpflege; Eingliederungshilfe stationär) stimmige Werte: Stationär ist in jedem Jahr teurer als Pflege und
ambulant, die Kosten je Fall steigen 2020 bis 2025 um 3 bis 13 % im Jahr, im Mittel aller zehn Hilfearten um 11 % [R].

Auffällig [Muster] sind vier Punkte. Erstens steigt die ambulante Eingliederungshilfe je Fall seit 2020 um 19 % im Jahr (722 auf
1.692 EUR im Monat), und der Ansatz 2027 setzt mit 2.258 EUR noch einmal 16 % im Jahr darauf (REG_2025_Beschluss_HH_Plan_Teil_I S. 73,
S. 658) [R]; der Grund ist im Plan nicht genannt (Frage). Zweitens taugen die Kosten je Inobhutnahme in Einrichtungen nicht als Preis:
Sie schwanken zwischen 1.813 und 9.715 EUR und bewegen sich in fünf von neun Jahren gegen die Fallzahl, weil der Aufwand eher an der
Dauer der Inobhutnahmen hängt als an ihrer Zahl (TABELLEN_NORMIERUNG N4) [R]. Drittens kostet ein Monat ambulanter Hilfe zur
Erziehung seit 2021 mehr als ein Monat Vollzeitpflege, vorher weniger; der Wechsel fällt mit der neuen Zählweise und mit sinkenden
ambulanten Fallzahlen zusammen (333 auf 265; REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70, S. 645) [R]. Viertens passen bei den UMA
Grundzahlen und Kennzahl nicht zusammen (S. 649): Aus 4.449.506 EUR für 65 Hilfen ergeben sich für das Ergebnis 2025 5.704 EUR je
Hilfe und Monat, gedruckt sind 4.704 EUR, genau 1.000 EUR weniger [R]. 2025 kosteten 12 Inobhutnahmen 496.676 EUR, also 41.390 EUR
je Inobhutnahme gegen 11.932 EUR bei 70 Inobhutnahmen im Ist 2024 (HH2026_T1 S. 657) [R]. Für das Jahr 2026 plante der Plan 2026 66
Hilfen und 75 Inobhutnahmen, der Plan 2027 nennt für dasselbe Jahr 55 und 25, jeweils mit unveränderten Beträgen (HH2026_T1 S. 657,
S. 649). Für den Kreishaushalt sind die UMA-Werte kaum relevant, weil das Land erstattet: 2025 kamen 4.809.851,70 EUR vom Land, das
Produkt schloss mit −313.965,27 EUR (S. 650, 651).

<!-- NORMIERUNG -->
| Jahr | Einwohner | Zehn Hilfearten je Einwohner | Zuschuss Teilbudget 07 (ohne Querbudgets) je Einwohner |
|---|---:|---:|---:|
| 2016 | 185.951 | 70 € | – |
| 2019 | 183.815 | 117 € | 179 € |
| 2020 | 183.434 | 136 € | 198 € |
| 2023 | 183.974 | 159 € | 232 € |
| 2024 | 182.451 | 174 € | 252 € |
| 2025 | 181.327 | 206 € | 289 € |
| 2026 Plan | 179.789 | 237 € | 331 € |
| 2027 Plan | 178.534 | 261 € | 355 € |

| Hilfeart | je Fall 2016 → 2025 | je Jahr 2020–25 | Einstufung |
|---|---|---:|---|
| HzE ambulant | 739 → 1.777 € je Monat | +13 % | plausibel |
| HzE stationär | 3.145 → 6.525 € je Monat | +7 % | plausibel |
| Vollzeitpflege Minderjährige | 868 → 1.603 € je Monat | +8 % | plausibel |
| Junge Volljährige ambulant | 546 → 1.204 € je Monat | +10 % | nicht belastbar (Kleinzahl) – P1 Kleinzahl; P2 2020 (+19 % je Fall, −21 % Fälle); 2023 (+32 % je Fall, −17 % Fälle) |
| Junge Volljährige stationär | 2.534 → 5.050 € je Monat | +3 % | nicht belastbar (Kleinzahl) – P1 Kleinzahl |
| Junge Volljährige Vollzeitpflege | 983 → 1.396 € je Monat | +7 % | nicht belastbar (Kleinzahl) – P1 Kleinzahl |
| Inobhutnahmen Einrichtung | 1.813 → 8.164 € je Fall | +23 % | auffällig – P2 2019 (−31 % je Fall, +13 % Fälle); 2020 (−26 % je Fall, +52 % Fälle); 2021 (+28 % je Fall, −46 % Fälle); 2024 (+91 % je Fall, −32 % Fälle); 2025 (−16 % je Fall, +82 % Fälle); P4 +23 % je Jahr (Mittel +11 %) |
| Inobhutnahmen Pflegefamilie | 1.662 → 2.414 € je Fall | +16 % | nicht belastbar (Kleinzahl) – P1 Kleinzahl; P2 2017 (+30 % je Fall, −62 % Fälle); 2021 (−53 % je Fall, +67 % Fälle) |
| Eingliederungshilfe ambulant | 622 → 1.692 € je Monat | +19 % | auffällig – P5 Ansatz 2027 +16 % je Jahr |
| Eingliederungshilfe stationär | 5.522 → 8.323 € je Monat | +3 % | plausibel |

2025 = Ergebnis laut HH 2027 (Vorlage), Jahresabschluss 2025 liegt noch nicht vor. Tabellen, Prüfregeln und Belege: [TABELLEN_NORMIERUNG.md](TABELLEN_NORMIERUNG.md) N1–N6 [R].
<!-- /NORMIERUNG -->

*Fragen an das Jugendamt:* Was treibt die Kosten je Fall der ambulanten Eingliederungshilfe? Wie lange dauern Inobhutnahmen im
Mittel, und zählt die Fallzahl Zugänge oder laufende Fälle? Ist die UMA-Kennzahl 2025 (4.704 EUR) ein Druckfehler für 5.704 EUR,
und warum sanken die UMA-Inobhutnahmen 2025 von 70 auf 12, ihr Aufwand aber nur um 41 % (835.260 auf 496.676 EUR) [R]?

*Datenlage:* Die Einwohnerzahl steht in jedem Plan in der Tabelle „Entwicklung der Verschuldung“; alle Pläne nennen für dasselbe
Ist-Jahr dieselbe Zahl. Für 2022 und 2023 steht in den Plänen 2025 bis 2027 derselbe Wert (183.974), der Plan 2025 nennt ihn mit
„Stand 31.12.2022“ (REG_2025_Beschluss_HH_Plan_Teil_I S. 5, S. 30); 2023 ist also vermutlich fortgeschrieben. Nicht möglich waren
der Zuschuss je Einwohner unter 21 Jahren und der Vergleich mit Landes- und Bundeswerten: Die Altersgliederung und die
Kinder- und Jugendhilfestatistik (Statistisches Landesamt Sachsen-Anhalt, Destatis) liegen nicht im Repo, und die Statistikseiten
sind aus der Cloud gesperrt. Mit einem Download über Christians Rechner lässt sich beides nachholen (TABELLEN_NORMIERUNG N2, N6).

## 1.3 Vergleich Nachbarkreise

<!-- NACHBARKREISE -->
*Worum es geht:* Wie steht der Saalekreis bei den Hilfen zur Erziehung, der Hilfe für junge Volljährige, der Inobhutnahme und der Eingliederungshilfe für seelisch behinderte Kinder im Vergleich zu den Nachbarkreisen da? Grundlage sind die öffentlichen Haushaltspläne der Kreise, gleich abgegrenzt und auf die Einwohnerzahl umgerechnet.

**Kernaussage:** Je Einwohner plant der Saalekreis 2027 für Hilfen an junge Menschen 249 Euro ein, so viel wie Anhalt-Bitterfeld (252 €) und weit weniger als Mansfeld-Südharz (428 €). Vom Ergebnis 2025 zum Ansatz 2027 steigt er um 25 %, stärker als in Anhalt-Bitterfeld (+13 %), schwächer als in Mansfeld-Südharz (+31 %). [R]

![Hilfen für junge Menschen je Einwohner, Ansatz 2027](out/grafiken/nachbarkreise_je_einwohner.svg)

![Steigerung zum Vorjahr in %](out/grafiken/nachbarkreise_steigerung.svg)

<details><summary>Weitere Details</summary>

| Kreis | Ist | Ansatz 2026 | Ansatz 2027 | je Einwohner 2027 | zum Vorjahr 2025 / 2026 / 2027 |
|---|---:|---:|---:|---:|---|
| Saalekreis | 2025: 36,3 Mio. € | 41,3 Mio. € | 45,4 Mio. € | 249 € | +18 % / +14 % / +10 % |
| Anhalt-Bitterfeld | 2025: 34,2 Mio. € | 31,6 Mio. € | 38,6 Mio. € | 252 € | – / −8 % / +22 % |
| Burgenlandkreis | 2024: 33,7 Mio. € | 40,9 Mio. € | 40,8 Mio. € ¹ | 235 € | +9 % / +11 % / ±0 % |
| Mansfeld-Südharz | 2025: 42,0 Mio. € | 49,5 Mio. € | 55,2 Mio. € | 428 € | +2 % / +18 % / +12 % |

¹ Finanzplanung aus dem Haushalt 2026; ein Entwurf 2027 ist nicht veröffentlicht.

Heimerziehung (§ 34) je Einwohner, Ansatz 2027 [R]: Saalekreis 134 € (HH2027_T1 S. 645), Anhalt-Bitterfeld 135 € (ABI_HH2027_Teil-3 S. 2297), Burgenlandkreis 119 € (BLK_HH2026_Entwurf S. 518), Mansfeld-Südharz 189 € (MSH_HH2027_Entwurf_Teil-I S. 659). Burgenlandkreis: Ansatz 2026.

Fallzahlen: Nur der Saalekreis nennt sie im Haushalt (247 stationäre Fälle 2025, 268 im Plan 2027; S. 645). Mansfeld-Südharz nennt nur einen Anteil an den 0- bis 18-Jährigen (2,09 % Ist 2025, Plan 1,00 %; MSH_HH2027_Entwurf_Teil-I S. 280), Anhalt-Bitterfeld zählt im Jugendhilfebericht junge Menschen im Jahr (522 stationäre Hilfen 2025; ABI_2026_Jugendhilfebericht S. 28), der Burgenlandkreis verzichtet auf Kennzahlen (BLK_HH2026_Entwurf S. 25). Ein Vergleich der Kosten je Fall ist deshalb nicht belastbar.

Gegenprobe amtliche Statistik 2024 (Einzel- und Gruppenhilfen, weiter abgegrenzt; StaLA 6K501 Tab. 6.4 S. 68) je Einwohner [R]: Saalekreis 229 €, Anhalt-Bitterfeld 258 €, Burgenlandkreis 272 €, Mansfeld-Südharz 395 €, Mittel der 11 Landkreise 288 €. Auch dort liegt Mansfeld-Südharz weit vorn und der Saalekreis am unteren Ende.

Abgrenzung, Einwohner, Belege je Konto und alle Jahre: [TABELLEN_NACHBARKREISE.md](TABELLEN_NACHBARKREISE.md).

</details>
<!-- /NACHBARKREISE -->

## 2 Hilfen zur Erziehung (36331)

Der Zuschussbedarf der Hilfen zur Erziehung steigt 2027 um 2,5 Mio. EUR auf 34,6 Mio. EUR (Vorjahr 32,1 Mio. EUR, +8 %; S. 648).
Den Anstieg tragen vor allem die stationären Hilfen nach § 34 SGB VIII mit 268 statt 242 Fällen und 2,0 Mio. EUR mehr Aufwand
sowie die ambulanten Hilfen, deren Aufwand je Fall um 13 % auf 2.062 EUR im Monat und deren Aufwand um 700 TEUR steigt (S. 645).
Gegenläufig sinkt die Zahl der Kinder in Vollzeitpflege von 247 auf 218; die Entlastung von rechnerisch 545 TEUR wird durch
höhere Kosten je Pflegekind fast aufgezehrt, sodass der Aufwand nur um 90 TEUR steigt (S. 645) [R]. Bis 2030 steigt der
Zuschussbedarf laut Finanzplanung auf 43,4 Mio. EUR (+25 %), weil der Aufwand je stationärer Hilfe bei gleichbleibend 268 Fällen
auf 10.009 EUR im Monat wächst (S. 645, 648). Langfristig sind die stationären Hilfen der Kostentreiber: Seit 2016 stiegen die Fälle
um 45 % und der Aufwand je Fall um 107 %; von den 12,9 Mio. EUR Mehraufwand bis 2025 gehen 8,5 Mio. EUR auf die Kosten je Fall
zurück (REG_2020_HH_Plan_Textfassung S. 57, S. 645) [R]. Die ambulanten Hilfen haben heute weniger Fälle als 2016 (265 statt 290),
kosten aber je Fall 2,4-mal so viel (1.777 statt 739 EUR im Monat) [R]. Auffällig [Muster]: Der Aufwand je stationärer Hilfe sinkt 2027 leicht von 7.758 auf
7.618 EUR im Monat, nachdem er vom Ergebnis 2025 zum Ansatz 2026 um 19 % gestiegen war (S. 645) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Wie bereits in den letzten Jahren ist es zum jetzigen Zeitpunkt nicht möglich, für die Produkte
  36321, 36331, 36341, 36342 und 36343 solide Planansätze zu bilden.“ (S. 79).
- *Zahlen:* Die Tabelle des Vorberichts weist für diese fünf Produkte ohne Querbudgets einen Anstieg um 3.687.900 EUR auf
  43.597.100 EUR aus, davon 2.426.900 EUR bei den Hilfen zur Erziehung (S. 79). In den Vorjahren lagen die Ansätze der Hilfen zur
  Erziehung im Plan des Jahres oft deutlich neben dem Ist, bei den stationären Hilfen 2019 bis 2021 um 17 % bis 39 % zu niedrig, 2024
  um 13 % und 2025 um 16 % zu niedrig (TABELLEN_VORJAHRE V5) [R].
- *Bewertung:* **bestätigt**. Die Vorjahre zeigen, dass die Ansätze das Ist regelmäßig verfehlen, meist nach unten (Abschnitt 1.1).

- *Aussage der Verwaltung:* „Hier tragen die stetig steigenden Kosten für Fachleistungsstunden und Tagessätze maßgeblich zur
  Ausgabenentwicklung bei.“ (S. 80).
- *Zahlen:* Der Aufwand der SGB-VIII-Hilfearten steigt 2027 um 4,0 Mio. EUR; davon gehen rechnerisch 3,2 Mio. EUR auf mehr Fälle
  und 848 TEUR auf höhere Kosten je Fall zurück, ohne UMA sind es 2,4 Mio. EUR und 1,6 Mio. EUR (S. 645–658) [R]. Bei den UMA
  ist der Mengeneffekt von 766 TEUR rein rechnerisch: Der Plan setzt 11 Fälle mehr bei gleichem Aufwand an (S. 649). Mit
  Unterhaltsvorschuss und Kita-Elternbeiträgen steigt der Aufwand um 4,3 Mio. EUR, davon 2,8 Mio. EUR Mengen- und 1,5 Mio. EUR
  Preiseffekt (S. 625, 628) [R]; das ist die Summe der Zerlegungstabelle im Atlas (TABELLEN T4). Vom Ergebnis
  2025 zum Ansatz 2026 lag der Preiseffekt dagegen bei 4,9 Mio. EUR [R].
- *Bewertung:* **teilweise**. Die Preise treiben vor allem den Sprung im Ansatz 2026; im Schritt auf 2027 überwiegt die Fallzahl.

- *Aussage der Verwaltung:* „Insbesondere im Bereich der stationären Hilfen wirken sich zudem die gestiegenen Lebenshaltungskosten
  aus.“ (S. 80).
- *Zahlen:* Der Aufwand je stationärer Hilfe zur Erziehung liegt 2027 mit 7.618 EUR im Monat um 17 % über dem Ergebnis 2025
  (6.525 EUR), sinkt aber gegenüber dem Ansatz 2026 (7.758 EUR) (S. 645) [R]. Bei den stationären Hilfen für junge Volljährige
  sinkt er 2027 von 7.306 auf 6.864 EUR (S. 652).
- *Bewertung:* **teilweise**. Gegenüber dem Ist 2025 sichtbar, im Schritt vom Ansatz 2026 auf 2027 nicht.

- *Aussage der Verwaltung:* „Darüber hinaus ist wieder ein erhöhter Hilfebedarf bei den ambulanten und stationären Hilfen zur
  Erziehung erkennbar.“ (S. 80).
- *Zahlen:* Die stationären Hilfen steigen von 242 auf 268 Fälle (+11 %), die ambulanten Hilfen sinken von 284 auf 280 (−1 %)
  (S. 645) [R]. Gegenüber dem Ergebnis 2025 steigen beide, stationär von 247 und ambulant von 265 Fällen (S. 645).
- *Bewertung:* **teilweise**. Für die stationären Hilfen bestätigt, für die ambulanten nur gegenüber dem Ist 2025.

Tabellen: TABELLEN T3 (Hilfearten mit Fallzahl und Aufwand je Fall), T4 (Mengen- und Preiseffekt) und T6 (Vorbericht S. 81).


**Fälle und Aufwand je Fall** (Ist 2016 bis Finanzplanung 2030)

#### Stationäre Hilfen zur Erziehung

<!-- ZEITREIHE:HzE-stat -->
![Stationäre Hilfen zur Erziehung (§ 34 SGB VIII): Fälle und Aufwand je Fall](out/grafiken/HzE-stat.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 170,74 | 172,83 | 195,92 | 211,99 | 232,84 | 249 | 238,34 | 233,50 | 231 | 247 | 242 | 268 | 268 | 268 | 268 |
| Veränderung zum Vorjahr |  | +1 % | +13 % | +8 % | +10 % | +7 % | −4 % | −2 % | −1 % | +7 % | −2 % | +11 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 6.445 | 7.073 | 9.071 | 10.370 | 12.886 | 14.209 | 13.892 | 15.033 | 16.324 | 19.339 | 22.530 | 24.500 | 26.630 | 29.250 | 32.190 |
| Aufwand EUR je Fall und Monat [R] | 3.145 | 3.410 | 3.858 | 4.077 | 4.612 | 4.755 | 4.857 | 5.365 | 5.889 | 6.525 | 7.758 | 7.618 | 8.280 | 9.095 | 10.009 |
| Veränderung zum Vorjahr |  | +8 % | +13 % | +6 % | +13 % | +3 % | +2 % | +10 % | +10 % | +11 % | +19 % | −2 % | +9 % | +10 % | +10 % |

*Stationäre Hilfen zur Erziehung (§ 34 SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 57; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 65; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 69; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 645. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

#### Ambulante Hilfen zur Erziehung

<!-- ZEITREIHE:HzE-amb -->
![Ambulante Hilfen zur Erziehung: Fälle und Aufwand je Fall](out/grafiken/HzE-amb.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 290,34 | 278,66 | 296,33 | 320,50 | 332,08 | 333,09 | 288,91 | 276,25 | 249 | 265 | 284 | 280 | 280 | 280 | 280 |
| Veränderung zum Vorjahr |  | −4 % | +6 % | +8 % | +4 % | +0 % | −13 % | −4 % | −10 % | +6 % | +7 % | −1 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 2.576 | 2.499 | 2.678 | 3.363 | 3.874 | 4.684 | 4.167 | 4.676 | 4.669 | 5.650 | 6.228 | 6.928 | 6.952 | 6.976 | 7.003 |
| Aufwand EUR je Fall und Monat [R] | 739 | 747 | 753 | 874 | 972 | 1.172 | 1.202 | 1.411 | 1.563 | 1.777 | 1.827 | 2.062 | 2.069 | 2.076 | 2.084 |
| Veränderung zum Vorjahr |  | +1 % | +1 % | +16 % | +11 % | +21 % | +3 % | +17 % | +11 % | +14 % | +3 % | +13 % | +0 % | +0 % | +0 % |

*Ambulante Hilfen zur Erziehung.* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 57; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 65; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 69; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 645. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

#### Vollzeitpflege Minderjährige

<!-- ZEITREIHE:HzE-pfl -->
![Vollzeitpflege Minderjährige (§ 33 SGB VIII): Fälle und Aufwand je Fall](out/grafiken/HzE-pfl.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 214,42 | 224,50 | 226,59 | 224,25 | 226,25 | 241,58 | 248,50 | 250 | 231 | 225 | 247 | 218 | 218 | 218 | 218 |
| Veränderung zum Vorjahr |  | +5 % | +1 % | −1 % | +1 % | +7 % | +3 % | +1 % | −8 % | −3 % | +10 % | −12 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 2.233 | 2.546 | 2.646 | 2.786 | 2.963 | 3.125 | 3.400 | 3.593 | 3.458 | 4.328 | 4.302 | 4.392 | 4.570 | 4.757 | 4.952 |
| Aufwand EUR je Fall und Monat [R] | 868 | 945 | 973 | 1.035 | 1.091 | 1.078 | 1.140 | 1.198 | 1.247 | 1.603 | 1.451 | 1.679 | 1.747 | 1.818 | 1.893 |
| Veränderung zum Vorjahr |  | +9 % | +3 % | +6 % | +5 % | −1 % | +6 % | +5 % | +4 % | +29 % | −9 % | +16 % | +4 % | +4 % | +4 % |

*Vollzeitpflege Minderjährige (§ 33 SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 57; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 65; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 69; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 645. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

## 3 Eingliederungshilfe für seelisch behinderte Kinder und Jugendliche (36343)

Der Zuschussbedarf der Eingliederungshilfe nach § 35a SGB VIII steigt 2027 um 997 TEUR auf 8,5 Mio. EUR (Vorjahr 7,5 Mio. EUR,
+13 %; S. 660). Den Anstieg tragen die ambulanten Hilfen mit 155 statt 132 Fällen (+17 %) und 670 TEUR mehr Aufwand sowie die
stationären Hilfen, bei denen trotz 29 statt 31 Fällen der Aufwand je Fall um 17 % auf 10.273 EUR im Monat und der Aufwand um
300 TEUR steigt (S. 658) [R]. Bis 2030 bleibt der Zuschussbedarf laut Finanzplanung fast unverändert bei 8,5 Mio. EUR (+1 %), weil
beide Hilfearten mit dem Betrag von 2027 fortgeschrieben werden (S. 658, 660) [R]. Auffällig [Muster]: Dafür sinken die geplanten
Fallzahlen bis 2030 auf 150 ambulante und 25 stationäre Hilfen, und der Aufwand je stationärer Hilfe steigt auf 11.917 EUR im
Monat, während der Vorbericht steigende Fallzahlen und Anträge nennt (S. 658, 80). Langfristig hat sich die ambulante
Eingliederungshilfe von 53 Fällen und 392 TEUR im Ist 2016 auf 135 Fälle und 2,7 Mio. EUR im Ist 2025 entwickelt; die stationäre
stieg bis 2020 auf 39 Fälle und sinkt seitdem auf 31 (REG_2020_HH_Plan_Textfassung S. 60, REG_2025_Beschluss_HH_Plan_Teil_I S. 73,
S. 658) [R]. Das Ist der ambulanten lag 2024 und 2025 um 55 % und 52 % über dem Ansatz, das der stationären um 6 % und 15 %
darunter (TABELLEN_VORJAHRE V5) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Bei den Eingliederungshilfen ist festzustellen, dass das Jugendamt (Fachteam Eingliederungshilfe
  (EGH)) zunehmend als Ausfallbürge für die Überlastungen in bestehenden Regelsystemen, insbesondere im Schulbereich, fungiert.“
  (S. 80).
- *Zahlen:* Die ambulanten Eingliederungshilfen steigen von 132 auf 155 Fälle und von 3,5 Mio. EUR auf 4,2 Mio. EUR Aufwand
  (S. 658). Eine Aufschlüsselung nach Schulbegleitung enthält der Plan nicht.
- *Bewertung:* **bestätigt**. Die Zahlen passen in Richtung und Größe; die Ursache selbst zeigt der Plan nicht.


**Fälle und Aufwand je Fall** (Ist 2016 bis Finanzplanung 2030)

#### Eingliederungshilfe ambulant

<!-- ZEITREIHE:EGH-amb -->
![Eingliederungshilfe ambulant (§ 35a SGB VIII): Fälle und Aufwand je Fall](out/grafiken/EGH-amb.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 52,50 | 51 | 75 | 94,33 | 96,67 | 96,83 | 101,33 | 120,67 | 122 | 135 | 132 | 155 | 155 | 150 | 150 |
| Veränderung zum Vorjahr |  | −3 % | +47 % | +26 % | +2 % | +0 % | +5 % | +19 % | +1 % | +11 % | −2 % | +17 % | ±0 % | −3 % | ±0 % |
| Aufwand in TEUR | 392 | 445 | 721 | 949 | 837 | 1.078 | 1.222 | 1.604 | 2.164 | 2.741 | 3.530 | 4.200 | 4.200 | 4.200 | 4.200 |
| Aufwand EUR je Fall und Monat [R] | 622 | 728 | 801 | 838 | 722 | 928 | 1.005 | 1.108 | 1.478 | 1.692 | 2.229 | 2.258 | 2.258 | 2.333 | 2.333 |
| Veränderung zum Vorjahr |  | +17 % | +10 % | +5 % | −14 % | +29 % | +8 % | +10 % | +33 % | +14 % | +32 % | +1 % | ±0 % | +3 % | ±0 % |

*Eingliederungshilfe ambulant (§ 35a SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 60; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 66; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 73; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 658. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

#### Eingliederungshilfe stationär

<!-- ZEITREIHE:EGH-stat -->
![Eingliederungshilfe stationär (§ 35a SGB VIII): Fälle und Aufwand je Fall](out/grafiken/EGH-stat.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 15,75 | 21,67 | 27,75 | 37,25 | 38,67 | 38,51 | 37,25 | 34,09 | 35 | 31 | 31 | 29 | 26 | 25 | 25 |
| Veränderung zum Vorjahr |  | +38 % | +28 % | +34 % | +4 % | −0 % | −3 % | −8 % | +3 % | −11 % | ±0 % | −6 % | −10 % | −4 % | ±0 % |
| Aufwand in TEUR | 1.044 | 1.642 | 1.931 | 3.170 | 3.272 | 3.418 | 3.406 | 3.160 | 3.435 | 3.096 | 3.275 | 3.575 | 3.575 | 3.575 | 3.575 |
| Aufwand EUR je Fall und Monat [R] | 5.522 | 6.315 | 5.798 | 7.092 | 7.051 | 7.397 | 7.619 | 7.724 | 8.179 | 8.323 | 8.804 | 10.273 | 11.458 | 11.917 | 11.917 |
| Veränderung zum Vorjahr |  | +14 % | −8 % | +22 % | −1 % | +5 % | +3 % | +1 % | +6 % | +2 % | +6 % | +17 % | +12 % | +4 % | ±0 % |

*Eingliederungshilfe stationär (§ 35a SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 60; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 66; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 73; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 658. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

## 4 Junge Volljährige, Inobhutnahmen und UMA (36341, 36342, 36332)

Der Zuschussbedarf der drei Produkte steigt 2027 um 335 TEUR auf 3,7 Mio. EUR (+10 %; S. 651, 654, 657) [R]. Den Anstieg tragen
die stationären Hilfen für junge Volljährige mit 19 statt 15 Fällen und 250 TEUR mehr Aufwand (S. 652) und die Inobhutnahmen in
Einrichtungen, deren Aufwand bei gleichbleibend 100 Fällen um 150 TEUR auf 900 TEUR steigt (S. 655). Gegenläufig sinken die
ambulanten Hilfen für junge Volljährige von 22 auf 19 Fälle und um 110 TEUR auf 260 TEUR (S. 652). Bis 2030 steigt der
Zuschussbedarf laut Finanzplanung nur auf 3,8 Mio. EUR (+4 %), weil die meisten Beträge auf dem Stand von 2027 bleiben (S. 651,
654, 657) [R]. Auffällig [Muster]: Bei den unbegleiteten minderjährigen Ausländern (UMA) steigt die Fallzahl von 55 auf 66, Aufwand
(4,2 Mio. EUR) und Kennzahl (6.330 EUR je Fall und Monat) bleiben aber gleich; mit 66 Fällen ergäben sich 5,0 Mio. EUR, also 20 %
mehr als veranschlagt (S. 649) [R]. Langfristig haben sich die stationären Hilfen für junge Volljährige von 3 Fällen und 96 TEUR
im Ist 2016 auf 15 Fälle und 909 TEUR im Ist 2025 entwickelt, zu zwei Dritteln durch mehr Fälle (REG_2020_HH_Plan_Textfassung S. 58,
S. 652) [R]. Die Inobhutnahmen in Einrichtungen schwanken stark, zwischen 38 und 117 im Jahr; ihr Ansatz lag 2025 bei 350 TEUR, das
Ist bei 727 TEUR (REG_2025_Beschluss_HH_Plan_Teil_I S. 72, S. 655) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die Planansätze für 2027 wurden trotz sinkender Fallzahlen nicht verändert.“ (S. 81).
- *Zahlen:* Der Aufwand bleibt 2027 mit 4,2 Mio. EUR auf dem Stand von 2026 (S. 649). Die UMA-Hilfen sanken von 74 Fällen im Ist
  2024 (HH2026_T1 S. 657) auf 65 im Ergebnis 2025 (S. 649), −12 % [R]. Das Produktblatt plant aber 66 Fälle für 2027 nach 55 im
  Ansatz 2026 (S. 649).
- *Bewertung:* **teilweise**. Der unveränderte Ansatz und sinkende Fallzahlen bis 2025 sind belegt; die geplante Fallzahl 2027
  steigt dagegen wieder.

- *Aussage der Verwaltung:* „Die entstehenden Kosten für die Leistungen der Jugendhilfe für die UMA (inkl. Volljähriger) und auch
  die Dolmetscherkosten werden vom Land erstattet.“ (S. 81).
- *Zahlen:* Das Land erstattet 2027 4,9 Mio. EUR bei 5,1 Mio. EUR Aufwand; beim Landkreis bleibt ein Zuschussbedarf von 125 TEUR
  (S. 650, 651).
- *Bewertung:* **bestätigt**. Die Erstattung deckt den Aufwand bis auf einen kleinen Rest.


**Fälle und Aufwand je Fall** (Ist 2016 bis Finanzplanung 2030; UMA ab Ist 2024)

#### Junge Volljährige ambulant

<!-- ZEITREIHE:JV-amb -->
![Junge Volljährige ambulant (§ 41 SGB VIII): Fälle und Aufwand je Fall](out/grafiken/JV-amb.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 9,83 | 12,08 | 17,25 | 18,25 | 14,33 | 28,50 | 25,25 | 20,92 | 24 | 19 | 22 | 19 | 19 | 19 | 19 |
| Veränderung zum Vorjahr |  | +23 % | +43 % | +6 % | −21 % | +99 % | −11 % | −17 % | +15 % | −21 % | +16 % | −14 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 64 | 92 | 136 | 137 | 128 | 279 | 247 | 269 | 318 | 274 | 370 | 260 | 310 | 310 | 310 |
| Aufwand EUR je Fall und Monat [R] | 546 | 631 | 655 | 626 | 744 | 816 | 815 | 1.073 | 1.105 | 1.204 | 1.402 | 1.140 | 1.360 | 1.360 | 1.360 |
| Veränderung zum Vorjahr |  | +16 % | +4 % | −4 % | +19 % | +10 % | −0 % | +32 % | +3 % | +9 % | +16 % | −19 % | +19 % | ±0 % | ±0 % |

*Junge Volljährige ambulant (§ 41 SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 58; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 66; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 69; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 652. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

#### Junge Volljährige stationär

<!-- ZEITREIHE:JV-stat -->
![Junge Volljährige stationär (§ 41 SGB VIII): Fälle und Aufwand je Fall](out/grafiken/JV-stat.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 3,16 | 6,09 | 4,75 | 6,41 | 7,75 | 6,67 | 14,25 | 7,83 | 13 | 15 | 15 | 19 | 19 | 19 | 19 |
| Veränderung zum Vorjahr |  | +93 % | −22 % | +35 % | +21 % | −14 % | +114 % | −45 % | +66 % | +15 % | ±0 % | +27 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 96 | 211 | 173 | 282 | 406 | 334 | 683 | 420 | 754 | 909 | 1.315 | 1.565 | 1.565 | 1.565 | 1.565 |
| Aufwand EUR je Fall und Monat [R] | 2.534 | 2.890 | 3.028 | 3.664 | 4.369 | 4.174 | 3.995 | 4.471 | 4.833 | 5.050 | 7.306 | 6.864 | 6.864 | 6.864 | 6.864 |
| Veränderung zum Vorjahr |  | +14 % | +5 % | +21 % | +19 % | −4 % | −4 % | +12 % | +8 % | +4 % | +45 % | −6 % | ±0 % | ±0 % | ±0 % |

*Junge Volljährige stationär (§ 41 SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 58; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 66; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 69; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 652. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

#### Junge Volljährige in Vollzeitpflege

<!-- ZEITREIHE:JV-pfl -->
![Junge Volljährige in Vollzeitpflege: Fälle und Aufwand je Fall](out/grafiken/JV-pfl.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 8,42 | 12,42 | 12,83 | 16,92 | 15,50 | 12 | 11,75 | 11,33 | 11 | 10 | 9 | 9 | 9 | 9 | 9 |
| Veränderung zum Vorjahr |  | +48 % | +3 % | +32 % | −8 % | −23 % | −2 % | −4 % | −3 % | −9 % | −10 % | ±0 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 99 | 148 | 156 | 212 | 188 | 149 | 164 | 172 | 163 | 168 | 175 | 195 | 205 | 215 | 225 |
| Aufwand EUR je Fall und Monat [R] | 983 | 995 | 1.016 | 1.043 | 1.013 | 1.035 | 1.160 | 1.265 | 1.232 | 1.396 | 1.620 | 1.806 | 1.898 | 1.991 | 2.083 |
| Veränderung zum Vorjahr |  | +1 % | +2 % | +3 % | −3 % | +2 % | +12 % | +9 % | −3 % | +13 % | +16 % | +11 % | +5 % | +5 % | +5 % |

*Junge Volljährige in Vollzeitpflege.* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 58; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 66; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 69; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 652. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Bis 2020 zählen die Fälle zum Stichtag Monatsende, ab 2021 die im Monat laufenden Hilfen (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70). Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt).
<!-- /ZEITREIHE -->

#### Inobhutnahmen in Einrichtungen

<!-- ZEITREIHE:IO-einr -->
![Inobhutnahmen in Einrichtungen (§ 42 SGB VIII): Fälle und Aufwand je Fall](out/grafiken/IO-einr.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Inobhutnahmen im Jahr (kumuliert) | 38 | 46 | 68 | 77 | 117 | 63 | 47 | 72 | 49 | 89 | 100 | 100 | 100 | 100 | 100 |
| Veränderung zum Vorjahr |  | +21 % | +48 % | +13 % | +52 % | −46 % | −25 % | +53 % | −32 % | +82 % | +12 % | ±0 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 69 | 227 | 382 | 298 | 333 | 229 | 150 | 366 | 476 | 727 | 750 | 900 | 900 | 900 | 900 |
| Aufwand EUR je Inobhutnahme [R] | 1.813 | 4.926 | 5.618 | 3.877 | 2.850 | 3.641 | 3.191 | 5.081 | 9.715 | 8.164 | 7.500 | 9.000 | 9.000 | 9.000 | 9.000 |
| Veränderung zum Vorjahr |  | +172 % | +14 % | −31 % | −26 % | +28 % | −12 % | +59 % | +91 % | −16 % | −8 % | +20 % | ±0 % | ±0 % | ±0 % |

*Inobhutnahmen in Einrichtungen (§ 42 SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 59; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 66; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 655. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt). Inobhutnahmen werden im Jahr kumuliert gezählt; Aufwand je Fall gilt je Inobhutnahme.
<!-- /ZEITREIHE -->

#### Inobhutnahmen in Pflegefamilien

<!-- ZEITREIHE:IO-pfl -->
![Inobhutnahmen in Pflegefamilien (§ 42 SGB VIII): Fälle und Aufwand je Fall](out/grafiken/IO-pfl.svg)

| | 2016 Ist | 2017 Ist | 2018 Ist | 2019 Ist | 2020 Ist | 2021 Ist | 2022 Ist | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Inobhutnahmen im Jahr (kumuliert) | 24 | 9 | 9 | 15 | 6 | 10 | 10 | 16 | 23 | 15 | 16 | 11 | 11 | 11 | 11 |
| Veränderung zum Vorjahr |  | −62 % | ±0 % | +67 % | −60 % | +67 % | ±0 % | +60 % | +44 % | −35 % | +7 % | −31 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 40 | 20 | 10 | 18 | 7 | 5 | 14 | 33 | 67 | 36 | 50 | 50 | 50 | 50 | 50 |
| Aufwand EUR je Inobhutnahme [R] | 1.662 | 2.167 | 1.111 | 1.187 | 1.133 | 530 | 1.390 | 2.083 | 2.915 | 2.414 | 3.125 | 4.545 | 4.545 | 4.545 | 4.545 |
| Veränderung zum Vorjahr |  | +30 % | −49 % | +7 % | −4 % | −53 % | +162 % | +50 % | +40 % | −17 % | +29 % | +45 % | ±0 % | ±0 % | ±0 % |

*Inobhutnahmen in Pflegefamilien (§ 42 SGB VIII).* Belege: 2016: REG_2020_HH_Plan_Textfassung S. 59; 2017: raw/text/2022_plan.txt (Teilextrakt) S. 66; 2018: raw/text/2023_plan.txt (Teilextrakt) S. 64; 2019: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 70; 2020–2022: REG_2025_Beschluss_HH_Plan_Teil_I S. 72; 2023–2024: HH2027_T1 S. 81; 2025–2030: HH2027_T1 S. 655. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt). Inobhutnahmen werden im Jahr kumuliert gezählt; Aufwand je Fall gilt je Inobhutnahme.
<!-- /ZEITREIHE -->

#### Hilfen für UMA

<!-- ZEITREIHE:UMA-hilfe -->
![Hilfen für unbegleitete minderjährige Ausländer (UMA): Fälle und Aufwand je Fall](out/grafiken/UMA-hilfe.svg)

| | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Jahresdurchschnitt | 74 | 65 | 55 | 66 | 66 | 66 | 66 |
| Veränderung zum Vorjahr |  | −12 % | −15 % | +20 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 3.572 | 4.450 | 4.180 | 4.180 | 4.180 | 4.180 | 4.180 |
| Aufwand EUR je Fall und Monat [R] | 4.022 | 5.704 | 6.333 | 5.278 | 5.278 | 5.278 | 5.278 |
| Veränderung zum Vorjahr |  | +42 % | +11 % | −17 % | ±0 % | ±0 % | ±0 % |

*Hilfen für unbegleitete minderjährige Ausländer (UMA).* Belege: 2024: HH2026_T1 S. 657; 2025–2030: HH2027_T1 S. 649. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt). Die gedruckte Kennzahl bleibt bei 66 statt 55 Fällen gleich; der Aufwand passt dazu nicht (S. 649; Prüfbefund).
<!-- /ZEITREIHE -->

#### Inobhutnahmen UMA

<!-- ZEITREIHE:UMA-io -->
![Inobhutnahmen UMA: Fälle und Aufwand je Fall](out/grafiken/UMA-io.svg)

| | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Inobhutnahmen im Jahr (kumuliert) | 70 | 12 | 25 | 25 | 25 | 25 | 25 |
| Veränderung zum Vorjahr |  | −83 % | +108 % | ±0 % | ±0 % | ±0 % | ±0 % |
| Aufwand in TEUR | 835 | 497 | 540 | 540 | 540 | 540 | 540 |
| Aufwand EUR je Inobhutnahme [R] | 11.932 | 41.390 | 21.600 | 21.600 | 21.600 | 21.600 | 21.600 |
| Veränderung zum Vorjahr |  | +247 % | −48 % | ±0 % | ±0 % | ±0 % | ±0 % |

*Inobhutnahmen UMA.* Belege: 2024: HH2026_T1 S. 657; 2025–2030: HH2027_T1 S. 649. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt). Inobhutnahmen werden im Jahr kumuliert gezählt; Aufwand je Fall gilt je Inobhutnahme.
<!-- /ZEITREIHE -->

## 5 Kindertagesbetreuung (36111)

Der Zuschussbedarf der Kindertagesbetreuung steigt 2027 um 331 TEUR auf 17,8 Mio. EUR (Vorjahr 17,5 Mio. EUR, +2 %; S. 631).
Den Anstieg tragen vor allem die Erstattung von Elternbeiträgen, die bei gleich vielen Kindern (1.350) um 250 TEUR auf 2,3 Mio. EUR
steigt (S. 628), und der Wegfall der Landeszuweisung nach § 13a KiFöG von 300 TEUR (S. 629). Gegenläufig sinkt die Weitergabe an
die Gemeinden um 307 TEUR auf 39,3 Mio. EUR und damit stärker als die laufenden Landeszuweisungen, die um 143 TEUR auf 43,1 Mio. EUR
sinken (S. 629, 630) [R]. Bis 2030 steigt der Zuschussbedarf laut Finanzplanung auf 19,4 Mio. EUR (+9 %; S. 631) [R]. Auffällig
[Muster]: Für 2029 und 2030 nennt das Produktblatt 1.400 Kinder, der Vorbericht 1.350, bei gleichem Betrag von 2,3 Mio. EUR; nur die
Fassung des Vorberichts ist mit 1.716 EUR je Kind in sich stimmig (S. 628, 76) [R]. Langfristig stieg die eigene Zahlung des
Kreises an die Kita-Träger nach § 12a KiFöG von 10,3 Mio. EUR im Ist 2018 auf 13,4 Mio. EUR im Ist 2024 (+31 %); für 2027 ergibt sich
aus den Konten ein Ansatz von 14,1 Mio. EUR (Tabelle unten, Abgleich mit dem Landesrecht) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die Planansätze für die Erstattung der Elternbeiträge mussten auch für 2027 erhöht werden.“ (S. 76).
- *Zahlen:* Die Erstattung steigt von 2,1 Mio. EUR auf 2,3 Mio. EUR, je Kind von 1.530 auf 1.716 EUR im Jahr (S. 628) [R].
- *Bewertung:* **bestätigt**. Der Anstieg ist ein reiner Preiseffekt bei gleicher Kinderzahl.

- *Aussage der Verwaltung:* „Dennoch fallen die Planansätze für das Jahr 2027 in beiden Bereichen geringer aus.“ (S. 76).
- *Zahlen:* Die Zuweisungen des Landes sinken von 43,2 Mio. EUR auf 43,1 Mio. EUR, die Weitergabe an die Gemeinden von 39,6 Mio. EUR
  auf 39,3 Mio. EUR (S. 629, 630).
- *Bewertung:* **bestätigt**. Beide Ansätze sinken leicht, wie beschrieben.


**Fälle und Aufwand je Fall** (Ist 2023 bis Finanzplanung 2030)

#### Erstattung von Elternbeiträgen

<!-- ZEITREIHE:Kita-EB -->
![Kita: Erstattung von Elternbeiträgen: Fälle und Aufwand je Fall](out/grafiken/Kita-EB.svg)

| | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Kinder im Jahresdurchschnitt | 1.280 | 1.310 | 1.371 | 1.350 | 1.350 | 1.350 | 1.400 | 1.400 |
| Veränderung zum Vorjahr |  | +2 % | +5 % | −2 % | ±0 % | ±0 % | +4 % | ±0 % |
| Aufwand in TEUR | 1.451 | 1.674 | 1.836 | 2.066 | 2.316 | 2.316 | 2.316 | 2.316 |
| Aufwand EUR je Fall und Jahr [R] | 1.134 | 1.278 | 1.339 | 1.530 | 1.716 | 1.716 | 1.654 | 1.654 |
| Veränderung zum Vorjahr |  | +13 % | +5 % | +14 % | +12 % | ±0 % | −4 % | ±0 % |

*Kita: Erstattung von Elternbeiträgen.* Belege: 2023–2024: HH2027_T1 S. 76; 2025–2030: HH2027_T1 S. 628. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt). Für 2029 und 2030 nennt das Produktblatt 1.400 Kinder, der Vorbericht 1.350 bei gleichem Betrag (S. 628, 76; Prüfbefund).
<!-- /ZEITREIHE -->

## 6 Unterhaltsvorschuss (34111)

Der Zuschussbedarf für den Unterhaltsvorschuss sinkt 2027 um 118 TEUR auf 3,3 Mio. EUR (−4 %; S. 627) [R]. Die Leistungen bleiben
mit 9,8 Mio. EUR auf dem Stand von 2026, bei 2.417 statt 2.525 Fällen im Monatsdurchschnitt (S. 625) [R]. Bis 2030 steigen die
Leistungen laut Finanzplanung auf 12,3 Mio. EUR und der Zuschussbedarf auf 3,8 Mio. EUR (+18 %; S. 625, 627) [R]. Auffällig
[Muster]: Der Anstieg bis 2030 kommt fast ganz aus dem Aufwand je Fall (+21 %), die Fallzahl steigt nur um 3 % (S. 625) [R].

**Faktencheck** (Abgleich mit dem Vorbericht)

- *Aussage der Verwaltung:* „Die Zahl der Leistungsberechtigten nach dem Unterhaltsvorschussgesetz (UhVorschG) ändert sich in den
  Jahren nur geringfügig.“ (S. 75).
- *Zahlen:* Die Zahlfälle liegen bei 28.380 im Ergebnis 2025, 30.300 im Ansatz 2026 und 29.000 im Ansatz 2027 (S. 625); die
  Schwankung beträgt höchstens 7 % [R].
- *Bewertung:* **bestätigt**. Die Fallzahl bewegt sich in einem engen Rahmen.

- *Aussage der Verwaltung:* „Für die Haushaltsplanung 2027 ist keine weitere Anpassung vorgesehen.“ (S. 75).
- *Zahlen:* Die Leistungen bleiben 2027 wie 2026 bei 9,8 Mio. EUR, steigen laut Finanzplanung aber bis 2030 auf 12,3 Mio. EUR
  (+25 %; S. 625) [R].
- *Bewertung:* **teilweise**. Für 2027 bestätigt; die Steigerung ab 2028 erläutert der Text nicht.

**Abgleich mit dem Landesrecht: Lastenteilung Land und Kreis**

- *Vorgabe:* Der Kreis trägt 30 % der Geldleistungen (§ 23 Abs. 2 FamBeFöG LSA); 70 % der Rückgriffseinnahmen nach § 7 UVG gehen
  an das Land (§ 24 Abs. 1). Die Kreis-Nettolast ist damit 30 % der Leistungen abzüglich 30 % der Rückgriffe (docs/06, A-14).
  Der Vorbericht äußert sich zur Lastenteilung nicht.
- *Zahlen:* 2027 stehen 9,8 Mio. EUR Leistungen, 6,7 Mio. EUR Kostenerstattung vom Land, 2,3 Mio. EUR Rückgriff nach § 7 UVG und
  800 TEUR Erstattung an das Land im Plan (S. 626, 627). Das Land trägt damit 69 % der Leistungen, 126 TEUR weniger als 70 % [R].
  An das Land gehen 35 % des gebuchten Rückgriffs statt 70 %, also 810 TEUR weniger [R]. Nach der gesetzlichen Formel trägt der
  Kreis 2027 2,3 Mio. EUR, nach den Planansätzen 1,6 Mio. EUR, also 684 TEUR weniger [R]. Der Rückgriff ist als Anordnungssoll
  geplant (S. 74), und der Plan bucht zugleich Wertberichtigungen und Niederschlagungen von 1,2 Mio. EUR (S. 627). Im Ergebnis 2025
  gingen 730 TEUR an das Land, 79 % des gebuchten Rückgriffs von 919 TEUR (S. 626, 627) [R]. Die Zahlen deuten darauf hin, dass sich
  die Erstattung an das Land nach den tatsächlich eingegangenen Beträgen richtet; der Plan sagt das nicht.
- *Bewertung:* **teilweise**. Der Landesanteil an den Leistungen liegt nahe an 70 %. Die Teilung des Rückgriffs lässt sich aus dem
  Plan nicht nachvollziehen, und die geplante Kreis-Nettolast liegt um 684 TEUR unter der gesetzlichen Formel.

Auffällig [Muster]: Der Plan rechnet ab 2026 mit 2,3 bis 2,8 Mio. EUR Rückgriff im Jahr; im Ergebnis 2025 waren es 919 TEUR
(S. 74). Die Jahre 2025 bis 2030 stehen in TABELLEN T12.


**Fälle und Aufwand je Fall** (Ist 2023 bis Finanzplanung 2030)

#### Unterhaltsvorschuss

<!-- ZEITREIHE:UVG -->
![Unterhaltsvorschuss: Fälle und Aufwand je Fall](out/grafiken/UVG.svg)

| | 2023 Ist | 2024 Ist | 2025 Ist | 2026 Plan | 2027 Plan | 2028 FP | 2029 FP | 2030 FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fälle im Monatsdurchschnitt | 2.487 | 2.477 | 2.365 | 2.525 | 2.417 | 2.458 | 2.500 | 2.500 |
| Veränderung zum Vorjahr |  | −0 % | −5 % | +7 % | −4 % | +2 % | +2 % | ±0 % |
| Aufwand in TEUR | 8.054 | 9.604 | 9.352 | 9.800 | 9.800 | 10.920 | 11.575 | 12.270 |
| Aufwand EUR je Fall und Jahr [R] | 3.238 | 3.877 | 3.955 | 3.881 | 4.055 | 4.442 | 4.630 | 4.908 |
| Veränderung zum Vorjahr |  | +20 % | +2 % | −2 % | +4 % | +10 % | +4 % | +6 % |

*Unterhaltsvorschuss.* Belege: 2023–2024: HH2027_T1 S. 74; 2025–2030: HH2027_T1 S. 625. Ist = Ergebnis, Plan = Ansatz, FP = Finanzplanung. Aufwand je Fall ist eine Rechnung aus Aufwand und Fallzahl [R]. Farbe in der Grafik: Veränderung zum Vorjahr aus Sicht des Kreishaushalts (blau sinkt, orange gestrichelt steigt). Fälle im Monatsdurchschnitt = Zahlfälle ÷ 12; Aufwand je Fall wie im Plan je Jahr (S. 74).
<!-- /ZEITREIHE -->

## 7 Personal des Jugendamts

Der Personalaufwand des ganzen Teilhaushalts 07 steigt 2027 um 317 TEUR auf 11,2 Mio. EUR (+3 %; S. 623) bei unverändert 135,933
Soll-Stellen (S. 222–248). Der Anstieg kommt damit aus den Kosten je Stelle; die Detailanalyse liegt bei T4. Bis 2030 steigt der
Personalaufwand laut Finanzplanung auf 11,5 Mio. EUR (+3 %; S. 623) [R]. Auffällig [Muster]: Am 30.06.2026 waren 125,273 Stellen
besetzt, 10,660 Stellen oder 8 % weniger als im Soll 2027, mit den größten Lücken bei den Hilfen zur Erziehung (2,292), der
Beistandschaft (1,588) und der Eingliederungshilfe (1,417) (S. 222–248) [R].

*Abgrenzung:* Gezählt ist der ganze Teilhaushalt 07 (Zeile 10, S. 623) einschließlich des Produkts 36363, das keinem Amt
zugeordnet ist und 2027 einen Personalaufwand von 60 TEUR hat (S. 673). Für das Amt 07 ohne dieses Produkt, wie bei T4, sind es
11,1 Mio. EUR (Produktblätter S. 626–675) [R].

*Faktencheck:* **keine Aussage**. Der Vorbericht erläutert den Personalaufwand nur für das gesamte Personalbudget (S. 37).

## 8 Faktencheck im Überblick

Die Blöcke stehen bei den Einheiten oben. Die Bewertung vergleicht nur Aussage und Planzahlen; ob eine genannte Ursache stimmt, lässt
sich aus dem Plan nicht prüfen.

| Aussage der Verwaltung (Kurzfassung) | Seite | Bewertung |
|---|---|---|
| Zuschuss im Budget 07 steigt um 3.893,0 TEUR | S. 74 | bestätigt |
| Solide Planansätze für fünf Hilfeprodukte nicht möglich | S. 79 | bestätigt (Vorjahre) |
| Steigende Fachleistungsstunden und Tagessätze maßgeblich | S. 80 | teilweise |
| Lebenshaltungskosten wirken bei stationären Hilfen | S. 80 | teilweise |
| Erhöhter Hilfebedarf ambulant und stationär | S. 80 | teilweise |
| Jugendamt als Ausfallbürge im Schulbereich | S. 80 | bestätigt |
| UMA: Ansätze trotz sinkender Fallzahlen unverändert | S. 81 | teilweise |
| UMA-Kosten werden vom Land erstattet | S. 81 | bestätigt |
| Erstattung der Elternbeiträge erhöht | S. 76 | bestätigt |
| Kita-Zuweisungen in beiden Bereichen geringer | S. 76 | bestätigt |
| Unterhaltsvorschuss: Berechtigte ändern sich nur geringfügig | S. 75 | bestätigt |
| Unterhaltsvorschuss: keine weitere Anpassung 2027 | S. 75 | teilweise |
| Personal des Jugendamts | – | keine Aussage |
| Landesrecht: Kreisanteil an der Förderung der Jugendarbeit 38 % (§ 31 KJHG-LSA) | S. 77 | bestätigt |
| Landesrecht: Kreispauschalen nach § 12a KiFöG, Steigerung um 3,5 % angenommen | S. 76 | teilweise |
| Landesrecht: UMA (36332) als Pflichtaufgabe im übertragenen Wirkungskreis (§ 1 Abs. 3 KJHG-LSA) | S. 649 | widersprüchlich |
| Landesrecht: Unterhaltsvorschuss, Lastenteilung 30/70 (§§ 23, 24 FamBeFöG LSA); keine Aussage im Vorbericht | S. 626–627 | teilweise |

### Abgleich mit dem Landesrecht

Die Vorgaben stammen aus `docs/06_RECHTSGRUNDLAGEN.md`, Abschnitt B.1; Thread R hat den Wortlaut am amtlichen Text geprüft.

**Förderung der Jugendarbeit nach § 31 KJHG-LSA (36251, 36311)**

- *Vorgabe:* Die Landeszuweisung für Fachkräfte und Maßnahmen nach §§ 11 bis 14 SGB VIII setzt eine Beteiligung des Kreises von
  mindestens 30 % und eine beschlossene Jugendhilfeplanung voraus (§ 31 Abs. 3 KJHG-LSA).
- *Aussage der Verwaltung:* „Der Eigenanteil des Landkreises liegt wie in den Vorjahren bei 38 v. H.“ (S. 77).
- *Zahlen:* Für die geförderten Projekte plant der Landkreis 2027 Projektkosten von 1.185,0 TEUR und einen Eigenanteil von
  450,0 TEUR (S. 85). Davon entfallen 1.050,0 TEUR Projektkosten und 399,0 TEUR Eigenanteil auf die Jugendarbeit (36251) und
  135,0 TEUR und 51,0 TEUR auf die Jugendsozialarbeit (36311) (S. 96). Der Eigenanteil beträgt damit 38 %; die Mindestbeteiligung
  von 30 % entspräche 356 TEUR, der Plan liegt rund 95 TEUR darüber [R]. Ob eine beschlossene Jugendhilfeplanung vorliegt, steht
  nicht im Plan.
- *Bewertung:* **bestätigt**. Der Anteil liegt über der gesetzlichen Mindestbeteiligung; die zweite Voraussetzung lässt sich aus dem
  Plan nicht prüfen.

**Kreispauschalen nach § 12a KiFöG (36111)**

- *Vorgabe:* Der Kreis zahlt aus eigenen Mitteln Pauschalen je Kind, seit 01.01.2019 monatlich 129,13 EUR für Kinder unter
  3 Jahren, 76,37 EUR bis zum Schuleintritt und 35,09 EUR für Schulkinder, jährlich an die Tarifentwicklung angepasst
  (§ 12a Abs. 1 bis 3 KiFöG).
- *Aussage der Verwaltung:* „Bei den Landkreiszuweisungen nach § 12 KiFöG wurde auf Basis der für 2026 gezahlten Beträge eine
  Steigerung um 3,5 v. H. angenommen.“ (S. 76).
- *Zahlen:* Die Pauschalen 2026 betragen 163,40 EUR, 96,64 EUR und 44,40 EUR je Kind und Monat (S. 76). Das sind in allen drei
  Stufen 27 % mehr als die Ausgangswerte von 2019 [R]; von 2025 auf 2026 stiegen sie um 4 % (S. 76). Ein eigenes Konto für die
  Pauschalen gibt es im Produkt 36111 nicht. Der Kreisanteil lässt sich aber aus den Konten ableiten: Zahlungen an die Träger
  (531207, 531700, 531809) abzüglich der Landeszuweisung (414107). Für die Ansätze 2025 und 2026 trifft diese Rechnung die Tabelle
  „Landkreiszuweisung § 12a KiFöG“ des Vorberichts 2026 auf den Euro (HH2026_T1 S. 72, 637, 638) [R]. Für 2027 ergibt sie
  14,1 Mio. EUR, 346 TEUR oder 2 % weniger als der Ansatz 2026 von 14,4 Mio. EUR (S. 629, 630) [R]. Bei 3,5 % Steigerung entspricht
  das gezahlten Beträgen 2026 von rund 13,6 Mio. EUR, 6 % unter dem Ansatz 2026 und 2 % über dem Ist 2024 von 13,4 Mio. EUR
  (HH2026_T1 S. 72) [R]. Die gezahlten Beträge 2026 selbst nennt der Plan nicht.
- *Bewertung:* **teilweise**. Der Ansatz 2027 lässt sich jetzt aus den Konten nachrechnen und ist mit dem Ist der Vorjahre
  vereinbar. Ob 3,5 % auf die tatsächlich gezahlten Beträge 2026 zutreffen, zeigt der Plan nicht. Seit 2021 stiegen die Zahlungen
  langsamer als die Pauschalen (Ist 2021 bis 2024: +12 %, Pauschale unter 3 Jahren: +11 %, Ansatz 2027 gegen Ist 2024: +5 %, Pauschale
  bis 2026: +7 %), was zu sinkenden Kinderzahlen passt (REG_2025_Beschluss_HH_Plan_Teil_I S. 67, 68) [R].

<!-- VORJAHRE:kita -->
| Mio. EUR | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Ansatz im Plan des Jahres |  |  |  |  | 12,56 | 12,70 |  | 14,10 | 14,45 | 14,10 |
| Ist | 10,26 | 11,10 | 11,67 | 12,00 | 12,00 | 12,86 | 13,42 |  |  |  |

Belege: Ist 2018: raw/text/2023_plan.txt (Teilextrakt) S. 60; 2019: raw/text/2023_plan.txt (Teilextrakt) S. 60; 2020: raw/text/2023_plan.txt (Teilextrakt) S. 60; 2021: REG_2025_Beschluss_HH_Plan_Teil_I S. 68; 2022: HH2026_T1 S. 72; 2023: HH2026_T1 S. 72; 2024: HH2026_T1 S. 72. Ansatz 2022: raw/text/2022_plan.txt (Teilextrakt) S. 62; 2023: raw/text/2023_plan.txt (Teilextrakt) S. 60; 2025: REG_2025_Beschluss_HH_Plan_Teil_I S. 68; 2026: HH2026_T1 S. 72; 2027: HH2027_T1 S. 629/630 [R].
<!-- /VORJAHRE -->

**Wirkungskreis der Jugendhilfe nach § 1 Abs. 3 KJHG-LSA (36332)**

- *Vorgabe:* „Die Aufgaben der örtlichen Träger der öffentlichen Jugendhilfe werden als Pflichtaufgabe des eigenen Wirkungskreises
  durch das Jugendamt wahrgenommen“ (§ 1 Abs. 3 KJHG-LSA). Das gilt auch für die vorläufige Inobhutnahme unbegleiteter
  Minderjähriger nach § 42a SGB VIII.
- *Aussage der Verwaltung:* „100% Pflichtaufgabe im übertragenen Wirkungskreis“ (S. 649, Produkt 36332).
- *Zahlen:* Die übrigen 14 SGB-VIII-Produkte des Teilhaushalts führen den eigenen Wirkungskreis (S. 628–672). Übertragen sind
  außerdem der Unterhaltsvorschuss (34111, S. 625) und das Produkt 36371 (S. 674), die nicht nach SGB VIII laufen. Auf die
  Beträge wirkt sich die Einstufung nicht aus; das Land erstattet die UMA-Kosten (S. 81).
- *Bewertung:* **widersprüchlich**. Das Produktblatt 36332 nennt den übertragenen Wirkungskreis, das Landesrecht den eigenen. Die
  Einstufung von T5 (übertragen, nach S. 649) sollte angepasst werden.

## 9 Finanzierung: Bezug zur Kreisumlage und Ergänzungszuweisung

Die Kreisumlage bringt 2027 123,7 Mio. EUR (S. 765); der Zuschussbedarf der Jugendhilfe entspricht rechnerisch 60 % davon, die
Kindertagesbetreuung allein 14 % [R]. Dazu erhält der Landkreis die besondere Ergänzungszuweisung „Hilfe zur Erziehung“ nach § 9 FAG
von 10,5 Mio. EUR, die im Teilhaushalt 10 steht (S. 765). Bis 2030 wächst diese Zuweisung laut Finanzplanung nur um 140 TEUR, der
Zuschussbedarf der Hilfen zur Erziehung dagegen um 8,7 Mio. EUR (S. 765, 648) [R]. Der Vergleich mit der Kreisumlage zeigt nur die
Größenordnung, denn die Kreisumlage deckt den Bedarf des Landkreises insgesamt und ist keiner Aufgabe zugeordnet (§ 99 Abs. 3 KVG LSA).
Das Jahr 2025 fehlt im Vergleich, weil die Kreisumlage dort durch den Sondereffekt Leuna verzerrt ist (S. 29; Thread T7).

## 10 Rechtlicher Rahmen (knapp, aus `docs/06_RECHTSGRUNDLAGEN.md`)

Nur was zum Lesen der Zahlen nötig ist (E-014). ✔ bedeutet, dass Thread R den Wortlaut am amtlichen Text geprüft hat, ○ ist noch offen.
- Hilfen zur Erziehung (§ 27 SGB VIII ✔), Eingliederungshilfe (§ 35a ✔), Hilfen für junge Volljährige (§ 41 ✔), Inobhutnahmen
  (§§ 42, 42a ✔) und Kindertagesbetreuung (§ 24 ✔) sind Rechtsansprüche. Art und Umfang richten sich nach dem Bedarf im Einzelfall.
  Die Fallzahl ist daher nicht frei planbar; gestaltbar sind vor allem die Entgelte mit den Trägern (§§ 78a ff. SGB VIII ○) und die
  Steuerung im Einzelfall.
- § 79 Abs. 3 SGB VIII ✔ verlangt eine dem Bedarf entsprechende Zahl von Fachkräften und ein Verfahren zur Personalbemessung.
- Die Ergänzungszuweisung nach § 9 FAG ✔ ist nicht zweckgebunden (§ 6 FAG ✔). Ihre Beträge sind im Gesetz nur bis 2026 festgelegt;
  für 2027 plant der Landkreis mit vorläufigen Zahlen, ein Übergangs-FAG ist angekündigt (S. 27).
- Die Kreisumlage wird erhoben, soweit die sonstigen Erträge den Bedarf nicht decken (§ 99 Abs. 3 KVG LSA ✔).

## 11 Einschätzung [KI]

Dieser Abschnitt ist eine Einschätzung und nicht Teil der Datenbasis.

Der Anstieg 2027 ist in erster Linie ein Fallzahlanstieg bei den stationären Hilfen zur Erziehung und der ambulanten
Eingliederungshilfe. Der Vorbericht stellt dagegen die Entgelte in den Vordergrund. Beides schließt sich nicht aus, denn der
Preissprung steckt schon im Ansatz 2026; ob dieser Ansatz gereicht hat, zeigt erst das Ist 2026.

Die Finanzplanung 2028 bis 2030 ist uneinheitlich. Bei den Hilfen zur Erziehung steigen nur die Preise, bei Eingliederungshilfe,
Inobhutnahmen und UMA bleiben die Beträge fast gleich. Das Defizit dieser Jahre hängt stark von diesen Annahmen ab.

Die unstimmigen UMA-Fallzahlen, die abweichenden Kita-Zahlen und die eigene Aussage, solide Ansätze seien nicht möglich, sprechen für
Nachfragen zur Planungsmethode. Die Vorjahre stützen das: Das Ist lag in fünf von sieben Jahren über dem Ansatz, 2025 und 2026 waren
Nachträge nötig, und der Ansatz 2027 für die Hilfen liegt 22 % über der Finanzplanung des Vorjahres. Ein Ansatz, der näher am
jüngsten Ist und an der Kostenentwicklung je Fall der letzten Jahre liegt, würde spätere Nachträge kleiner machen. Mögliche Fragen
für die Sitzung:
- Welche Fallzahl- und Entgeltannahmen liegen den Ansätzen für Hilfen zur Erziehung und Eingliederungshilfe zugrunde?
- Warum sinkt der Aufwand je stationärer Hilfe 2027, obwohl die Tagessätze steigen?
- Warum bleiben Eingliederungshilfe und Inobhutnahmen bis 2030 fast unverändert?
- Wie hoch war das Ist 2026 je Hilfeart, und wie steht es um die 10,7 unbesetzten Stellen im Jugendamt?
- Warum lag das Ist der Hilfen seit 2019 meist über dem Ansatz, und wie fließt das in die Planung 2027 ein?

## 12 Prüfbefunde im Plan

Diese Befunde sind an T2 gemeldet und stehen in der Tabelle `pruefung` der Datenbank.
- Auf S. 645 ist der Aufwand der ambulanten Hilfen zur Erziehung 2027 ohne Minuszeichen gedruckt. Der Betrag ist trotzdem ein Aufwand,
  wie Fallzahl mal Kennzahl bestätigt.
- Auf S. 649 trägt die UMA-Kennzahl den Kopf 2024 bis 2029 statt 2025 bis 2030. Die Kennzahl passt nur im Jahr 2026 zu Fallzahl und
  Aufwand (Abschnitt 4).
- Bei den Kita-Elternbeiträgen weichen Produktblatt (S. 628) und Vorbericht (S. 76) für 2029 und 2030 voneinander ab (Abschnitt 5).
- Beim Unterhaltsvorschuss nennt das Produktblatt für 2029 Kosten von 4.603 EUR je Fall (S. 625), der Vorbericht 4.630,00 EUR
  (S. 74); nur der Vorberichtswert passt zu Aufwand und Fallzahl.
- Im Ist 2025 weichen Vorbericht S. 81 und Produktblätter in vier Fällen um bis zu 601 EUR ab (Pflegekinder und Inobhutnahmen,
  S. 645, 652, 655). Die Planjahre stimmen überein.
- Das Produkt 36363 gehört zum Teilhaushalt 07, ist aber keinem Amt zugeordnet (S. 15).
- Auf S. 649 ergibt sich für das Ergebnis 2025 aus Aufwand und Fällen 5.704 EUR je UMA-Hilfe und Monat; gedruckt sind 4.704 EUR
  (Abschnitt 1.2). Für 2026 nennt S. 649 55 Hilfen und 25 Inobhutnahmen, der Plan 2026 66 und 75 bei gleichen Beträgen
  (HH2026_T1 S. 657).
- Die Einwohnerzahl für 2023 ist in allen Plänen gleich der für 2022 (183.974, Stand 31.12.2022; S. 36,
  REG_2025_Beschluss_HH_Plan_Teil_I S. 5, 30).

**Befunde aus den Vorjahresplänen** (TABELLEN_VORJAHRE V3, V8; noch nicht an T2 gemeldet):
- Im Plan 2025 wiederholen die Spalten „Ergebnis 2023“ bei den stationären Hilfen für junge Volljährige die Werte von 2022
  (683,2 TEUR, 14,25 Fälle) und weichen bei den ambulanten in der Fallzahl ab (25,25 statt 20,92); der Plan 2027 nennt 420,1 TEUR und
  7,83 Fälle (REG_2025_Beschluss_HH_Plan_Teil_I S. 72; S. 81). Die Zeitreihe folgt dem Plan 2027.
- Die stationäre Eingliederungshilfe 2023 steht im Plan 2025 mit 3.115,1 TEUR, im Plan 2027 mit 3.159,9 TEUR; für 2024 nennt der
  Plan 2026 3.405,0 TEUR, der Plan 2027 3.435,0 TEUR (REG_2025_Beschluss_HH_Plan_Teil_I S. 73, HH2026_T1 S. 666, S. 81).
- Der Teilextrakt des Plans 2022 nennt für die stationären Hilfen zur Erziehung 2020 12.866,4 TEUR, die Pläne 2024 und 2025
  12.886,4 TEUR; für Pflegekinder junger Volljähriger 2020 190,4 statt 188,5 TEUR (raw/text/2022_plan.txt S. 65, 66).
- Im Plan 2026 weichen Vorbericht und Produktblätter bei den Hilfen zur Erziehung ab: Für 2026 nennt der Vorbericht 30,9 Mio. EUR,
  die Produktblätter 29,7 Mio. EUR, für die stationären Hilfen 2025 19,3 statt 17,3 Mio. EUR (HH2026_T1 S. 78, 653). Der
  Vorbericht 2025 enthält offenbar schon den Nachtrag 2025 (+2,0 Mio. EUR, HH2026_T1 S. 76), der für 2026 die Änderungen zum
  Entwurf (HzE-Aufwand +1,4 Mio. EUR, HH2026_ANL2 S. 1); die Produktblätter zeigen den Stand davor. Das ist eine Vermutung und
  sollte bei der Kämmerei erfragt werden.
- Den Ansatz 2024 des Teilbudgets nennt der Plan 2024 mit 43.754,0 TEUR, der Plan 2025 mit 43.672,8 TEUR
  (REG_2024_Beschluss_HH_Plan_Kurzfassung S. 63, REG_2025_Beschluss_HH_Plan_Teil_I S. 65).

## 13 Methode und Grenzen

- **Aufwand je Fall** ist der Aufwand einer Hilfeart geteilt durch ihre Fallzahl laut Produktblatt [R]. Die gedruckten Monatswerte
  bestätigen diese Rechnung auf 0,05 %, außer bei den in Abschnitt 12 genannten Fällen. Beim Unterhaltsvorschuss sind die Fälle
  Zahlfälle geteilt durch 12.
- **Mengen- und Preiseffekt** zerlegen die Änderung des Aufwands ohne Rest: Der Mengeneffekt ist die Änderung der Fallzahl mal dem
  mittleren Aufwand je Fall, der Preiseffekt die Änderung des Aufwands je Fall mal der mittleren Fallzahl. „Preis“ umfasst Entgelte,
  Hilfedauer und die Zusammensetzung innerhalb einer Hilfeart. Verschiebungen zwischen Hilfearten sind in den Summen enthalten und
  nicht getrennt ausgewiesen.
- **Zahlenformat** nach Mustervorlage T8: ab 1 Mio. EUR eine Nachkommastelle, darunter ganze TEUR, Prozent ganzzahlig. Zitate und
  Vorberichtsbeträge stehen in der Genauigkeit der Quelle; die genauen Werte stehen in `TABELLEN.md`.
- **Fälle und Aufwand je Fall je Hilfeart** (Grafiken und Tabellen in den Abschnitten 2 bis 6) erzeugt `zeitreihen.py`. Ist 2023 und
  2024 stammen aus dem Vorbericht des Plans 2027 (S. 74, 76, 81), 2025 bis 2030 aus den Produktblättern. Je Jahr gilt ein Wert:
  Ist vor Plan, bei gleicher Art der neueste Plan. Die Farbe zeigt die Veränderung zum Vorjahr aus Sicht des Kreishaushalts (weniger
  Fälle oder weniger Aufwand je Fall = günstig, unter 1 % neutral); sie ist kein Urteil über den Hilfebedarf. Daten für den Atlas:
  `out/zeitreihen_hilfearten.csv` und `.json`. Die Vorjahre 2016 bis 2022 stammen aus den Vorberichten der Pläne 2020 bis 2025, die
  Ansätze älterer Pläne stehen mit `in_hauptreihe = nein` in derselben Datei.
- **Normierung** (`normierung.py`, Abschnitt 1.2): Einwohner aus der Tabelle „Entwicklung der Verschuldung“ der Vorberichte, Ist aus
  dem jüngsten Plan, 2026/2027 Prognose des Plans 2027. Je Einwohner: Aufwand der zehn Hilfearten und Zuschussbedarf Teilbudget 07
  ohne Querbudgets (ab 2019; der Plan 2020 grenzt das Teilbudget anders ab). Kosten je Fall werden mit fünf Regeln geprüft
  (TABELLEN_NORMIERUNG N3); unter 20 Fällen im Mittel wird der Wert je Fall nicht bewertet.
- **Vorjahre** liest `vorjahre.py` aus dem Bestand im Repo: Vorberichte HH 2020 (Textfassung), HH 2021 (Entwurf, Textfassung),
  HH 2022 und 2023 (Teilextrakte ohne Angabe des Planstands), HH 2024 (Kurzfassung, Beschluss), HH 2025 (Beschluss) mit 1. Nachtrag,
  HH 2026 (Beschluss, Vorbericht und Produktblätter) mit 1. Nachtrag. Jede Zahl wird per Suchmuster aus dem Seitentext gelesen, die
  Seite ermittelt das Skript. Textfassungen und Teilextrakte sind nicht gegen ein PDF geprüft; die Beschlussfassungen 2021 bis 2023
  fehlen als PDF (T3_STATUS). Ergebnisse: `TABELLEN_VORJAHRE.md`, `out/vorjahre_hilfearten.csv`, `out/budget07.csv`,
  `out/plan_ist_hilfearten.csv`, `out/zerlegung_langfrist.csv`, `out/kita_landkreiszuweisung.csv`, `out/grafiken/plan_ist_jugendhilfe.svg`.
- **Plan-Ist** vergleicht den Ansatz im Plan des jeweiligen Jahres mit dem Ist laut späterem Plan; der Ansatz 2019 stammt aus der
  Spalte „Plan 2019“ des Plans 2020. Ist-Werte aus einem Jahresabschluss (REG_2023_JA, REG_2024_JA) sind für die Hilfearten nicht
  verwendet, weil die Abschlüsse keine Hilfearten ausweisen; das Teilbudget ohne Querbudgets gibt es im Abschluss ebenfalls nicht.
- **Entscheidungsspur** (E-013) zeigt denselben Jahreswert in aufeinanderfolgenden Plänen und Nachträgen (Abschnitt 1.1).
- Alle Zahlen lassen sich neu erzeugen: `python3 -I analysen/jugendhilfe/auswertung.py` aus dem Repo-Root. Die Ausgaben stehen in
  `TABELLEN.md` und `out/`; `out/jugendhilfe_atlas.json` ist das Datenpaket für den Haushaltsatlas.
