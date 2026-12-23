# Zielpfad, Fall 3,5 % und Budgettabelle je Bereich – VORLÄUFIG

Erzeugt von `analysen/szenarien/erzeuge_t19_zielpfad.py` (Auftrag 23.12.2026). Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. Bezugsgröße: Zuschussbedarf der Teilhaushalte 01–09 nach interner Leistungsverrechnung (Zeile 18), inkl. Personal: Ist 2025 204,7, Plan 2027 236,8, Realszenario 2032 333,4 (7,1 % je Jahr). Basis-Startjahr Haushalt 2028.

## 1 Höchstes Wachstum je Jahr für den Ausgleich 2032

Je Zelle: Ausgleich 2032 / zusätzlich Eigenkapital jedes Jahr ≥ 0.

| Start (Basis: Zuschussbedarf Vorjahr) | A wie Teil 1.2: Sparbündel + KU gestuft | B ohne Bündel, KU gestuft | C ohne Bündel, ohne KU |
|---|---:|---:|---:|
| 2028 (236,8) | 5,2 % / 5,2 % | 2,6 % / 2,1 % | 0,0 % / −0,6 % |
| 2029 (254,9) | 3,1 % / 0,0 % | 0,3 % / −4,9 % | −2,0 % / −9,1 % |
| 2030 (273,0) | 1,1 % / nicht erreichbar | −2,0 % / nicht erreichbar | −5,0 % / nicht erreichbar |

- A: Wachstum NACH dem Sparbündel (Personal nach T25 statt „Stellen wie 2022“, daher höher als Teil 1.2 vom 22.12.; Regenschirm −10 %, freiwillige Leistungen −25 %, Entgelte; rund 17 → 27 Mio. EUR). Wer A nutzt, zählt Personal, freiwillige Leistungen und Entgelte nicht noch einmal als Dämpfung.
- B: Grenze, wenn alle Maßnahmen als Dämpfung im Wachstum stecken. Kreisumlage +4/+7/+10 Punkte im 1./3./5. Jahr ab Start.

## 2 Fall 3,5 % ab 2028

Zuschussbedarf TH 01–09 wächst ab Plan 2027 um 3,5 % je Jahr; Ergebnis 2032 ohne Kreisumlage −48,2, mit gestufter Kreisumlage −13,0. Danach kommen die Bündelmaßnahmen hinzu, die NICHT in den 3,5 % stecken:

| Schritt | realistisch: Beitrag 2032 | Ergebnis 2032 | EK 2032 | Best Case: Beitrag 2032 | Ergebnis 2032 | EK 2032 |
|---|---:|---:|---:|---:|---:|---:|
| Zielpfad 3,5 % + Kreisumlage gestuft | 0,0 | −13,0 | −49,5 | 0,0 | −13,0 | −49,5 |
| + Personal (T25) | 14,4 | 2,2 | −11,9 | 20,2 | 8,5 | 8,6 |
| + freiwillige Leistungen und Entgelte (Teil D Kultur) | 15,9 | 3,8 | −6,9 | 22,9 | 11,5 | 17,7 |

- Beitrag kumuliert je Schritt; Ergebnis mit Zinseffekt. Personal: T25-Jahrespfad (2027 = 0). Kultur: wirkung.json, Best Case ohne Personalanteil der 25-%-Kürzung (wie Abschlussrechnung).
- Die übrigen Maßnahmen aus Teil D sind der Weg zu den 3,5 % und zählen nicht zusätzlich.

## 3 Budgettabelle je Bereich (Zielpfad 3,5 %, Basis Plan 2027, ohne Personal)

| Bereich | Ist 2020 | Ist 2025 | Plan 2027 | Trend 2020–25 | 2032 Trend | 2032 Zielpfad | erreichbar %/J | 2032 erreichbar | Reserve 2032 (+ frei / − verbraucht) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hilfen zur Erziehung | 21,2 | 32,1 | 41,5 | 8,7 % | 63,0 | 49,3 | 6,1 (D07-HZE, korridor real_prozent) | 55,8 | −6,5 |
| ÖPNV und Schülerbeförderung | 14,1 | 22,5 | 28,5 | 9,8 % | 45,4 | 33,8 | 3,2 (nur Rate, T35 vorläufig, Kapitelbasis mit Personal 28,94 → 33,86) | 33,3 | 0,5 |
| Schulen | 10,4 | 20,1 | 25,6 | 14,0 % | 49,2 | 30,4 | offen | offen | offen |
| Soziales | 14,7 | 18,2 | 20,3 | 4,5 % | 25,2 | 24,1 | 3,0 (T37 PR 402, ohne Personal, gilt nur für 12 Produkte mit 18,96; Rest offen) | 23,5 | 0,5 |
| Kita | 12,5 | 15,3 | 16,4 | 4,1 % | 20,1 | 19,5 | −0,1 (nur Rate, T36 vorläufig PR 400, Kapitelbasis mit Personal 17,84 → 17,74) | 16,4 | 3,2 |
| Verwaltung | 5,5 | 9,4 | 13,3 | 11,6 % | 23,0 | 15,8 | offen | offen | offen |
| Übrige Jugend | 2,8 | 4,6 | 4,9 | 10,9 % | 8,1 | 5,8 | offen | offen | offen |
| Bau, Straßen, Umwelt | 1,5 | 8,4 | 2,8 | 41,2 % | 15,6 | 3,3 | offen | offen | offen |
| Kultur und freiwillige Leistungen | 1,4 | 2,0 | 2,3 | 8,2 % | 3,5 | 2,8 | 8,2 (Maßnahmen im Bündel, Abschnitt 2) | 3,5 | −0,7 |
| Gesundheit | 0,2 | −0,5 | 0,4 | −0,14 Mio./J | −0,3 | 0,5 | offen | offen | offen |
| Ordnung | −2,0 | −1,5 | −1,5 | +0,11 Mio./J | −1,0 | −1,2 | offen | offen | offen |
| Personal (Querschnitt) | | | 82,3 | B1-a | 109,8 | 97,8 | Trend | 109,8 | −12,0 |
| **Summe TH 01–09** | | | 236,8 | | | 281,2 | | | |

- Bekannte Bereiche und Personal: Reserve −15,0 (davon Personal −12,0).
- Für die Bereiche mit „offen“ (Plan 2027 ohne Personal 46,7) bleiben 2032 40,5, das sind höchstens −2,82 % je Jahr.
- Zählt man den Netto-Stopp stattdessen in die 3,5 % (dann bleibt die Restlücke 2032 von −13,0 offen), wären es 3,27 % je Jahr.
- Zuschuss ohne Personal = Zuschuss − Personalaufwand des Produkts. Wo das negativ ist (Erträge decken mehr als die Sachkosten), Trend linear und Zielpfad auf den Betrag. Trend sonst geometrisch 2020–2025, ab Plan 2027 fortgeschrieben.
- Personal: Plan 2027 der Produkte, Trend wie Realszenario (Personalaufwand B1-a). Netto-Stopp (T25) und Kultur/Entgelte sind Bündelmaßnahmen: Sie schließen die Restlücke des 3,5-%-Pfads (Abschnitt 2) und sind deshalb hier keine Reserve (keine Doppelzählung).
- Erreichbare Werte: Übernommen ist nur die Rate je Jahr; die Kapitel rechnen auf ihrer Basis mit Personal (Klammer), die Tabelle wendet die Rate auf den Zuschuss ohne Personal an. Alle Kapitelwerte vorläufig. Sobald wirkung.json „kapitelpfade“ (ohne Personal) enthält, liest der Generator nur diese.

## 4 Alles in einem (Netto-Stopp, Kultur und alle Maßnahmen innerhalb der Rate, nichts obendrauf)

Offene Bereiche: Schulen, Verwaltung, Übrige Jugend, Bau, Straßen, Umwelt, Gesundheit, Ordnung. Zuschuss ohne Personal: Ist 2020 18,4, Ist 2025 40,7 (17,2 % je Jahr), Plan 2027 46,7.

| Gesamtrate TH 01–09 (KU gestuft) | Ergebnis 2032 | EK 2032 | EK niedrigster Stand | offen 2032 realistisch | offen %/J realistisch | offen 2032 Best Case | offen %/J Best Case |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ausgleich 2032 (B, Start 2028): 2,6 % | 0,0 | −12,6 | −12,6 | 44,2 | −1,1 % | 58,2 | 4,5 % |
| Ausgleich 2032 und EK ≥ 0 (B): 2,1 % | 6,8 | 6,8 | 0,0 | 37,9 | −4,1 % | 51,8 | 2,1 % |
| Zielpfad 3,5 %: 3,5 % | −13,0 | −49,5 | −49,5 | 56,4 | 3,8 % | 70,3 | 8,5 % |

Festgelegt 2032 (realistisch / Best Case): Hilfen zur Erziehung 55,8 / 51,7; ÖPNV und Schülerbeförderung 33,3 / 31,0; Soziales 22,0 / 21,6; Kita 16,4 / 16,4; Kultur und freiwillige Leistungen 2,0 / 0,7; Personal (Trend − Netto-Stopp T25) 95,4 / 89,6.

- Kita (T36): Die Entwicklung steht nur hier als erreichbarer Wert; das Realszenario bleibt unverändert (sonst doppelt, T36: 2,7 Mio. 2032).
- Personal: Trend und Netto-Stopp stehen auf derselben Basis (Realszenario B1-a; T25 rechnet gegen diesen Trend).
- Abschnitt 3 (−0,8 %) ist eine andere Lesart, nicht dieselbe Zahl: Dort schließen Netto-Stopp und Kultur zusätzlich die Lücke des 3,5-%-Pfads. Hier zählen sie in der Rate; bei 3,5 % bleibt dann die Lücke 2032 offen, bei der Ausgleichsrate nicht.
