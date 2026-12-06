# Vollständigkeitsabgleich Transferkonten HH 2027 (Ist 2025 bis 2030)

Stand 06.12.2026 · Quelle HH2027_T1 (Beschlussvorlage BV 062/2026) · Skript `abgleich.py`, Einstufung `einstufung.csv`

## Kernaussage

Alle 199 Transferkonten der Teilergebnispläne sind erfasst. Jedes Konto ist genau einmal einer Gemeinde zugeordnet
oder als „kreisweit“, „außerhalb“ bzw. „offen“ eingestuft. Ihre Summe stimmt in jedem Jahr von 2025 bis 2030 mit der
Zeile 13 „Transferaufwendungen“ des Gesamtergebnisplans überein, die Differenz ist 0 (S. 120). Dasselbe gilt für die
Investitionszuwendungen in Zeile 21 des Gesamtfinanzplans (S. 121). Offen bleiben 2027 rund 66 Mio. €. Davon sind
58 Mio. € Kita-Zahlungen und 6,2 Mio. € die Linie 5.

## Ergebnis 2027 (Block A, Transferaufwendungen 202,1 Mio. €)

| Einstufung | Konten | 2027 |
|---|---:|---:|
| Gemeinde mit Beleg | 8 | 0,61 Mio. € (Bad Lauchstädt 410 T€, Petersberg 184 T€, Bad Dürrenberg 8 T€, Merseburg 7 T€) |
| kreisweit: Individualleistungen an Personen (Konten 533…/539…) | 130 | 98,1 Mio. € |
| kreisweit: übrige (ÖPNV-Busverkehr, Verbände, Antragsförderung, Projekte) | 47 | 37,2 Mio. € |
| außerhalb (VHS Halle) | 1 | 37 T€ |
| offen | 13 | 66,2 Mio. € |

Merseburg erhält 2025 zusätzlich den Investitionszuschuss an das Klinikum von 2,0 Mio. € (Vorgabe Christian, S. 96).
Ab 2026 ist dieser Zuschuss nicht mehr geplant.

**Block B (Investitionszuwendungen, Finanzplan Z. 21):** Querfurt erhält 2027 55 T€ und 2028 221 T€ als Eigenanteil zum
Städtebaulichen Denkmalschutz (S. 108–109). Dazu kommen zwei Kreuzungsvereinbarungen mit der LSBB: Bad Dürrenberg mit
270 T€ im Jahr 2027 und Bad Lauchstädt mit 450 T€ im Jahr 2029 (S. 112). Ein Rest von 4,7 T€ im Ist 2025 hat keine
Maßnahmenzeile und steht deshalb auf „offen“.

**Block C (Erstattungen an Gemeinden, Konten 5452…, Zeile 14):** 21 Konten mit zusammen 9,4 Mio. € im Jahr 2027. Alle
stehen auf „offen“, weil der Plan keine Empfänger nennt. Der größte Posten ist die Geschwisterregelung nach KiFöG mit
5,6 Mio. € (S. 630). Ein Abgleich gegen eine Gesamtsumme ist hier nicht möglich, weil Zeile 14 auch andere Konten
enthält.

## Offene Posten (zur Entscheidung)

| Konto | Posten | 2027 | Warum offen |
|---|---|---:|---|
| 36111.531207 | Kita, laufende Zuweisungen an Gemeinden | 39,3 Mio. € | Aufteilung je Gemeinde nicht im Plan (S. 630) |
| 36111.531700 / .531809 | Kita, Zuschüsse an private und freie Träger | 17,9 Mio. € | Einrichtungen nicht im Plan |
| 36111.531204 / .531824 | Kita, Investitionszuschüsse | 1,0 Mio. € | Empfänger nicht im Plan |
| 54711.531602 | Straßenbahn Linie 5 (enthält 2,8 Mio. € durchgeleitete Landes-Investitionsmittel) | 6,2 Mio. € | Strecke durch Merseburg, Leuna, Bad Dürrenberg und Schkopau; der Plan teilt nicht auf (S. 70–71, 618) |
| 36251.531207 / .531809 | Jugendarbeit § 31 KJHG, Gemeinden und Träger | 1,2 Mio. € | Aufteilung nicht im Plan |
| 36311.531809 | Schulsozialarbeit und Projekte an Schulen | 0,6 Mio. € | Schulen nicht genannt |
| 12621.531200, 36311.531207, 41441.531207 | Brandschutz, Jugendsozialarbeit und Gesundheitsschutz an Gemeinden | 0,09 Mio. € | Empfänger nicht im Plan |

## Regeln der Einstufung

- **Gemeinde** nur mit Beleg im Plan: Empfänger oder Standort ist genannt. Bei einem Produkt mit festem Standort gilt
  der Standort.
- **kreisweit**: Die Leistung wirkt im ganzen Kreis, oder der Empfänger ist kreisweit tätig. Dazu gehören
  Individualleistungen an Personen, deren Wohnort der Plan nicht nennt, und Antragsförderung nach Richtlinie, deren
  Empfänger erst im Vollzug feststehen. Nach Vorgabe Christian (06.12.2026) zählen auch Radverkehrsführung
  (Umsetzung kann je Gemeinde unterschiedlich sein) und Haltestellenförderung (nähere Zahlen fehlen) als kreisweit.
- **offen**: Das Geld fließt an mehrere Orte. Eine Aufteilung nach Orten wäre möglich, steht aber nicht im Plan.
  Es gibt keine Schätzung.
- Die beiden Messeposten („Veranstaltungen Personalentwicklung“ 11141, „gewerbliche Messen“ 57111.527100) sind
  Sachaufwand und keine Transferkonten. Für das Nachschlagewerk gilt die Vorgabe „kreisweit“ trotzdem.

## Grenzen

- Die Werte stammen aus der Datenbank (Ebene Konto). Vor dem Merge sind sie unabhängig gegen die Druckseiten zu
  prüfen (P).
- Die Einstufung „kreisweit“ für Individualleistungen ist eine Lesart. Sie gehört zur Entscheidung, falls diese
  Leistungen nach Wohnort gezeigt werden sollen. Der Plan enthält dazu keine Daten.
