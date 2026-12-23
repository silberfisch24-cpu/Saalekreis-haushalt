# T37 – Soziales (Teil D): Status

**Stand 23.12.2026: Kapitel D06-SOZ „vorläufig“ fertig (PR #402). Pfade nach Regel B0 (PR #432, gemergt). Danach Haupttext und Anhang vereinfacht (KISS), Zahlen unverändert, eigener PR `[C]`.**

## Geliefert
- Kapitel `gesamtanalyse/D_einzelanalysen/TH06/D06-SOZ_1` bis `_4` (4 Seiten), Anhang `gesamtanalyse/anhang/AH-D06-SOZ_soziales.md`.
- Generator `gesamtanalyse/werkzeuge/erzeuge_d06_soz.py` (in `GENERATOREN`), Daten `TH06/daten/D06-SOZ.json`, fünf Grafiken.
- Vereinfachung 23.12.: Lesefassung 9 statt 17 Seiten. Aus dem Anhang entfernt: Vergleich Krankenhilfe („ungeprüft“), Vergleich der Ansätze 2026 je Einwohner, Zeitleiste und Aufteilung der Wohngeldstellen, Richtwerte anderer. Die Langfassung liegt im Projektordner unter teil_d/th06/langfassung/ und in der Git-Historie (47fe800).
- Datengrundlage Teil D: eigene Zeilen in `befunde.csv`, drei Fragen in `hebel.csv` (31211, 34611, 31141) durch genauere ersetzt.

## Ergebnis (ab Plan 2027 ohne Personal: 18,96 von 25,04 Mio. EUR, Start Haushalt 2028)
| Leistung | erreichbares Wachstum real / Best (% im Jahr) | Reserve 2032 real / Best (Mio. EUR) |
|---|---|---|
| Unterkunft 31211 | 2,6 / 2,3 | +0,71 / +0,99 |
| Lebensunterhalt 31111 | 6,7 / 6,7 | −0,49 / −0,49 |
| Krankenhilfe 31141 | 6,7 / 6,7 | −0,35 / −0,35 |
| Eingliederungshilfe, Wohngeld, Asyl | nur Personal | 0,00 / 0,00 |
| **Zusammen** | **3,6 / 3,4** | **−0,13 / +0,14** |

- Trend nach B0 als Jahresrate für die Summe der sechs Leistungen: 4,06 % im Jahr, 22,38 Mio. EUR 2032 (vorher linear: +0,20 / +0,56). Festlegung steht in B0 (T20).
- Spanne offen genannt: Rate je Leistung ergibt 27,55 Mio. EUR, Reserve −5,0 (kleine Startwerte 2020).
- T19 führt „Soziales“ mit 20,25 Mio. EUR ohne Personal; die Differenz von 1,29 sind die übrigen Produkte des Teilhaushalts 06.
- Keine Maßnahme beziffert: Für keine Stellschraube sind Spielraum **und** erreichbare Höhe belegt.
- Risiko: Bleibt die Zahl der Haushalte gleich, liegt die Unterkunft 2032 um 1,05 Mio. EUR über dem Pfad.

## Korrektur Krankenhilfe (23.12., Hinweis zu den Abbildungen)
- Fallzahlen und Ausgaben 2020 bis 2025 stimmen mit den Haushaltsplänen überein. Falsch war die Deutung „seither verdoppelten sich die Kosten je Fall“: Der Sprung 2024 ist durch späte Abrechnung verzerrt, 2025 kam der Anstieg aus mehr Fällen.
- Neue Abbildung: Fälle (mit Anteil Ukraine), Ausgaben und Ausgaben je Fall mit gleichen Jahren. Pfad und Reserve unverändert.
- Für 2023 gibt es zwei Zählungen: 204 (Haushaltsplan) und 184 (Schreiben an den Landkreistag).

## Wohngeld: Aussagen der Verwaltung, Rechtslage, Stellen (23.12.)
- **Kernbefund:** Nur Wohngeld: berechnet 9,1 Stellen (10.11.2025), mit Anteil an gemeinsamen Arbeiten 10,7; besetzt 13,1, geplant 14,45. Mit Bildung und Teilhabe: berechnet 13,1, besetzt 17,2, geplant 19,0. Am 22.09.2025 nannte die Verwaltung 19. Rückstände sind nicht enthalten, übliche Fehlzeiten schon (1.590 Stunden).
- Prüfhäufigkeit: genannt „vier- bis fünfmal jährlich“, berechnet 5.522 Vorgänge für rund 2.500 Fälle (gut zwei je Fall).
- Fünf Möglichkeiten in Kapitel Seite 3 mit Rechtslage und Aussage der Verwaltung. Rechtslage im Anhang, Vertiefung 2. Verworfen: Stellen sofort streichen. Kein eigener Vorschlag mehr: neues Recht, externe Prüfung (läuft bzw. begrüßt).
- 24 Monate bei Rentnern: Ermessen, wirkt nur auf Folgeanträge, nicht auf Zwischenprüfungen.
- Befristet laut Stellenplan 2027: eine Stelle bis 31.10.2027 (S. 279). Dauerstellen 7,07 (2024) → 15,17 (2026/2027).
- Kein Personalbetrag im Kapitel; zählt nur im Querschnitt Personal.
- Dauerbedarf Wohngeld (eigene Rechnung): 10,7 Stellen nach der Berechnung des Kreises einschließlich gemeinsamer Arbeiten, 9,4 nach der Leistung 2025, 17 bis 18 nur bei vier Vorgängen je Fall. Rückstand höchstens rund 1.600 Vorgänge über dem Normalmaß, rechnerisch in gut einem Jahr abzubauen.
- Aufteilung Erst-/Folgeantrag/Änderung ist Annahme (Bundeswert 20 % Erstanträge); Ist-Zahlen je Art fehlen.
- Zuständigkeit: Das Land legt sie fest (§ 3 Abs. 3 AllgZustVO-Kom); im Kreis bearbeitet nur Merseburg selbst. Kreiszahlen ohne, StaLa-Zahlen mit Merseburg; der „Zahlfall“ im Haushaltsplan ist nicht erklärt.
- Maßgeblich ist die Tabelle auf Folie 9 (9,1 Stellen, 5.522 Vorgänge). Die Textzeile zur Gegenprüfung nennt 7.352; dort eingesetzt wären es 9,4. Herkunft nicht erklärt, nur Fußnote im Anhang.
- Vorgemerkt: Niederschrift des Sozialausschusses vom 09.11.2026 nachtragen, sobald sie online ist. Veröffentlichte Unterlagen enthalten keine Personaldarstellung (Abruf 23.12.2026).
- Nicht verwenden: Entlastung der Länder 11,84 Mio. EUR (BT-Drs. 21/9694), sie beruht auf gestrichenen Kürzungen.
- Nicht gefunden: Landeserlasse 21.12.2022 und 17.07.2023, Verkündung des neuen Gesetzes.

## Für P besonders zu prüfen
- Stufen im Ist-Trend (Ukraine): Lebensunterhalt 0,23 (2022), Krankenhilfe 0,45 Mio. EUR (2023), beide aus Personenzahl mal Betrag je Person gerechnet. Ohne sie läge der Trend der Summe 2032 bei 23,69 statt 22,38 Mio. EUR.
- Der Trend gilt nur für die Summe der sechs Leistungen; der Abstand steht bei 31211.
- Abgetippte Konstanten im Generator: StaLa 6K101 und 6K701, BT-Drs. 21/8477 (elf Landkreise), Angaben aus dem Sozialausschuss.
- Vergleich der Unterkunftskosten: nur Landkreise, kreisfreie Städte ausgelassen; 43 EUR Abstand = 1,1 Mio. EUR Kreisanteil ist als Größenordnung, nicht als Einsparung gekennzeichnet.
- Bearbeitungsdauer Wohngeld 2025 ist aus einer Grafik abgelesen.
- GKV-Kostenanstieg 2025 (+7,9 %) stammt aus einem Suchauszug, nicht aus dem Original; er dient nur als Vergleich.

## Prüfung durch P (23.12.)
- Eingearbeitet: Kernzahl ohne Personal, bei anderen Kreisen nur Ist 2025, Vergleich Krankenhilfe aus dem Kapitel gestrichen und (zunächst im Anhang als „ungeprüft“, seit der Vereinfachung entfernt), Fundstellen vereinheitlicht. Berichte 6K101 und 6K701 liegen im Projektordner unter teil_d/th06/quellen/stala/.

## Offen
- Neue Angemessenheitswerte ab 01.01.2027 sind nicht veröffentlicht.
- Zahl der offenen Wohngeldanträge Ende 2026, Ergebnis einer externen Begutachtung.
- Aufteilung der Krankenhilfe auf ambulant, stationär, Medikamente.
