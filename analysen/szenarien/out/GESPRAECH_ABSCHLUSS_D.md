# Abschlussrechnung Teil D – Kurzfassung für das Gespräch (vorläufig, tiefe QA läuft)

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py` (Stand main nach #459). Mio. EUR des jeweiligen Jahres, keine Maßnahmen außer belegten Kapitelposten und Personal-Stopp T25. Kreisumlage (KU) gestuft +4/+4/+7/+7/+10 Punkte 2028–2032. Herleitung: ABSCHLUSS_D_VORLAEUFIG.md.

## Hauptzahl 2032

| | Ergebnis | Eigenkapital | Kassenkredit höchstens | EK erstmals negativ |
|---|---:|---:|---:|---|
| realistisch, mit KU | **−24,0** | −85,3 | 117,8 | 2029 |
| Best Case, mit KU | **−10,7** | −43,4 | 75,0 | 2030 |
| ohne KU (real / Best) | −59,1 / −45,8 | −187,7 / −145,8 | 220,1 / 177,3 | 2029 / 2029 |

## Spanne und Empfindlichkeit (2032 mit KU, realistisch / Best Case)

| Lesart | Ergebnis | EK |
|---|---:|---:|
| günstige Grenze, nicht B0: ÖPNV und Schülerbeförderung linear (D06-OEPNV ist_trend) | −22,3 / −9,0 | −81,0 / −39,1 |
| **Hauptrechnung (Blocksummen)** | −24,0 / −10,7 | −85,3 / −43,4 |
| Vergleich „aus Teilen“: TH 06 aus eigenen Gruppentrends, 24111 mit Anteil an der Gruppenrate | −25,3 / −12,0 | −88,5 / −46,6 |
| Risiko: ÖPNV allein 13,4 %/J (Einzelraten je Produkt) | −31,9 / −18,6 | −105,8 / −63,9 |
| Kreisumlage ein Jahr später (0/4/4/7/7) | −34,6 / −21,2 | −116,7 / −74,8 |
| Kreisumlage ein Jahr früher (4/7/7/10/10) | −23,5 / −10,1 | −66,6 / −24,7 |
| Kreisumlage sofort +10 ab 2028 | −22,4 / −9,1 | −30,6 / 11,2 |
| Einmaleffekte ohne die drei größten (24321, 54211, 54711) | −39,6 / −26,3 | −130,1 / −88,2 |

Weitere Punkte (Wirkung Ergebnis 2032, + besser):

- Rückfluss der Kreisumlage über das FAG (N1): −2,8 bis −2,1
- Substanzerhalt nach V-02: Gebäude 3–6, Straßen bis 5, Schul-IT rund 1 (B3; nicht im Plan): −10,7 bis −4,0
- Klinikum: Abschnitt K nicht enthalten, belegt ist der Rest Investitionszuschuss (N1): −2,5
- OBS-Endabrechnung 0,231 über die Rate (N6): −0,4
- Stufen im Trend der Landeszuweisungen herausgerechnet (G1; Grundsatzfrage, entscheidet Christian): −17,0 bis 0,0
- Planvorsicht: Ist besser als Plan (N1): 5,7 bis 11,0

## Wachstum des Zuschussbedarfs TH 01–09 je Jahr ab Plan 2027 (eine Zählweise: alles in einer Zahl, mit KU)

- Hauptrechnung: 4,3 % realistisch, 3,4 % Best Case.
- Nötig für den Ausgleich 2032: 2,6 %; damit auch das EK nie negativ wird: 2,1 % (erzeuge_t19_zielpfad.py).
- Zielpfad 3,5 % ergibt 2032 rund 281,2 (Plan 2027 236,8).

## Abstand zum Zielpfad 3,5 % im Jahr 2032 (ohne Personal; + frei / − verbraucht; realistisch / Best Case)

| Bereich | realistisch | Best Case |
|---|---:|---:|
| Hilfen zur Erziehung | −13,3 | −11,9 |
| ÖPNV und Schülerbeförderung | −6,3 | −3,8 |
| übrige Produkte des Blocks TH 06 | −2,3 | −2,3 |
| Bau, Straßen, Umwelt | −1,1 | −0,9 |
| Soziales | −0,6 | −0,6 |
| Übrige Jugend | −0,5 | −0,5 |
| übrige Produkte des Blocks TH 07 | −0,2 | −0,2 |
| Gesundheit | −0,1 | −0,1 |
| Ordnung | 0,0 | 0,0 |
| Verwaltung | 0,4 | 0,6 |
| Schulen | 1,2 | 1,5 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,8 |
| Kita | 3,5 | 3,5 |
| übrige Produkte des Blocks TH 01–05, 08, 09 | 4,7 | 4,7 |
| Personal (Querschnitt) | 3,1 | 8,8 |

## Überleitung vom Realszenario B1-a (−104,3)

| Schritt | realistisch | Best Case |
|---|---:|---:|
| Personal-Stopp (T25) | 14,4 | 20,2 |
| belegte Posten der Kapitel | 5,3 | 10,1 |
| belegte Einmaleffekte (Trend bereinigt) | 20,4 | 20,4 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,7 |
| Investitionsvariante | 0,6 | 1,0 |
| Kreisumlage gestuft (+10 Punkte 2032) | 32,6 | 32,6 |
| Zinsen auf den Kassenkredit (Rest) | 5,5 | 6,6 |
| **Ergebnis** | **−24,0** | **−10,7** |

- 1 Hebesatzpunkt KU: 2028 2,6 · 2029 2,7 · 2030 3,0 · 2031 3,1 · 2032 3,3.
