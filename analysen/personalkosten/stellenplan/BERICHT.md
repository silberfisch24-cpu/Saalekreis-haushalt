# Stellenplan nach Entgelt- und Besoldungsgruppe 2020–2027 (T25.1)

*Stand 20.12.2026 · Datengrundlage für T25 „Personalkosten: Stellschrauben modellieren“ · Generator `erfasse_stellenplan.py`*

## Kernaussage

Alle Stellenpläne 2021–2027 sind je Funktion und Gruppe vollständig erfasst: Soll, Soll des Vorjahres, Besetzung am 30.06.
des Vorjahres und KU-/KW-Vermerke. Die Zeilensummen treffen in allen Plänen die Summenzeilen bis auf Rundungen von 0,001
Stellen.¹ Für 2020 ist der Gesamtstellenplan nur als Scan vorhanden; Soll 2020 kommt deshalb aus der Vorjahresspalte des Plans
2021, die Besetzung am 30.06.2019 aus den Anlagen je Teilplan 2020.² Die Lücke von 2,0 Stellen im Jahr 2025 war ein Lesefehler
im Seitentext der Datenbank, kein Fehler im Plan.³

## Ergebnis in Zahlen

**Dauerstellen (Soll, Kernverwaltung und Sondervermögen)⁴**

| Jahr | Beamte | Beschäftigte | davon EG 1–8 | EG 9a–9c | EG 10–15 | S (Sozial- und Erziehungsdienst) |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 152,0 | 754,6 | 35,5 % | 37,9 % | 16,3 % | 10,3 % |
| 2021 | 149,0 | 757,1 | 35,1 % | 37,5 % | 16,8 % | 10,6 % |
| 2023 | 141,0 | 798,1 | 33,5 % | 39,1 % | 16,3 % | 11,2 % |
| 2025 | 139,0 | 863,5 | 31,1 % | 40,4 % | 17,5 % | 11,0 % |
| 2027 | 134,0 | 887,6 | 28,2 % | 43,0 % | 18,3 % | 10,5 % |

Die Gewichte verschieben sich stetig von den Gruppen bis EG 8 zu EG 9a–9c. Der Anteil der S-Gruppen bleibt fast gleich.

**Besetzte Stellen am 30.06. (Spalte 5 des Folgeplans)⁵**

| Stichtag | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Beamte | 145,2 | 139,8 | 137,9 | 135,7 | 126,4 | 128,0 | 126,5 | 126,4 |
| Beschäftigte | 673,8 | 669,1 | 688,0 | 697,0 | 721,0 | 730,1 | 754,4 | 794,1 |

**Informatorischer Teil (befristete Stellen, Soll)⁶**

| Planjahr | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Befristet, haushaltsfinanziert | 26,1 | 38,8 | 27,5 | 35,1 | 32,6 | 56,8 | 52,5 | 53,0 |
| Projektstellen | 16,8 | 15,3 | 24,2 | 24,0 | 17,6 | 19,8 | 21,8 | 15,8 |
| Einarbeitungsstellen | 16,3 | 16,0 | 11,0 | 8,8 | 3,5 | 7,0 | 4,0 | – |

**KU-Vermerke mit Termin im Planjahr (Stellen)⁷**: 2027 werden 35 Stellen höher und 6 tiefer bewertet. In den Plänen 2022–2026
überwiegen dagegen ältere Vermerke „bei Ausscheiden“, die eine Stelle künftig tiefer bewerten (14 bis 21 Stellen je Plan);
Höherbewertungen zum Termin gab es dort nur 0 bis 8 Stellen je Plan.

## Befunde zur Quelle (Fakt)

1. **Ursache der Lücke 2025.** Im Seitentext der DB sind zwei Zeilen „SB ÖPNV Bereich Linienbündel“ (EG 9c und 9a, je 1,0) mit
   der Gruppe verklebt. Darum fand das Vorläuferwerkzeug 861,497 statt 863,497 Stellen. Nach Wortpositionen gelesen stimmt die
   Summe mit Plan und Vorbericht überein.³
2. **Vorjahresspalte 2025 rechnet nicht auf.** Die Spalte „Stellen des Vorjahres“ im Plan 2025 ergibt 824,010; die Summenzeile
   nennt 823,996.⁸ Die Abweichung von 0,014 Stellen liegt in der Quelle.
3. **Besetzung laut Vorbericht weicht in vier Jahren vom Stellenplan ab.** Der Vorbericht nennt für den 30.06.2020, 2021, 2024
   und 2025 andere Werte als die Spalte 5 des Stellenplans, zwischen −0,9 und +1,6 Stellen.⁹ Ursache unbekannt.
4. **Befristete Stellen: Vorbericht und Plan weichen ab.** Für 2023 nennt der Vorbericht 21,2 Projektstellen und 9,3
   Einarbeitungsstellen; der Plan 2023 enthält 23,95 und 8,8. Für 2027 nennt der Vorbericht 2,0 Einarbeitungsstellen; der Plan 2027
   hat keinen Abschnitt dafür.¹⁰
5. **Anlagen je Teilplan 2020 enthalten mehr Stellen als der Gesamtplan.** Summiert über alle Teilpläne ergeben sich 154,0
   Beamten- und 758,6 Beschäftigtenstellen; der Gesamtplan (Vorbericht) nennt 152,0 und 754,6.² Für das Soll 2020 gilt deshalb die
   Vorjahresspalte des Plans 2021. Der Kopf des Teilplans 12621 Brandschutz steht erst auf der Folgeseite (S. 152).
6. **Stichtag der befristeten Stellen ist der 01.10. des Vorjahres,** nicht der 30.06. wie bei den Dauerstellen.⁶

## Was das Modell (T25) bekommt

| Datei in `out/` | Inhalt |
|---|---|
| `entgeltgruppen.csv` | Schnittstelle T25: `jahr;art;teil;gruppe;vze;dokument_id;seiten`, Arten `soll`, `soll_lt_folgeplan`, `besetzt_30_06`; Kern und Sondervermögen zusammen; Beamte A6–A16 (A9mD/A13hD zu A9/A13), Landrat `B` |
| `stellen_zeilen.csv` | jede Zeile Teil A/B mit Funktion, Gruppe (auch Originalschreibweise), Kern/Sondervermögen, Erläuterung; 2020 je Teilplan |
| `ku_kw_vermerke.csv` | 282 Vermerke mit Anzahl, Art, Termin, von/zu, Richtung (höher/tiefer) |
| `befristete_zeilen.csv`, `befristete_entgeltgruppen.csv` | informatorischer Teil je Zeile und je Gruppe, mit Befristungsende |
| `abgleich.csv` | 217 Prüfungen: Zeilen gegen Summenzeilen, Anlagen 2020 je Teilplan, Vorbericht |

**Grenzen.** Für 2020 gibt es kein `soll` aus dem eigenen Plan, nur `soll_lt_folgeplan`. Die Funktionsnamen der Anlagen 2020 und
mehrzeilige Namen sind aus Wortpositionen zusammengesetzt und nicht normiert. Die DB-Tabelle `stelle` wurde nicht verwendet.

---
¹ `out/abgleich.csv`, Prüfung „Zeilen=Summenzeile“; Summenzeilen z. B. HH2027_T1 S. 126 (Teil A), S. 135 (Teil B), S. 136 (Sondervermögen).
² HH2020_HP S. 110–121 ohne Textebene; Anlagen je Teilplan S. 122–246; HH2021_T1 S. 114–126 (Spalte 4); Vorbericht HH2025_T1 S. 33.
³ HH2025_T1 S. 131 und 133 (Zeilen), S. 137 (Summe 863,497); Vorbericht HH2025_T1 S. 33.
⁴ Gesamtstellenplan Teil A und B: HH2021_T1 S. 114–126, HH2023_HP S. 112–123, HH2025_T1 S. 128–139, HH2027_T1 S. 126–137; 2020: HH2021_T1 Spalte 4. Anteile = Anteil an den Beschäftigtenstellen.
⁵ Spalte 5 der Pläne 2021–2027 (Seiten wie Fn. 4 sowie HH2022_HP S. 118–129, HH2024_KF S. 122–135, HH2026_T1 S. 134–145); 30.06.2019: HH2020_HP S. 122–246.
⁶ Anlage „Nachwuchskräfte und informatorisch beschäftigte Dienstkräfte“: HH2020_HP S. 247–249, HH2021_T1 S. 254–257, HH2022_HP S. 258–260, HH2023_HP S. 256–259, HH2024_KF S. 269–271, HH2025_T1 S. 279–282, HH2026_T1 S. 285–287, HH2027_T1 S. 278–280.
⁷ `out/ku_kw_vermerke.csv`, Spalte 6 des Gesamtstellenplans; 2027: HH2027_T1 S. 126–135.
⁸ HH2025_T1 S. 129–137, Summenzeile S. 137.
⁹ Vorbericht HH2025_T1 S. 33 und HH2027_T1 S. 38 gegen Spalte 5 (Fn. 5); Einzelwerte in `out/abgleich.csv`.
¹⁰ Vorbericht HH2025_T1 S. 35, HH2027_T1 S. 40; Plan HH2023_HP S. 256–257, HH2027_T1 S. 278–280.
