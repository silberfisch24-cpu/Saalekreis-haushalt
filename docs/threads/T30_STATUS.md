# T30 – Status

**Auftrag (21.12.2026, Christian):** Übergreifende Risikoanalyse aus DB und Gesamtanalyse: Sind die Risiken in der mittelfristigen
Finanzplanung ausreichend abgebildet? Wenn nicht, welche Wirkung auf die Haushalte bis 2032, unter welchen Umständen und mit welcher
Wahrscheinlichkeit (niedrig/mittel/hoch)? Plan, Kennung T30 und Pfad `analysen/risiken/` vom Koordinator freigegeben.

**Stand 21.12.2026:** Bericht `analysen/risiken/BERICHT.md`, Generator `erzeuge_t30.py` (in GENERATOREN), Ausgaben `out/`
(Register 16 Risiken, Fälle 2032: Plan 54,6 / günstig 91,9 / erwartbar 128,5 / ungünstig 159,7 Mio. EUR; EK negativ ab 2029).
Ohne Doppelzählung: Gruppe A = Zerlegung T19 B1-a minus B0 (63,5 Mio. 2032), Gruppe B zusätzlich.

**Befunde an T0/T20:**
- Teil V Werterhaltung (bis ~13 Mio./J) ist nicht additiv zur Lücke, sondern erklärt den größten Teil der übrigen Bereiche
  (Werterhaltung 2023→2025 +15,2 von +18,4 Mio.). Vorschlag Abschlussrechnung: benannter Teil des Balkens „übrige“, Gruppe B als Risikoband.
- Klinikum (E-13, bisher ohne Bearbeiter): WP-Fehlbeträge 2026–2028, Liquiditätsdarlehen Kreis 10 Mio. bis 31.12.2029,
  31,75 Mio. Investitionen ungedeckt (HH2027_T2WP S. 79, 80, 87) – größtes Einzelrisiko außerhalb des Modells.
- Unterhaltsvorschuss: Rückgriff Plan 2,8 vs. Ist 2025 0,92 (Konto 34111.421299).

- Förderprojekte (Liste T26, Kategorie A 4,06 Mio.): Schulsozialarbeit 2,78 Mio. als B6 „hoch“ (Kreistag 2022/2024), übrige 1,27 Mio. B7 „mittel“.

- Kassenkredit (Christian 21.12. 14:18, Basis B-04 aus #365): B10 Zinsen auf den Kassenkredit des Plans (hoch, 5,5–7,5 Mio. 2032),
  B9 Zinsänderung +1 Prozentpunkt (niedrig, bis 3,9 Mio. 2032), Kreditrahmen/Aufsicht ohne eigenen Betrag (hoch: Höchstbetrag 20 Mio.
  ab 2028 überschritten, Genehmigungsgrenze ab 2029). Fall „günstig“ enthält jetzt auch die B-Risiken „hoch“ (untere Werte).

**Abhängigkeit:** Generator liest `gesamtanalyse/V_vermoegen/eingabe/foerderprojekte_2027.csv` aus PR #354 (T26); Gate erst nach dessen Merge grün.
**Lokal:** `scripts/pruefen.py` hängt im Container (bekannt), Generator deterministisch geprüft; maßgeblich ist die CI-Action.
