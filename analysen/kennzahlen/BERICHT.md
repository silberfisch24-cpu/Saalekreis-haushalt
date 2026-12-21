---
id: T28-B
titel: Kennzahlen im Haushalt 2027 – was sie aussagen, vorhersagen und steuern
stand: 2026-12-21 (Entwurf zur Zwischenabnahme)
daten: bewertung_kennzahlen.csv, bewertung_ziele.csv, bewertung_produkte.csv, produkte_recherche.csv, vorbilder.csv
---

# Kennzahlen im Haushalt 2027: Aussage, Vorhersage, Steuerungskraft

## Kernaussage

1. **Der Haushalt 2027 zählt, er steuert nicht.** Von 490 Grund- und Kennzahlen messen 254 Mengen und 195 Kosten;
   nur 3 messen Qualität oder Wirkung (zwei Kontrollquoten, die Rückholquote beim Unterhaltsvorschuss) [R]. 48 der
   147 Produkte haben gar keine Zahl; sie tragen 13 % des Zuschussbedarfs, darunter die IT mit 9,4 Mio. EUR [R].[^q1]
2. **Die Planwerte sind meist fortgeschrieben.** 411 von 490 Planwerten sind von 2027 bis 2030 gleich [R]. Wo ein
   echter Vergleich Plan 2025 gegen Ist 2025 möglich ist (204 Zahlen), trifft der Plan nur bei 85 auf 10 % genau; die
   typische Abweichung liegt bei 15 % [R].[^q2] Die Kennzahlen taugen damit kaum zur Vorhersage.
3. **Die „Ist“-Kennzahlen der Schulen stimmen nicht mit ihren eigenen Grundzahlen.** Nur 23 von 96 Stückkosten- und
   Klassenstärkewerten für 2025 lassen sich aus den Grundzahlen nachrechnen; im Plan 2027 sind es 92 von 96 [R].
   Das „Ergebnis“ ist dort offenbar ein Planwert oder Vorjahreswert, kein Ist.
4. **Die Ziele sind Aufgaben, keine Ziele.** 105 der 139 Produkte mit Zielen beschreiben nur Aufgaben oder Maßnahmen;
   15 nennen ein messbares Ziel mit Richtung (z. B. Musikschule Halle: 350 auf 380 Jahreswochenstunden) [E]. Nur in
   20 Produkten taucht eine Kennzahl im Ziele-Text auf [R].
5. **Bessere Kennzahlen gibt es, und sie sind nicht teuer.** Für 105 Produkte mit 87 % des Zuschussbedarfs fanden sich
   Vorbilder mit Quelle, überwiegend zu Leistung und Wirkung (PRODUKTE.md).[^q3] Abschnitt 5 schlägt je großem und
   freiwilligem Produkt eine Leitkennzahl mit Zielwert vor [KI].

## 1. Wie bewertet wurde

- **Raster W6** (WISSENSBASIS.md)[^q4]: Ebene (Kontext, Input, Prozess, Output, Wirkung, Finanz) und je 0–3 Punkte für
  **Aussage** (drückt sie das Ziel aus?), **Vorhersage** (trifft der Plan das Ist, läuft sie dem Aufwand voraus?) und
  **Steuerung** (beeinflussbar, mit Zielwert, mit einem Ziel verknüpft?).
- **Regeln** stehen im Generator `erzeuge_bewertung.py` [E]. Kurz: Verhältniszahlen mit Bezug zum Zweck erhalten
  Aussage 2; Aussage 3 und Steuerung 2 nur, wenn der Plan sich bis 2030 bewegt und die Kennzahl im Ziele-Text steht.
  Vorhersage 2 heißt: Plan 2025 und Plan 2024 trafen das Ist auf 10 % (Arbeitsannahme). Frühindikatoren (Stufe 3)
  ließen sich aus dem Haushalt nicht belegen.
- **Daten**: HH 2027 Teil I (Grund-/Kennzahlen, Ziele), dazu Plan 2024/2025 aus HH 2025 und Ist 2024 aus HH 2026
  (`vorjahre/`). Zahlen, bei denen das „Ist“ genau dem Plan entspricht (136 Fälle), zählen nicht als echter
  Plan-Ist-Vergleich.
- **Grenzen**: Die Regeln sind grob; Grenzfälle sind möglich (z. B. Wortgleichheit mit dem Ziele-Text). Die
  Vorbilder stützen sich überwiegend auf Suchauszüge (◇).

## 2. Ergebnis für alle 490 Grund- und Kennzahlen

| Ebene | Anzahl | Beispiel |
|---|---:|---|
| Output (Menge, Fälle, Nutzer) | 254 | Schülerzahl, Kfz-Zulassungen, Besucherzahlen |
| Finanz (Stückkosten, Deckung) | 101 | Bewirtschaftungskosten je qm, durchschn. Aufwendungen je stationäre Hilfe |
| Input (Kosten absolut) | 94 | Aufwendungen KdU, Bewirtschaftungskosten |
| Kontext (exogen, Bestand) | 38 | Bruttogrundfläche, Einwohnerzahl, Länge Kreisstraßen |
| Prozess / Qualität | 2 | Erfüllungsstand kontrollierte Heime bzw. Kitas |
| Wirkung | 1 | Rückholquote Unterhaltsvorschuss |

| Stufe | Aussage | Vorhersage | Steuerung |
|---|---:|---:|---:|
| 0 | 41 | 3 | 40 |
| 1 | 324 | 390 | 437 |
| 2 | 121 | 97 | 13 |
| 3 | 4 | 0 | 0 |

**Lesart:** Zwei Drittel der Zahlen beschreiben nur Umfang oder Kosten (Aussage 1). Die 125 Zahlen mit Aussage 2
oder 3 sind fast alle Stückkosten der Schulen und der Jugendhilfe. Steuerungskraft im Sinne von Zielwert plus
Zielbezug haben 13 Zahlen in 8 Produkten.

**Plan gegen Ist 2025** (nur echte Vergleiche, ohne Kontextzahlen und ohne nicht nachrechenbare Schulkennzahlen):
204 Zahlen, 85 davon (42 %) auf 10 % genau; der Plan lag 50-mal mehr als 10 % zu hoch und 69-mal mehr als 10 % zu
niedrig [R]. Beispiele: Burg Querfurt plante 2025 mit 30.000 Besuchern, es kamen 47.830 (HH2025_T1 S. 516; HH2027_T1
S. 501); die Volkshochschule plante 16.000 Kursstunden, es wurden 10.612 (HH2025_T1 S. 480; HH2027_T1 S. 465); beim Kita-Aufwand und bei den Kosten der
Unterkunft traf der Plan dagegen auf 4 % genau [R].

**Ziele** (147 Produkte, 394 Zielsätze) [E]:

| Art | Produkte |
|---|---:|
| nur Aufgabe oder Maßnahme („Sicherstellung …“, „Durchführung …“) | 105 |
| Ziel mit Richtung, aber ohne Maß („Verbesserung …“) | 19 |
| messbares Leistungs- oder Wirkungsziel | 15 |
| kein Ziel genannt | 8 |

## 3. Heruntergebrochen auf die Teilhaushalte

Je Produkt und Kennzahl: `bewertung_produkte.csv`, `bewertung_kennzahlen.csv`.

| Teilhaushalt | Produkte | Zuschuss 2027 Mio. EUR | mit Grund-/Kennzahlen | Grund-/Kennzahlen | davon Verhältniszahlen | Produkte Aussage ≥ 2 | Produkte Steuerung ≥ 2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 Verwaltungssteuerung | 6 | 3,8 | 1 | 8 | 0 | 0 | 0 |
| 02 Interner Service | 15 | 22,7 | 6 | 8 | 0 | 0 | 0 |
| 03 Sicherheit und Ordnung | 5 | 5,1 | 2 | 20 | 0 | 0 | 1 |
| 04 Schulen und Sport | 38 | 46,8 | 35 | 244 | 104 | 32 | 1 |
| 05 Kultur | 7 | 4,4 | 2 | 2 | 0 | 0 | 1 |
| 06 Soziales | 29 | 47,6 | 18 | 32 | 0 | 0 | 0 |
| 07 Jugendamt | 17 | 74,0 | 16 | 72 | 15 | 9 | 3 |
| 08 Gesundheit | 7 | 7,2 | 4 | 26 | 1 | 1 | 2 |
| 09 Räumliche Planung | 15 | 6,5 | 8 | 61 | 1 | 0 | 0 |
| 10 zentrale Finanzleistungen | 2 | -201,8 | 1 | 1 | 0 | 0 | 0 |
| 99 Querbudgets Hochbau/Tiefbau | 6 | 18,6 | 6 | 16 | 5 | 2 | 0 |

**Lesart:** Nur die Schulen (TH 04) und das Jugendamt (TH 07) haben Verhältniszahlen in nennenswerter Zahl. Soziales
(TH 06, 47,6 Mio. EUR) hat 32 Zahlen, keine davon eine Verhältniszahl. Die Querschnittsbereiche (TH 01, 02) mit
26,5 Mio. EUR haben zusammen 16 Zahlen.

## 4. Die großen Zuschussprodukte

| Produkt | Zuschuss 2027 | Heute im Haushalt | Bewertung A/V/S | Lücke |
|---|---:|---|---|---|
| 36331 Hilfen zur Erziehung | 34,6 Mio. | Fälle und Aufwand je Hilfeart, Aufwand je Fall und Monat | 3/1/2 | keine Fallquote je 1.000 Einwohner unter 21, keine Dauer, kein Ziel-Ist |
| 36111 Kita | 17,8 Mio. | Gesamtaufwand, Erstattung Elternbeiträge | 2/2/2 | keine Betreuungsquote, kein Platz-Soll |
| 31211 Kosten der Unterkunft | 15,1 Mio. | Bedarfsgemeinschaften, Aufwand, Erträge | 1/2/1 | kein Aufwand je Bedarfsgemeinschaft, keine § 48a-Kennzahlen |
| 54711 ÖPNV | 14,8 Mio. | Investitionszuweisungen | 1/1/1 | keine Fahrgäste, kein Zuschuss je Fahrgast |
| 24111 Schülerbeförderung | 14,2 Mio. | Schüler, Fahrschüler | 1/2/1 | kein Aufwand je Fahrschüler, keine Fahrzeit |
| 11161 IT | 9,4 Mio. | nichts | 0/0/0 | keine Zahl |
| 36343 Eingliederungshilfe § 35a | 8,5 Mio. | Fälle und Aufwand je Fall | 2/1/1 | keine Fallquote, keine Dauer |
| 24321 Zentrale schulbezogene Leistungen | 7,6 Mio. | Zahl der Einrichtungen | 1/1/1 | kein Bezug zur Leistung |
| 54211 Kreisstraßen | 7,6 Mio. | Länge, Unterhaltung je km | 2/1/1 | kein Straßenzustand |
| 11171 Immobilien | 7,1 Mio. | Flächen, Kosten je qm | 2/1/1 | kein Zielwert, kein Zustand |
| 11141 Personal | 7,0 Mio. | Dauerstellen | 1/2/1 | keine Besetzungsdauer, keine Fluktuation |

Belege: HH2027_T1 Produktseiten (Spalte `beleg` in `bewertung_kennzahlen.csv`); A/V/S = beste Stufe im Produkt.

## 5. Freiwillige Leistungen

Die 15 freiwilligen Produkte kosten 2027 zusammen 10,1 Mio. EUR Zuschuss [R]. Sieben davon haben eine Nutzerzahl
(drei Museen, drei Musikschulen, Volkshochschule), acht haben keine Zahl. Die Analyse der Kosten je Nutzer liegt bei T5
(analysen/aufgabenart/freiwillig/je_nutzer.csv); hier geht es um die Kennzahl selbst.

| Produkt | Heute | Zuschuss je Nutzer 2027 | Was fehlt | Vorschlag Leitkennzahl [KI] |
|---|---|---:|---|---|
| 25212 Burg Querfurt | Besucher (Ist 2025 47.830, Plan 50.000) | 34 EUR | zahlende Besucher, Eigenfinanzierung | zahlende Besucher mit Zielwert, Erlös je Besucher, Zuschuss je Besucher |
| 25211 Schloss Merseburg | Besucher (12.110) | 67 EUR | wie oben | wie oben, dazu Schulklassen aus dem Kreis |
| 25213 Kreisbauernmuseum | Besucher (1.529) | 132 EUR | wie oben | Zuschuss je Besucher mit Obergrenze |
| 26311–26313 Musikschulen | Schüler | 907–1.491 EUR | Jahreswochenstunden, Auslastung der Lehrkräfte | Auslastung = erteilte Wochenstunden ÷ (30 × Lehrkraftstellen); Warteliste |
| 27111 Volkshochschule | Kurse, Teilnehmer, Kursstunden | 54 EUR je Kursstunde | Ausfallquote, Reichweite | Kursstunden mit Mindestziel; Ausfallquote |
| 28121 Kulturförderung | nichts | – | Hebelwirkung | geförderte Projekte und Kofinanzierung je Förder-Euro |
| 42111 Sportförderung | nichts | – | Reichweite | geförderte Mitglieder, Förderung je Kind |
| 57511 Tourismus, 57111 Wirtschaftsförderung | nichts | – | Leistung | Übernachtungen; betreute Unternehmen, Ansiedlungen |
| 53611 Breitband | nichts | – | Wirkung | Anteil Haushalte mit Gigabit |
| 11114, 11183, 35172 | nichts | – | Leistung | je eine Leistungszahl (Beratungen, Reichweite) |

Zuschuss je Nutzer: T5, je_nutzer.csv (HH2027_T1 S. 497–518, 465–468). **Beispiel aus dem Auftrag:** Ein Ziel
„40.000 zahlende Besucher Burg Querfurt“ ist ein Leistungsziel (Output) und passt in dieses Raster als Leitkennzahl
mit Zielwert. Heute zählt der Haushalt alle Besucher und schreibt 50.000 bis 2030 fort; zahlende Besucher weist er
nicht aus (S. 501). Vertiefung Musikschule: VORAB_MUSIKSCHULE.md.

## 6. Was der Kreis ändern kann [KI]

1. **Je Produkt eine Leitkennzahl mit Zielwert** statt vieler Mengen: Leistung oder Wirkung, mit Zielpfad bis 2030.
   Vorbilder in `vorbilder.csv`; für SGB II die gesetzlichen Kennzahlen nach § 48a SGB II.
2. **Ist rechnen, nicht übernehmen:** Kennzahlen im „Ergebnis“ aus den Ist-Grundzahlen bilden (Schulen).
3. **Ziele als Ziel schreiben:** „von … auf … bis …“ (Muster: Musikschule Halle, Burg Querfurt Besucher).
4. **Plan-Ist berichten:** Abweichung über 10 % im nächsten Plan kurz begründen.
5. **Lücken zuerst bei den großen Beträgen schließen:** IT, ÖPNV, Schülerbeförderung, KdU, Hilfen zur Erziehung.

## Quellen

[^q1]: Haushaltsplan 2027 Teil I (HH2027_T1, BV 062/2026), Produktseiten; Werte je Zahl in `bewertung_kennzahlen.csv`.
[^q2]: Haushaltsplan 2025 und 2026 Teil I (HH2025_T1, HH2026_T1), gelesen mit scripts/extract_produkte.py (`vorjahre/`).
[^q3]: Vorbilder: `recherche/vorbilder_A-C.md` (URLs je Zeile), Auswertung PRODUKTE.md.
[^q4]: Raster: WISSENSBASIS.md, Abschnitt W6.

[R] = eigene Rechnung aus belegten Zahlen. [E] = regelbasierte Einstufung. [KI] = Vorschlag.
