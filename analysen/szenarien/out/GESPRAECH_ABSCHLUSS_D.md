# Abschlussrechnung Teil D – Kurzfassung für das Gespräch (vorläufig, tiefe QA läuft)

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py` (Stand main nach #459). Mio. EUR des jeweiligen Jahres, keine Maßnahmen außer belegten Kapitelposten und Personal-Stopp T25. Kreisumlage (KU) gestuft +4/+4/+7/+7/+10 Punkte 2028–2032. Herleitung: ABSCHLUSS_D_VORLAEUFIG.md.

## Hauptzahl 2032

| | Ergebnis | Eigenkapital | Kassenkredit höchstens | EK erstmals negativ |
|---|---:|---:|---:|---|
| realistisch, mit KU | **−25,2** | −85,9 | 124,0 | 2030 |
| Best Case, mit KU | **−11,8** | −44,0 | 81,2 | 2030 |
| ohne KU (real / Best) | −60,3 / −47,0 | −188,2 / −146,3 | 226,4 / 183,6 | 2029 / 2029 |

## Spanne und Empfindlichkeit (2032 mit KU, realistisch / Best Case)

| Lesart | Ergebnis | EK |
|---|---:|---:|
| günstige Grenze, nicht B0: ÖPNV und Schülerbeförderung linear (D06-OEPNV ist_trend) | −22,6 / −9,3 | −79,1 / −37,2 |
| **Hauptrechnung (Blocksummen)** | −25,2 / −11,8 | −85,9 / −44,0 |
| Vergleich „aus Teilen“: TH 06 aus eigenen Gruppentrends, 24111 mit Anteil an der Gruppenrate [c] | −25,5 / −12,2 | −86,6 / −44,7 |
| Risiko: ÖPNV allein 13,4 %/J (Einzelraten je Produkt) | −32,1 / −18,8 | −103,9 / −62,0 |
| Kreisumlage ein Jahr später (0/4/4/7/7) | −35,7 / −22,4 | −117,3 / −75,4 |
| Kreisumlage ein Jahr früher (4/7/7/10/10) | −24,6 / −11,3 | −67,2 / −25,3 |
| Kreisumlage sofort +10 ab 2028 | −23,6 / −10,2 | −31,1 / 10,7 |
| Einmaleffekte ohne die drei größten (54211, 24321, 54711) | −39,4 / −26,1 | −126,8 / −84,9 |
| Stufen streng: Preis- und Unterhaltsschritte im Trend [a] | −26,1 / −12,8 | −88,6 / −46,7 |
| Stufen streng: alle Stufen im Trend [a] | −36,1 / −22,8 | −116,5 / −74,6 |
| ohne schwach belegte günstige Effekte [a] | −30,5 / −17,2 | −100,0 / −58,2 |
| ohne schwach belegte ungünstige Effekte | −25,2 / −11,8 | −85,9 / −44,0 |

Weitere Punkte (Wirkung Ergebnis 2032, + besser; [a] nicht addieren, [b] können sich überschneiden, [c] nicht mit „aus Teilen“ addieren):

- Substanzerhalt nach V-02 nicht im Trend: Gebäude 3–6, Straßen bis 5, Schul-IT rund 1 (P B3; nicht im Plan) [a]: −10,7 bis −4,0
- Rückfluss der Kreisumlage über das FAG bei KU über Plan (P): −2,8 bis −2,1
- Klinikum: Abschnitt K nicht enthalten, belegt ist der Rest Investitionszuschuss 2,5 (P): −1,5 bis 0,0
- ÖPNV-Einmaleffekte auf beide Teilhaushalte verteilt (Q B5) [c]: −0,8
- Stufen im Trend der Landeszuweisungen gleich behandelt (G1; entscheidet Christian): −17,5 bis 0,0
- Personal-Stopp mit Stellenmenge 0,95 %/J (T25: Stand 30.06. des Vorjahres) 13,0 statt 14,4 (P) [d]: −1,4
- Personal-Stopp zusätzlich mit Preis 4,92 %/J: 10,3 statt 14,4 (P) [d]: −4,1
- Planvorsicht: Ist 2020–2025 besser als Plan (P, A3/A5) [b]: 5,7 bis 11,0
- Hoher Startpunkt Schulen: 6,9 Einzelmaßnahmen im Plan 2027, Mittel 2024–2027 (P2) [b]: 1,3

## Wachstum des Zuschussbedarfs TH 01–09 je Jahr ab Plan 2027 (eine Zählweise: alles in einer Zahl, mit KU)

- Hauptrechnung: 4,5 % realistisch, 3,6 % Best Case.
- Nötig für den Ausgleich 2032: 2,6 %; damit auch das EK nie negativ wird: 2,1 % (erzeuge_t19_zielpfad.py).
- Zielpfad 3,5 % ergibt 2032 rund 281,2 (Plan 2027 236,8).

## Abstand zum Zielpfad 3,5 % im Jahr 2032 (ohne Personal; + frei / − verbraucht; realistisch / Best Case)

| Bereich | realistisch | Best Case |
|---|---:|---:|
| Hilfen zur Erziehung | −13,3 | −11,9 |
| ÖPNV und Schülerbeförderung | −6,3 | −3,8 |
| übrige Produkte des Blocks TH 06 | −3,7 | −3,7 |
| Bau, Straßen, Umwelt | −1,1 | −0,9 |
| Soziales | −0,6 | −0,6 |
| Übrige Jugend | −0,5 | −0,5 |
| übrige Produkte des Blocks TH 07 | −0,2 | −0,2 |
| Gesundheit | −0,1 | −0,1 |
| Schulen | 0,0 | 0,3 |
| Ordnung | 0,0 | 0,0 |
| Verwaltung | 0,4 | 0,6 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,7 |
| Kita | 3,5 | 3,5 |
| übrige Produkte des Blocks TH 01–05, 08, 09 | 4,8 | 4,8 |
| Personal (Querschnitt) | 3,1 | 8,8 |

## Überleitung vom Realszenario B1-a (−104,3)

| Schritt | realistisch | Best Case |
|---|---:|---:|
| Personal-Stopp (T25) | 14,4 | 20,2 |
| belegte Posten der Kapitel | 5,3 | 10,1 |
| belegte Einmaleffekte (Trend bereinigt) | 17,9 | 17,9 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,7 |
| Investitionsvariante | 0,6 | 1,0 |
| Kreisumlage gestuft (+10 Punkte 2032) | 32,6 | 32,6 |
| K1 UVG nur Kapitelposten (Modellersetzung Rückgriff entfällt) | 2,4 | 2,4 |
| K2 Umbuchung Landeserstattung → AKP auch im Ist 2020 der Landeszuweisungen | −0,8 | −0,8 |
| Zinsen auf den Kassenkredit (Rest; enthält K4 Haushaltsreste im Kassenkredit) | 5,4 | 6,4 |
| **Ergebnis** | **−25,2** | **−11,8** |

- 1 Hebesatzpunkt KU: 2028 2,6 · 2029 2,7 · 2030 3,0 · 2031 3,1 · 2032 3,3.
