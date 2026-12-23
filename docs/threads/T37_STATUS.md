# T37 – Soziales (Teil D): Status

**Stand 23.12.2026: Kapitel D06-SOZ „vorläufig“ fertig (PR #402). Nachtrag: Pfade gegen den Ist-Trend geprüft (Regel B0, Schlüssel `abweichung_trend`), neuer PR `[B]` an P.**

## Geliefert
- Kapitel `gesamtanalyse/D_einzelanalysen/TH06/D06-SOZ_1` bis `_4` (4 Seiten), Anhang `gesamtanalyse/anhang/AH-D06-SOZ_soziales.md`.
- Generator `gesamtanalyse/werkzeuge/erzeuge_d06_soz.py` (in `GENERATOREN`), Daten `TH06/daten/D06-SOZ.json`, vier Grafiken.
- Datengrundlage Teil D: eigene Zeilen in `befunde.csv`, drei Fragen in `hebel.csv` (31211, 34611, 31141) durch genauere ersetzt.

## Ergebnis (ab Plan 2027 ohne Personal: 18,96 von 25,04 Mio. EUR, Start Haushalt 2028)
| Leistung | erreichbares Wachstum real / Best (% im Jahr) | Reserve 2032 real / Best (Mio. EUR) |
|---|---|---|
| Unterkunft 31211 | 2,6 / 2,3 | +0,71 / +1,00 |
| Krankenhilfe 31141 | 5,0 / 4,4 (Best = Ist-Trend) | −0,17 / −0,10 |
| Lebensunterhalt 31111 | 4,7 / 4,7 (Ist-Trend) | −0,18 / −0,18 |
| Eingliederungshilfe 31411, Wohngeld 34611, Asyl | fast nur Personal | −0,16 / −0,16 |
| **Zusammen** | **3,3 / 3,0** | **+0,20 / +0,56** |

- T19 führt „Soziales“ mit 20,25 Mio. EUR ohne Personal; die Differenz von 1,29 sind die übrigen Produkte des Teilhaushalts 06 (z. B. 31231, 31151, 31261).
- Keine Maßnahme beziffert: Für keine Stellschraube sind Spielraum **und** erreichbare Höhe belegt.
- Risiko: Bleibt die Zahl der Haushalte gleich, liegt die Unterkunft 2032 um 1,05 Mio. EUR über dem Pfad.

## Korrektur Krankenhilfe (23.12., Hinweis zu den Abbildungen)
- Fallzahlen und Ausgaben 2020 bis 2025 stimmen mit den Haushaltsplänen überein. Falsch war die Deutung „seither verdoppelten sich die Kosten je Fall“: Der Sprung 2024 ist durch späte Abrechnung verzerrt, 2025 kam der Anstieg aus mehr Fällen.
- Neue Abbildung: Fälle (mit Anteil Ukraine), Ausgaben und Ausgaben je Fall mit gleichen Jahren. Pfad und Reserve unverändert.
- Für 2023 gibt es zwei Zählungen: 204 (Haushaltsplan) und 184 (Schreiben an den Landkreistag).

## Wohngeld: Möglichkeiten und Stellen (23.12.)
- Befristet laut Stellenplan 2027: eine Stelle bis 31.10.2027 (S. 279). Die vier Reformstellen von 2024 sind nicht mehr befristet geführt; Dauerstellen 7,07 (2024) → 15,17 (2026/2027).
- Sechs Möglichkeiten mit Grundlage, Zeitpunkt und offener Frage in Kapitel Seite 3. Kein Personalbetrag im Kapitel, Abgrenzung zum Querschnitt mit T25 abgestimmt.
- Wohngeldgesetz ab 2027: Zustimmung des Bundesrats nur als Suchauszug, Inhalt nach BT-Drs. 21/8284. Beschlossener Wortlaut fehlt.

## Für P besonders zu prüfen
- Stufen im Ist-Trend (Ukraine): Lebensunterhalt 0,23 (2022), Krankenhilfe 0,45 Mio. EUR (2023), beide aus Personenzahl mal Betrag je Person gerechnet. Ohne sie läge der Trend 2032 um 0,95 Mio. EUR höher.
- Der Asyl-Trend gilt nur für die Gruppe; der Abstand steht bei 31331.
- Abgetippte Konstanten im Generator: StaLa 6K101 und 6K701, BT-Drs. 21/8477 (elf Landkreise), Angaben aus dem Sozialausschuss.
- Vergleich der Unterkunftskosten: nur Landkreise, kreisfreie Städte ausgelassen; 43 EUR Abstand = 1,1 Mio. EUR Kreisanteil ist als Größenordnung, nicht als Einsparung gekennzeichnet.
- Bearbeitungsdauer Wohngeld 2025 ist aus einer Grafik abgelesen.
- GKV-Kostenanstieg 2025 (+7,9 %) stammt aus einem Suchauszug, nicht aus dem Original; er stützt nur die Annahme von 5 %.

## Prüfung durch P (23.12.)
- Eingearbeitet: Kernzahl ohne Personal, bei anderen Kreisen nur Ist 2025, Vergleich Krankenhilfe aus dem Kapitel gestrichen und im Anhang als „ungeprüft“ geführt, Fundstellen vereinheitlicht. Berichte 6K101 und 6K701 liegen im Projektordner unter teil_d/th06/quellen/stala/.

## Offen
- Neue Angemessenheitswerte ab 01.01.2027 sind nicht veröffentlicht.
- Zahl der offenen Wohngeldanträge Ende 2026, Ergebnis einer externen Begutachtung.
- Aufteilung der Krankenhilfe auf ambulant, stationär, Medikamente.
