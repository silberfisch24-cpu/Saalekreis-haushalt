# Eigene Einrichtungen mit Standort: laufender Betrieb je Gemeinde (Ist 2025 bis 2030)

Stand 06.12.2026 · Quelle HH2027_T1 (Beschlussvorlage BV 062/2026) · Skript `standorte.py`, Ergänzungen `einstufung.csv`

## Kernaussage

Die Gemeindeansicht zeigte bisher nur Zuschüsse und die Anlagen 2 bis 4. Was der Kreis selbst am Ort betreibt, fehlte,
zum Beispiel die Burg Querfurt (Zuschussbedarf 2027 1,72 Mio. €, S. 504). Jetzt ist jedes der 147 Produkte genau einmal
eingestuft: 38 haben einen Standort in einer Gemeinde, eines liegt außerhalb (Musikschule Halle), und 108 Produkte
wirken kreisweit. Die Summe aller Produkte stimmt in jedem Jahr von 2025
bis 2030 mit den Zeilen 9, 13, 16 und 17 des Gesamtergebnisplans überein, der Rest ist 0 (S. 120).

## Was als „laufender Betrieb“ zählt

Ordentliche Aufwendungen des Produkts (Z. 17) ohne
- bilanzielle Abschreibungen (Z. 16), sonst doppelt mit den Investitionen der Anlage 3,
- Transferaufwendungen (Z. 13), die im Transferabgleich (`analysen/abgleich_transfers`) einzeln stehen,
- Erhaltungsaufwand der Anlage 2 mit diesem Produkt, der in der Ansicht eine eigene Spalte hat,
- Erstattungen an Gemeinden (Konten 5452…, Z. 14), die im Transferabgleich als Block C stehen (2027 9,38 Mio. €).

Interne Leistungsverrechnungen (Z. 23/24) bleiben außen vor. Für 2025 nennt Anlage 2 kein Ist. Der Betrieb 2025 enthält
deshalb den Erhaltungsaufwand, ohne dass er doppelt zählt. Daneben stehen die ordentlichen Erträge (Z. 9) und der
Zuschussbedarf laut Plan (Z. 25).

## Ergebnis 2027

| Einstufung | Produkte | Betrieb 2027 |
|---|---:|---:|
| Gemeinde (Standort laut Plan) | 38 | 18,77 Mio. € |
| außerhalb (Musikschule „Carl Loewe“ Halle) | 1 | 1,07 Mio. € |
| kreisweit (ohne festen Standort) | 108 | 245,91 Mio. € |
| zusammen | 147 | 265,75 Mio. € |

Probe 2027: Betrieb 265,75 + Transfers Z. 13 202,15 + Erstattungen 9,38 + Abschreibungen 17,95 + Anlage 2 der Produkte
ergibt die ordentlichen Aufwendungen Z. 17 von 515,28 Mio. € (S. 120).

Beispiel Burg Querfurt 2027: Aufwand 2,21 Mio. € abzüglich Abschreibungen 0,60 Mio. € und Anlage 2 0,05 Mio. € ergibt
einen Betrieb von 1,55 Mio. €. Der Zuschussbedarf nach Erträgen und interner Verrechnung beträgt 1,72 Mio. € (S. 502–504).

## Einstufung

- **Standort:** aus der Ortszuordnung der Datenbank (E-010, Produktstandort aus Produktname bzw. Anlagenzeilen).
  Ergänzt sind das Kreisbauernmuseum (Querfurt, Zuordnung T5, S. 505), die Musikschule Halle (außerhalb, S. 516) und
  die GB-Schule Merseburg/Mücheln (zwei Standorte laut Name, nicht aufgeteilt, S. 447).
- **Drei Schulen ohne Ort im HH 2027:** Die Anlage 2 des HH 2026 nennt ihn. Die Sekundarschule „An der Doppelkapelle“
  liegt in Landsberg (HH2026_T1 S. 100), die Sekundarschule „An der Weinstraße“ in Höhnstedt, Ortsteil von Salzatal
  (S. 101), und die Gemeinschaftsschule „J. G. Borlach“ in Bad Dürrenberg (S. 103). HH 2025 (S. 95, 96, 98) und
  HH 2020/2021 nennen dieselben Orte.
- **kreisweit:** Verwaltung, Soziales, Jugendhilfe, Schülerbeförderung, Kreisstraßen-Betrieb u. a. Die
  Kreisstraßen-Maßnahmen mit Ort stehen einzeln in Anlage 2 und 3.

## Grenzen

- Die Werte stammen aus der Datenbank (Ebene Produkt). P prüft sie vor dem Merge gegen die Druckseiten.
- Die Mischnutzung von Hallen (Annahme 80 % Schule, 20 % Vereine) ist hier nicht aufgeteilt. Die ganze Halle zählt zum Ort.
