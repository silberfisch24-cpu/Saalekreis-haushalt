# Personalkosten: Was treibt den Anstieg?

*T25, Stand 20.12.2026. Erzeugt von `analysen/personalkosten/bericht.py` – nicht von Hand ändern. Modell und Daten: README.md.*

## Kernaussage

Die Entgelte der Tarifbeschäftigten stiegen von 2021 bis 2025 um 12,4 Mio. EUR (+33,6 %).[^1]
Gut die Hälfte davon sind Tarifabschlüsse, ein Drittel sind mehr besetzte Stellen. Die Einstufung der Stellen erklärt nur
4 bis 5 %. Der Hebel des Kreises liegt deshalb bei der Zahl der Stellen und der weichen Stellen, nicht bei der Bewertung.
Läuft der Trend weiter, kostet das Personal 2032 rund 107 Mio. EUR. Werden die Stellen bis 2032 über Abgänge
auf den Stand des Stellenplans 2022 zurückgeführt, sind es rund 86 Mio. EUR.

## Worum es geht

Der Personalaufwand lag 2025 bei 73,8 Mio. EUR und wuchs schneller als geplant.[^2] Die Frage war,
ob der Anstieg aus mehr Köpfen kommt oder aus höheren Einstufungen. Dazu zerlegt das Modell den Anstieg in seine Treiber.

![Treiber des Anstiegs der Entgelte 2021–2025](grafiken/g1_treiber.svg)

**Fakt.** 53 % des Anstiegs kommen aus den Tarifabschlüssen, 32 % aus mehr besetzten
Stellen, 4 % aus dem Gruppenmix und 3 % aus der Angleichung Ost (Schätzung).
Für Stufenaufstiege, weiche Stellen, die Musikschul-Übernahme und Höhergruppierungen einzelner Personen bleiben
zusammen 8 %.[^3] Mit Stufe 6 statt Stufe 3 als Bezug verschieben sich die Anteile nur um wenige Punkte.

**Bewertung.** Stufenaufstiege und Neueinstellungen in niedrigen Stufen heben sich weitgehend auf. 2022 schieden 76 statt
35 geplanter Beschäftigter aus.[^4] Die Einstufung wirkt vor allem über die Tarifmechanik. Der Sockelbetrag 2024 hob die
unteren Gruppen stärker als die oberen, und dort sitzt der Kreis. Das kann der Kreis nicht steuern.

## Einstufung: der Mix verschiebt sich langsam

![Anteile der Gruppenblöcke im Stellenplan](grafiken/g2_gruppenmix.svg)

**Fakt.** Der Anteil von EG 1–8 an den Beschäftigtenstellen sank von 35,1 % (2021) auf 28,2 % (2027).
EG 9a–9c stieg von 37,5 % auf 43,0 %.[^5] Im Plan 2027 stehen 35 Höherbewertungen und 6 Abwertungen.[^6]

**Fakt.** Die echten Neubewertungen stehen als Vermerk im Stellenplan. Von 2021 bis 2026 wurden danach 31 Stellen
zu einem festen Termin höher bewertet, im Plan 2027 kommen 35 dazu. 2020 waren es 56.[^17]
Die Höherbewertungen 2021–2027 kosten zusammen 0,37 bis
0,55 Mio. EUR im Jahr, je nach Erfahrungsstufe. Zum Vergleich: Die Stufenaufstiege allein
kosteten 2022 rund 1,0 Mio. EUR.[^4] Daneben tragen jedes Jahr 11 bis 21 Stellen den Vermerk,
dass sie erst nach dem Ausscheiden der Inhaber tiefer bewertet werden. Einige dieser Vermerke gehen auf Stellenbewertungen ab 2011 zurück.

**Bewertung.** Die Verschiebung ist real, kostet aber wenig, weil die Tabellenwerte der Gruppen 6 bis 9b nahe beieinander liegen.
Die echten Höherbewertungen sind kein großer Kostentreiber. Der Plan 2027 bringt aber so viele wie kein Jahr seit 2020.

## Neben den Entgelten

- Die Sozialversicherung (503200) trägt 18 % des Gesamtanstiegs. Der Arbeitgeberanteil stieg,
  vor allem durch den Zusatzbeitrag der Krankenkassen.[^7]
- Die Versorgungskasse der Beamten (502100) stieg 2021–2025 um 1,13 Mio. EUR, obwohl die Besoldung sank.
  Der Versorgungsverband hebt die Umlage schrittweise bis 2030 auf 60 %, und sie gilt auch für unbesetzte Stellen.[^8]
- Die Honorare der Musikschulen fielen weg, dafür kamen 15,5 befristete Stellen bis Ende 2027. Sie kosten 2027 rund 1,15 Mio. EUR,
  die Landesförderung betrug 2025 rund 0,59 Mio. EUR.[^9]

## Stellschrauben

| Stellschraube | Drehung | Wirkung je Jahr | wer entscheidet |
|---|---|---:|---|
| Tarifabschluss | +1 Prozentpunkt | +0,62 Mio. EUR | Tarifparteien |
| Stellenzahl | 10 besetzte Stellen weniger | −0,84 Mio. EUR | Kreistag |
| Befristete Stellen | 10 von 53 auslaufen lassen | −0,84 Mio. EUR | Verwaltung, Kreistag |
| Wiederbesetzung | Altersabgänge 3 Monate später besetzen | −0,41 Mio. EUR | Verwaltung |
| Höherbewertungen 2027 | nicht vollziehen | −0,19 Mio. EUR | Verwaltung, Kreistag |
| Gruppenmix | Verschiebung einfrieren | −0,15 Mio. EUR | Verwaltung, Kreistag |

Rechenweg je Zeile: `out/stellschrauben.csv`. Stand 2025, ohne künftige Tarifsteigerung.[^10]

## Beamte und Versorgung

**Fakt.** Die Besoldung der Beamten (501100) sank 2021–2025 um 9,5 %, obwohl die Besoldungstabelle
um 13,0 % stieg. Es gab 8,3 % weniger besetzte Beamtenstellen.
Ein Rest von 13,9 % ist aus den Unterlagen nicht zu erklären.[^11]
Die Versorgungsumlage (502100) stieg im selben Zeitraum von 3,89 auf 5,02 Mio. EUR.
Sie wird für jede Planstelle nach der Endstufe berechnet, auch wenn die Stelle frei ist.[^8]

**Schätzung.** Gemessen an den Planstellen entspricht die Umlage 2025 einem Hebesatz von etwa 58 %.
Der Weg zu 60 % ist damit fast gegangen, früher als 2030.[^12] 2025 waren 12,5 Beamtenplanstellen nicht besetzt.
Die Umlage darauf beträgt rund 0,46 Mio. EUR im Jahr.

**Bewertung.** Wer unbesetzte Beamtenplanstellen streicht oder in Tarifstellen umwandelt, spart die Umlage sofort.
Sie wirkt, ohne dass jemand gehen muss.

## Weiche Stellen

**Fakt.** Der Plan 2027 hat 37,5 befristete Stellen ohne Musikschule, dazu 15,5 Musikschulstellen und
15,8 Projektstellen.[^13] Bei 27,0 befristeten Stellen und allen
Musikschulstellen endet die Frist 2027. Bei den Projektstellen enden 8,5 Stellen 2027 und 6,0 Stellen 2028.

**Bewertung.** Jedes Fristende ist eine Entscheidung: verlängern, entfristen oder auslaufen lassen. Bei Projektstellen
endet oft die Förderung, die Aufgabe bleibt. Laufen die befristeten Stellen ohne Musikschule und ohne Projekte aus,
spart das 2032 rund 2,5 Mio. EUR.[^14] Die Musikschule ist eine eigene Entscheidung des Kreistags.

## Wirkung bis 2032

![Personalaufwand: Ist, Plan, Trend und Dämpfung bis 2032](grafiken/g3_pfade_2032.svg)

**Fakt.** 2020–2025 wuchs der Personalaufwand um 5,9 % im Jahr.[^2] Der Plan 2027 rechnet ab 2028 nur
mit 2,1 % im Jahr. Das Modell zerlegt den Trend in Tarif, Stellen und Rest und rechnet ab 2028 mit 3 % Tarif.[^15]
So kommt es 2032 auf 107,5 Mio. EUR. Die Haushaltsszenarien schreiben den Trend 2020–2025 unverändert fort und kommen auf
109,1 Mio. EUR, weil der Tarif dort mit dem höheren Wert der Vergangenheit läuft.

| Stellschraube | 2032 | Summe 2028–2032 |
|---|---:|---:|
| Stellen ab 2027 einfrieren | −8,8 Mio. EUR | −24,8 Mio. EUR |
| Stellen einfrieren und bis 2032 auf Soll 2022 senken, nur über Abgänge | −18,4 Mio. EUR | −52,2 Mio. EUR |
| Einstufung und Struktur: Drift halbieren | −2,1 Mio. EUR | −5,9 Mio. EUR |
| Altersabgänge 3 Monate später besetzen | −0,7 Mio. EUR | −2,5 Mio. EUR |
| Dämpfungspaket (Zeilen 2 bis 4) | −21,2 Mio. EUR | −60,6 Mio. EUR |
| zum Vergleich: Tarif 1 Punkt niedriger | −5,1 Mio. EUR | −14,4 Mio. EUR |

**Bewertung.** Mit eingefrorenen Stellen wächst das Personal noch um 3,8 % im Jahr, weil Tarif und Struktur weiterlaufen.
Unter die angestrebten 3,5 % kommt es nur, wenn zusätzlich Stellen über Abgänge wegfallen oder die Struktur gebremst wird.
Mit dem Dämpfungspaket wächst das Personal ab 2027 um 1,1 % im Jahr. Bis 2032 gehen voraussichtlich
rund 100 Beschäftigte in Rente, dazu kommen die übrigen Abgänge.[^16] Kündigungen braucht der Weg nicht.
Der Plan 2027 setzt ab 2028 ein Wachstum voraus, das nur wenig über dem Dämpfungspaket liegt. Ohne solche Maßnahmen ist er nicht zu halten.

## Grenzen

Die Stufenverteilung steht in keiner Haushaltsunterlage, deshalb stecken die Stufen im Rest. Die befristeten Stellen sind nur
als Stellenplan bekannt, Verlängerungen und Entfristungen nicht. Die Angleichung Ost, der Hebesatz der Versorgungsumlage
ab 2023 und der Tarif ab 2028 sind geschätzt. Wie viele Abgänge es außer den Renten gibt, steht nur für einzelne Jahre in den Unterlagen.

[^1]: Sachkonto 501200, Summe der Teilergebnispläne: Ist 2021 HH2023_HP, Ist 2025 HH2027_T1.
[^2]: Zeile 10 Gesamtergebnisplan, HH2027_T1 S. 120; analysen/langfristlinien/BERICHT.md, Abschnitt 5.
[^3]: Logarithmische Zerlegung, Tarif aus TVöD-VKA- und SuE-Tabellen (Jahresmittel), Besetzung am 30.06. aus Stellenplan Teil B; `out/zerlegung_501200.csv`.
[^4]: JA2022 S. 49 (PDF-Seite); Stufenaufstiege 2022: HH2022_HP S. 39.
[^5]: Stellenplan Teil B, Spalte Soll, HH2022_HP bis HH2027_T1.
[^6]: HH2027_T1 S. 126–135.
[^7]: Sachkonto 503200, `out/zerlegung_konten.csv`; Beitragssätze Projektordner t25/quellen (Parameter P31–P35).
[^8]: HH2021_T1 S. 40; Satzung Kommunaler Versorgungsverband LSA § 33 (Projektordner t25/quellen/kvsa).
[^9]: JA2024 S. 65; BV 845/2025 S. 1–2 (Projektordner t25/quellen/ratsinfo).
[^10]: Aufwand je besetzter Stelle 2025 = Personalaufwand Zeile 10 (HH2027_T1 S. 120) / 879,862 besetzte Stellen (HH2027_T1 S. 38).
[^11]: Logarithmische Zerlegung wie bei den Entgelten, Besoldungstabelle A Sachsen-Anhalt (Jahresmittel, Stufe 6; Gegenrechnung Stufe 8), Besetzung am 30.06. aus Stellenplan Teil A; `out/beamte.csv`.
[^12]: Umlage 502100 geteilt durch 12 × Endstufe × Planstellen A, angepasst an den Hebesatz 2021 von 48 % (HH2021_T1 S. 40); `out/versorgung.csv`. Hebesätze ab 2023 stehen in keiner Haushaltsunterlage.
[^13]: Stellenplan 2027, befristete Stellen und Projektstellen mit Frist (HH2027_T1); `out/fristende_2027.csv`.
[^14]: Besetzte befristete Stellen am 01.10.2026 nach Fristende × Aufwand je besetzter Stelle; `out/projektion_hebel.csv`.
[^15]: Ausgangspunkt Plan 2027 (HH2027_T1 S. 120) und besetzte Stellen am 30.06.2026; Trend wie Szenario B1-a der Haushaltsszenarien; `out/projektion.csv`.
[^16]: HH2027_T1 S. 41 (Altersabgänge 2027–2032); JA2022 S. 49 und JA2023 S. 54 (Abgänge insgesamt).
[^17]: Vermerke „künftig umzuwandeln“ im Stellenplan HH 2020–2027 (2020 aus den Anlagen je Teilplan); Wert je Jahr = Zahl der Stellen × Abstand der Tabellenwerte 2025 (Tarif Stufe 3 bis 6, Besoldung Stufe 6 bis 8) × 12,75 Monate × Arbeitgeberanteil; `out/neubewertungen.csv`.
