# T37 – Soziales (Teil D): Status

**Stand 23.12.2026: Kapitel D06-SOZ „vorläufig“ fertig, PR `[B]` zur Prüfung an P.**

## Geliefert
- Kapitel `gesamtanalyse/D_einzelanalysen/TH06/D06-SOZ_1` bis `_4` (4 Seiten), Anhang `gesamtanalyse/anhang/AH-D06-SOZ_soziales.md`.
- Generator `gesamtanalyse/werkzeuge/erzeuge_d06_soz.py` (in `GENERATOREN`), Daten `TH06/daten/D06-SOZ.json`, vier Grafiken.
- Datengrundlage Teil D: eigene Zeilen in `befunde.csv`, drei Fragen in `hebel.csv` (31211, 34611, 31141) durch genauere ersetzt.

## Ergebnis (ab Plan 2027 ohne Personal: 18,96 von 25,04 Mio. EUR, Start Haushalt 2028)
| Leistung | erreichbares Wachstum real / Best (% im Jahr) | Reserve 2032 real / Best (Mio. EUR) |
|---|---|---|
| Unterkunft 31211 | 2,6 / 2,3 | +0,71 / +1,00 |
| Krankenhilfe 31141 | 5,0 / 3,5 | −0,17 / 0,00 |
| Lebensunterhalt 31111 | 3,5 / 3,5 (Annahme) | 0 |
| Eingliederungshilfe 31411, Wohngeld 34611, Asyl | 3,5 / 3,5 (Annahme) | 0; nur Personal, zählt im Querschnitt |
| **Zusammen** | **3,0 / 2,6** | **+0,54 / +1,00** |

- T19 führt „Soziales“ mit 20,25 Mio. EUR ohne Personal; die Differenz von 1,29 sind die übrigen Produkte des Teilhaushalts 06 (z. B. 31231, 31151, 31261).
- Keine Maßnahme beziffert: Für keine Stellschraube sind Spielraum **und** erreichbare Höhe belegt.
- Risiko: Bleibt die Zahl der Haushalte gleich, liegt die Unterkunft 2032 um 1,05 Mio. EUR über dem Pfad.

## Für P besonders zu prüfen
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
