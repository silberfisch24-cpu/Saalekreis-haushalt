# T25 – Status (Personalkosten: Stellschrauben modellieren)

Stand 20.12.2026. Pfad `analysen/personalkosten/` (Freigabe Koordinator 20.12.). Konzept von Christian freigegeben 20.12.
- Runde 1 (PR #327, gemergt): Zerlegung 501200 2021→2025 (+33,6 %): Tarif 53 %, besetzte Stellen 32 %, Gruppenmix 4 %,
  Ost-Angleichung 3 % [S], Rest 8 %. Stellschrauben S1–S12 je Jahr, Bericht mit zwei Grafiken. Stellenplan von T25.1 (#328).
- Runde 2 (`erweiterung.py`, #329): Beamten-Rest 2021–2024 über Köpfe laut JA aufgeklärt (Planstellen A ≠ Beamte, ~50 mit Tarifbeschäftigten besetzt), Umlage-Aussage nach KVSA §§ 31, 33 korrigiert; Neubewertungen aus KU-Vermerken 2020–2027 (Höherbewertungen 2021–2027 0,37–0,55 Mio. EUR/J); Beamte (501100 −9,5 % trotz Tabelle +13 %, Köpfe −8,3 %, ungeklärter Rest),
  Versorgungsumlage gegen Planstellen (Hebesatz 2025 geschätzt ~58 % [S]; Umlage auch auf 12,5 freie Planstellen),
  Fristende befristeter/Projektstellen 2027, Pfade bis 2032 (Modell 107,5 Mio., Dämpfungspaket 86,3 Mio., Plan 90,7 Mio.).
- Offen: Stufenverteilung (Verwaltung nur letztes Mittel), Hebesätze Versorgungsumlage 2023–2026 im Original,
  Erklärung des Besoldungsrests, Verlängerungen/Entfristungen der befristeten Stellen.

## 20.12.2026 nachmittags
- Neu `stellenentwicklung.py`: Stellenplan 2020–2025 je Teilhaushalt/Amt/Produkt, Top 3 Aufbau/Abbau, 7 Umgliederungen (62,5 Stellen verschoben) getrennt, dauerhaft freie Stellen (44,5 über alle Produkte, 4 Stichtage).
- Bericht nach KISS neu geordnet: Kernaussage, 1 Grundrechnung (Block nach DOKUPRAXIS §12), 2 Treiber, 3 Stellen, 4 freie Stellen, 5 Stellschrauben, 6 bis 2032, 7 Folgerungen, Vertiefungen A–D.
- 21.12.2026: Abbauweg mit frei werdenden Stellen je Jahr = Altersabgänge (HH2027_T1 S. 41) + sonstige Abgänge 2 % der besetzten Stellen [Einzelannahme];
  Fallsteuerung Hilfen zur Erziehung (53,2 besetzte Stellen) ausgenommen; die frühere Obergrenze von 4 % Abgängen entfällt.
  Kompromiss: Ziel 2030 statt 2031, 38,2 statt 30,9 Mio. EUR 2028–2032; Wirkung 2032 unverändert 9,5 Mio. EUR, Paket 88,8.
  Abschnitt 4: Friktion aus Ist-Abgängen (JA2022 S. 49: 76, JA2023 S. 54: 92) statt 4 %-Annahme → rund 42 statt 20 Stellen.
- 21.12.2026: Bericht auf Regelstand DOKUPRAXIS (#339), „vorläufig abgeschlossen“: Kopf mit Rechtsbindung, Kernaussage 3 Sätze, Hauptteil 2 Seiten
  (Grundrechnung, 2 Grafiken, Befund, Maßnahmen mit Wirkung 2032 · ab–voll · zahlungswirksam, 3 Fragen), ein Anhang 1–6 + Vertiefungen A–E,
  Fußnoten getrennt in Erklärungen [^N] und Quellen [^qN], keine Dateipfade im Text. Gegenprobe Plan 2027 (90,7 vs. 88,8; über Plan 1,9 Mio. EUR)
  im Hauptteil nur ein Satz mit Verweis auf die Einleitung, Tabelle im Anhang 4.
- 23.12.2026 VORGEMERKT (nach Abschluss Teil D): Personalkapitel verbessern, mit Potenzialen aus Kennzahlen (Fälle je Stelle) und nicht erklärbaren Personalsteigerungen je Bereich aus Teil D.
  Bis dahin bleiben die Beträge der Personalstrategie unverändert (realistisch rund 14 Mio. EUR, Best Case rund 20 Mio. EUR 2032, Jahrespfad bei T19).
  Potenziale je Bereich zählen später NICHT zusätzlich, sondern nur innerhalb dieser Beträge.
- 23.12.2026 (QA P): Jahrespfad der Personalstrategie jetzt als Generator `analysen/personalkosten/strategie_pfad.py` (in GENERATOREN vor den T19-Abschlussrechnungen),
  schreibt `analysen/szenarien/personal_t25.json`; bisher von Hand übertragen. Werte gleich bis auf Rundung (2031 10,56 statt 10,55; 2032 14,40 statt 14,39).
  Bezugstrend: Gesamtrate wie B1-a (5,92 %/J); Menge 1,72 %/J bleibt, weil sie zeitgleich mit dem Aufwand gemessen ist (30.06.2020 → 30.06.2025).
  B1-a liest die Vorberichtszeile „zum 30.06. des Vorjahres“ unter dem Planjahr und misst damit 30.06.2019 → 30.06.2024 (0,95 %/J).
  Empfindlichkeit 2032: Menge 0,95 % → realistisch 13,0 / Best 18,2; zusätzlich Preis 4,92 % → 10,3 / 16,0 Mio. EUR.
