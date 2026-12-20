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
