# T50 – Status (Querschnitt: eigene Gebühren und übrige Beteiligungen)

**Auftrag (23.12.2026, W3-3):** Eigene Gebühren nur als Befund mit Spanne, kein Ziel. Beteiligungen ohne Klinikum (T49) und
Nahverkehrsgesellschaft (T35): Zuschüsse, Verlustausgleich, Bürgschaften, Risiken; keine Empfehlungen zu Verkauf oder Auflösung.

**Ergebnis:** `gesamtanalyse/E_querschnitt/` (E-ERTR, E-BET), Anhänge `AH-E-ERTR_…` und `AH-E-BET_…`, Generator
`gesamtanalyse/werkzeuge/erzeuge_e_ertr_bet.py` (in GENERATOREN, mit Gegenproben). Status „vorläufig abgeschlossen“.

**Kernzahlen**
- Eigene Gebühren 2025: 0,33 Mio. EUR. Spanne Mehrertrag 2032: 0 bis 0,09, Rechengrenze 0,37 Mio. EUR. Nicht im Modell.
- Produkt 57311 ohne Personal: Plan 2027 300 EUR, Wirkung 0. Jahrespfad `pfad_zuschussbedarf` in `daten/E-BET.json`.
- Kreisentwicklungsgesellschaft: Bankkredite 12,9 (2025) auf 43,2 Mio. EUR (2031), Eigenkapital 0,03 Mio. EUR;
  Ausfallbürgschaft des Kreises bis 17,6 Mio. EUR für den Bio-Economy-Hub beschlossen (Kreistag 09.09.2026, BV 997/2026/1), Genehmigung nicht belegt,
  im Haushalt 2027 (S. 768) mit 0 ausgewiesen.

**Festlegungen**
- Rechnungsprüfung (11122) zusätzlich zu den von T19 genannten Produkten aufgenommen: Entgelte früher nach Verwaltungskostensatzung [E].
- Naturschutz und Forstaufsicht bleiben als Obergrenze in der Spanne, obwohl dort wohl Landestarif gilt (Anhang, Abgrenzung).
- Kopf ohne `seitentyp: sonderkapitel` (nur Teil D zulässig). Anhang-IDs `AH-E-ERTR`/`AH-E-BET`: gleiche Zeile in `register.py` wie PR #401 (T35).
- Vergleich mit anderen Kreisen entfällt: keine freigegebenen Werte (Regel B9).

**Offen**
- Quellen von T34 eingearbeitet (`/mnt/project-files/t34/gebuehren/`). Nicht gefunden: Gebührenfestsetzung 2019, eigene Gebührenordnung Naturschutz/Forst,
  Regelung zum Straßenbetriebsdienst ab 2027, Genehmigung der Bürgschaft → Fragen an die Verwaltung (Anhänge, Abschnitt 5).
- T20: Pfad 57311 in die Datengrundlage eintragen; Kennung T50. T30: Risiko Kreisentwicklungsgesellschaft in die Risikoliste (Obergrenze Bürgschaft 17,6 Mio. EUR, wahrscheinliche Höhe offen).
- T20.V: `erzeuge_pdf.py --sonder` kennt den Ordner `E_querschnitt` noch nicht; die Lesefassung entstand mit denselben Funktionen außerhalb des Repos.
