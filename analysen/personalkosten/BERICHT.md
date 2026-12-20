# Personalkosten: Was treibt den Anstieg?

*T25, Stand 20.12.2026. Erzeugt von `analysen/personalkosten/bericht.py` – nicht von Hand ändern. Modell und Daten: README.md.*

## Kernaussage

Die Entgelte der Tarifbeschäftigten stiegen von 2021 bis 2025 um 12,4 Mio. EUR (+33,6 %).[^1]
Gut die Hälfte davon sind Tarifabschlüsse, ein Drittel sind mehr besetzte Stellen. Die Einstufung der Stellen erklärt nur
4 bis 5 %. Der Hebel des Kreises liegt deshalb bei der Zahl der Stellen und der weichen Stellen, nicht bei der Bewertung.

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
**Bewertung.** Die Verschiebung ist real, kostet aber wenig, weil die Tabellenwerte der Gruppen 6 bis 9b nahe beieinander liegen.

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

## Grenzen

Die Stufenverteilung steht in keiner Haushaltsunterlage, deshalb stecken die Stufen im Rest. Die befristeten Stellen sind nur
als Soll bekannt. Die Angleichung Ost ist geschätzt.

[^1]: Sachkonto 501200, Summe der Teilergebnispläne: Ist 2021 HH2023_HP, Ist 2025 HH2027_T1.
[^2]: Zeile 10 Gesamtergebnisplan, HH2027_T1 S. 120; analysen/langfristlinien/BERICHT.md, Abschnitt 5.
[^3]: Logarithmische Zerlegung, Tarif aus TVöD-VKA- und SuE-Tabellen (Jahresmittel), Besetzung am 30.06. aus Stellenplan Teil B; `out/zerlegung_501200.csv`.
[^4]: JA2022 S. 49 (PDF-Seite).
[^5]: Stellenplan Teil B, Spalte Soll, HH2022_HP bis HH2027_T1.
[^6]: HH2027_T1 S. 126–135.
[^7]: Sachkonto 503200, `out/zerlegung_konten.csv`; Beitragssätze Projektordner t25/quellen (Parameter P31–P35).
[^8]: HH2021_T1 S. 40; Satzung Kommunaler Versorgungsverband LSA § 33 (Projektordner t25/quellen/kvsa).
[^9]: JA2024 S. 65; BV 845/2025 S. 1–2 (Projektordner t25/quellen/ratsinfo).
[^10]: Aufwand je besetzter Stelle 2025 = Personalaufwand Zeile 10 (HH2027_T1 S. 120) / 879,862 besetzte Stellen (HH2027_T1 S. 38).
