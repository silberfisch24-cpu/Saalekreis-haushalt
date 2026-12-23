# STATUS T47 – Schulen vertieft analysieren (Teil D, TH 04 ohne Schülerbeförderung)

**Stand 23.12.2026:** Sonderkapitel D04-SCHULEN mit Anhang fertig, Status „vorläufig“. PR zur Zahlenprüfung (P).

## Ergebnis (vorläufig)
- Zuschuss der Schulen Ist 2025 26,6 Mio. EUR, +75 % seit 2020 (+11,4). Davon Einzelmaßnahmen am Bau (Konto 521102) 3,8, Schul-IT 1,8, laufende Bauunterhaltung und Wartung 1,5, Energie und Reinigung 1,8, Abschreibung netto 1,0.
- **Vorgabe vom 23.12.2026: Einzelmaßnahmen am Bau (521102) stehen nicht mehr in der Fortschreibung.** Ab 2028 fester Rahmen, Durchschnitt Ist 2020–2024 (1,31) mit 3 % im Jahr ab 2022: 1,57 (2028) bis 1,77 (2032) statt Trend 8,55. Abweichung von Regel B0, im Anhang benannt; zählt als „massnahme“ mit 6,78 (2032).
- Pfad ohne Personal: Plan 2027 25,7; 2032 realistisch 23,7 (−1,6 % im Jahr), Best Case 23,4 (−1,8 %), ungünstig 31,6. Zielpfad 30,5, Reserve 6,8 bzw. 7,1. Ohne den Rahmen 30,5 bzw. 30,2.
- Rechnung: 25,7 + 9,4 − Sprünge 4,1 = 31,0 (Trend nach B0; Schul-IT jetzt netto 0,41 statt 0,55, weil 2020 schon 0,14 IT-Kosten bei den Schulen und 24321 standen); − Gastschulbeiträge 0,5 − Rahmen Bau 6,8 = 23,7. Bleibt der Bau auf dem Durchschnitt 2024 bis 2027, liegt 2032 um 4,6 höher.
- Rangfolge der 22 benannten Einzelmaßnahmen 2028–2030 in `TH04/eingabe/bau_prioritaet.csv` (Einstufung nach der Bezeichnung, Vorschlag): Rang 1 und 2 passen in jedem Jahr in den Rahmen.
- Best Case zusätzlich Energie, 0,30 Mio. EUR 2032 (dokumentierte Wirkung aus anderen Kommunen, brutto; Festlegung T20 23.12.2026). Offen mit Frage: Schul-IT sieben statt fünf Jahre (0,2 bis 0,3 weniger Beschaffung im Jahr), Reinigung, 3 % bei übrigen Kosten (0,9), Hallenentgelte.
- Schul-IT 2027: Personal zu 11161, Sachkosten überwiegend zu 24321. Kein Sparbeitrag.
- Volkshochschule, Schülerwohnheime, Ausbildungsförderung (zusammen 1,3 Mio. EUR Zuschuss 2025) als Tabelle im Kapitel und mit eigenen Pfaden; Entgelte der Volkshochschule stehen im Sparbündel T19 und sind hier nicht enthalten.

## Dateien
- Kapitel `gesamtanalyse/D_einzelanalysen/TH04/D04-SCHULEN_1`–`_4`, Anhang `gesamtanalyse/anhang/AH-D04-SCHULEN_schulen.md`
- Generator `gesamtanalyse/werkzeuge/erzeuge_d04_schulen.py`, Eingaben `TH04/eingabe/`, Daten `TH04/daten/D04-SCHULEN.json`
- Tabelle Teil D: Zeilen 23111, 24321, 24322 in `grundlage/eingabe/hebel.csv` und `befunde.csv`

## Quellen außerhalb des Repos
Projektordner `t47/quellen/` (Statistisches Landesamt) und `t34/schulen/` (Schulgesetz, Ausschussunterlagen). SHA-256:
- `6A111.pdf`: bd34851ed4a07d34bf37587a197fdcf8d976c707d318eea9e4afe9656f245b07
- `6B101_2019-20-A.pdf`: f71c62d198fc8acc2d44b48411969a9445a364aebecb449864f17478dac2ad59
- `6B101_2020-21-A.pdf`: a5d47305acc1560ac0e1191922a701bd5cd6137216ac851e990ae5e3663a4500
- `6B101_2021-22-Korrekturausgabe-A.pdf`: 7685b4d3d674260d82c78e4feb891c69de10364f8c037b095ebbb4ee9122c5f5
- `6B101_2022-23-A.pdf`: 50289cfd92080e69013af020dffb7ded45cf186f2425de6299ef541dd40cf6e6
- `6B101_2023-24-A.pdf`: ed5df3fe0989878b6ca3b4675a2944191ae78823c54802eac107188895bc9d18
- `6B101_2024_25_A.pdf`: bdc67581a233095b4028740631973a33c7fd6edfbd2d3d623524d9dbd3b5faa3
- `6B101_2025_26_A.pdf`: e9a03ba349f34da5494baace093da328885284a084af7478a1f3ada0247e92c7
- `6B201_2025-26-A.pdf`: cc6d835aa3d578867ac497abc83938c85a27db85f3c14b899eb6a545ee054bf2
- `BildungsA_2026-02_Sanierungsmassnahmen-Schulen.pdf`: b848ea4343ed06a16fb98a6fe51d9905bde23abe64ba289ce281b97404c05bf3
- `BildungsA_2026-02_Niederschrift.pdf`: 5e3a0b0321a02f2acb720c2ec8dc792a93fa40bbb425b5ef7d8f11ef4dd8e5d4
- `BildungsA_2026-10_Niederschrift.pdf`: 5e3c2362d47f9ec587c71632e31f9fbefcf56db187bcd12b80a68d1f1060e0c3

## Befunde für andere Threads
- T0/T20: Gastschulbeiträge zwischen Kreisen sind seit 15.07.2025 entfallen (SchulG LSA §§ 70, 86a; Übergang bis Schuljahr 2026/27). In `docs/06` berichtigt (R-Q39, R-Q19, PR #419).
- T19: Jahrespfad je Produkt in `pfad_zuschussbedarf` (Regel B0) mit `abweichung_trend`; Trendrechnung der Gruppe in `trend_gruppe`. Der Bauunterhalt der Schulen ist darin enthalten, nicht zusätzlich aus Teil V ansetzen.
- T31/T20: V-02 sagt, der Trend decke die Werterhaltung ab 2029 ab. Für Einzelmaßnahmen an Schulen gilt das mit dem Rahmen nicht mehr.
- T19: Bandzeilen „Stufen streng“ enthalten den Bausprung der Schulen (2,16); mit dem Rahmen entfällt diese Wirkung.
- T46: Laufende Unterhaltung und Wartung wandern 2027 von den einzelnen Schulen zu 24321, nicht vom Immobilienmanagement. Der Befund zu 24321 ist entsprechend berichtigt.

## Offen
- Kreisvergleich gesperrt (T38): Reinigung, Heizung und Strom sind je Kreis verschieden zugeordnet.
- Zählweise der Schülerzahl der Berufsbildenden Schulen; Grundlage der Gastschulbeiträge ab 2028; Reinigungsverträge; Ergebnisse des Energiemanagements.
