# STATUS T52 – Ordnung und Gesundheit vertieft analysieren (Teil D, 17 Produkte aus TH 02, 03, 08, 09)

**Stand 23.12.2026:** Sonderkapitel D02-ORDG mit Anhang gemergt (PR #426), Status „vorläufig“. Nachträge: Trendrechnung nach den neuen Fassungen von B0 (PR #438, #451 und Folge-PR ohne Zuschlag).

## Ergebnis (vorläufig)
- Zuschuss Ist 2025 12,6 Mio. EUR (Ordnung 9,0, Gesundheit 3,6), +29 % seit 2020 (+2,8). Der Anstieg entspricht dem Personal (+3,0).
- Pfad ohne Personal: Plan 2027 −1,04; 2032 realistisch und Best Case −0,60, ungünstig +0,15 Mio. EUR. Nach Regel B0: Plan 2027 plus bereinigter Trend plus belegte Entwicklung (Schlüssel `abweichung_trend`). Gegenrechnung je Konto −0,25. Negativ, weil Gebühren und Entgelte auch Personal decken; nur in EUR lesen, nicht in Prozent.
- Gemeinsame Leitstelle mit Halle ab 2029 (Kreistag 18.03.2026, Vertrag unterzeichnet 19.08.2026): Wirkung offen. Finanzausschuss 1.290.000 EUR im Jahr (−0,26 Mio.), nach BV 897/2026 rund 1.771.600 (+0,22 Mio.). Im HH 2027 nicht enthalten. In keinem Pfad; Datendatei: `leitstelle_gemeinsam`.
- Rettungsdienst: Kostenträger zahlen, Kreis nicht belastet (Zuschuss 2025 15 TEUR, Plan 2027 0).
- Impfzentrum (41442) ausgelaufen, keine Kosten seit 2024.
- Weitere Maßnahmen 0; Suchtberatung, Tierfortnahme und Abschussprämie offen mit Frage.

## Dateien
- Kapitel `gesamtanalyse/D_einzelanalysen/TH02/D02-ORDG_1`–`_4`, Anhang `gesamtanalyse/anhang/AH-D02-ORDG_ordnung_gesundheit.md`
- Generator `gesamtanalyse/werkzeuge/erzeuge_d02_ordg.py`, Daten `TH02/daten/D02-ORDG.json`
- Tabelle Teil D: Zeilen 12621, 12711, 12241, 41431, 41442 in `grundlage/eingabe/hebel.csv` und `befunde.csv`
- `register.py`: Anhang-Kennung mit Bindestrich erlaubt (gleiche Änderung wie im PR #416)

## Quellen außerhalb des Repos
Projektordner `t34/ordnung_gesundheit/` (Fundstellen in `QUELLEN.md` dort). SHA-256:
- `BV897_Vorlage_73116.pdf`: 1ae98187be85692d71a3f47a0f51d5536ea0909f4514570b2c760d76ab586f22
- `Leitstelle2023_kvonr3678_Kostenverteilung_52196.pdf`: de505cc7be9699f0e462c9dc63de873175beb7cf2728d73564e0f3e720a09cea
- `KT_2026-03-18_Niederschrift.pdf`: 74c008d03f1572ca5cf1dfaea159883a72f90a3722e3b7bc911b5e2874ac15e0
- `Halle_Amtsblatt_21_2026-10-09.pdf`: 89508233d6f6d2257f219cd8860f42c2cfd7f344885ff7bfdac260185b7b43fc
- `Halle_PM_2026-08-19.txt`: f33164fe3b38e94c6879cddb058f59a0867febd196d55d7ea17058c580a5d252
- `2026_3_SozGes_1458_73924.pdf`: 55e4c188b9f30adc3086e22bcebddf8eceb16254fe3d98d2987c4cd6215d5835
- `RDBPlan2026_kvonr5220_Vorlage_79669.pdf`: 1d42dd2ae5ddcd1f0dd66a619eae7778830b95918a11a2982918ae16a315e841
- `RettDG_LSA_Gesamtausgabe.txt`: 49673d9088fd551b026be5fffe17f377a6d0b11af535e03e71d29189cfa58101
- `FamBeFoeG_LSA_Gesamtausgabe.txt`: f84a1110508cf86e2b0495655b54a9d1d3d6d3410aaeb8dfed220fb5a489ad3b

## Befunde für andere Threads
- T19/T20: Jahrespfad je Produkt in `pfad_zuschussbedarf`. 12711 ist ein Ausgleichswert (Zuschuss 0, wächst mit dem Personal). Leitstelle nicht als Einsparung zählen, bis Frage 1 beantwortet ist.
- T25: 18 Stellen der Leitstelle Merseburg gehen ab 2029 an Halle. Als Stellenabbau nur mit der höheren Erstattung an Halle rechnen.
- T20/T30: N5 in Teil V (Pakt für den Gesundheitsdienst, rund 0,3 Mio. EUR) steckt schon im Plan 2027, nicht zusätzlich zählen.
- T50: Fleischuntersuchung (12232), Gebühr seit 01.07.2019, Einnahmen 108 TEUR im Plan 2027.

## Offen
- Kosten der gemeinsamen Leitstelle (Personalanteil 804.000 oder 1.281.786 EUR).
- Nachfolge des Pakts ab 2027 ohne amtlichen Beleg.
- Kein freigegebener Vergleichswert anderer Kreise zu diesen Aufgaben.
