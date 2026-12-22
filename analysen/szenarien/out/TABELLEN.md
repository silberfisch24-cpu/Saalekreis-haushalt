# T19 – Tabellen Haushaltsszenarien 2027–2032 (Zielhorizont 2028–2032)

> Erzeugt von `erzeuge_t19.py`. Nicht von Hand ändern. Mio. EUR. Kennzeichnung: F = Fakt mit Beleg, A = Annahme, R = Rechnung, E = Einstufung T19. Ergebnis positiv = Überschuss.

## S1 Wachstum im Ist 2020–2025 (Grundlage der korrigierten Planung B1) [R]

| Block | Ist 2020 | Ist 2025 | Plan 2027 | Wachstum je Jahr (Ist) | Plan 2027→2030 je Jahr | Regel in B1 ab 2028 |
|---|---:|---:|---:|---:|---:|---|
| Personalaufwand (alle TH) | 55,3 | 73,8 | 81,8 | 5,9 % | 2,1 % | +5,9 % je Jahr |
| Jugend TH 07, Bedarf ohne Personal | 36,4 | 52,0 | 62,8 | 7,4 % | 5,4 % | +7,4 % je Jahr |
| Soziales TH 06, Bedarf ohne Personal | 20,0 | 30,4 | 34,8 | 8,8 % | 1,6 % | +8,8 % je Jahr |
| übrige TH 01–05, 08, 09, Bedarf ohne Personal | 26,0 | 48,5 | 56,9 | 13,3 % | −2,5 % | linear +4,50 Mio./J (CAGR 13,3 % durch 2024/25 verzerrt) |

Personal: besetzte Stellen 2020–2025 +1,0 % je Jahr (Menge), daraus Preis/Struktur +4,9 % je Jahr [R] (T15 L6 (HH2025_T1 S. 33; HH2027_T1 S. 38)). Ist je TH = Spalte „Ergebnis“ im Plan zwei Jahre später (HH2022_HP … HH2027_T1, Teilergebnispläne Zeilen 10 und 18; Seiten in `out/t19_bloecke.csv`). B0 stimmt je Jahr mit dem Gesamtergebnisplan HH2027_T1 S. 120 überein (Prüfung im Skript).

## S2 Kreisumlage: Plan und Szenarien [F/A/R]

| Jahr | Plan Kreis (S. 765) | a Leuna | a übrige 19 | **a gesamt** | b gesamt | c gesamt | a mit Leunas Plan 2028 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2027 | 123,7 | 30,6 | 93,1 | **123,7** | 123,7 | 123,7 | 123,7 |
| 2028 | 116,0 | 12,6 | 97,5 | **110,1** | 110,1 | 105,2 | 102,6 |
| 2029 | 116,0 | 12,3 | 102,0 | **114,4** | 114,4 | 109,3 | 114,4 |
| 2030 | 125,0 | 23,3 | 106,8 | **130,1** | 122,0 | 116,7 | 130,1 |
| 2031 | 130,9 [A] | 23,3 | 111,8 | **135,1** | 127,0 | 121,4 | 135,1 |
| 2032 | 137,0 [A] | 23,3 | 117,1 | **140,4** | 132,3 | 126,4 | 140,4 |

Übrige 19 Gemeinden: +4,7 % je Jahr wie 2019–2026 [R, T15 L8a]. Leuna 2028: Kämmerei 07.12.2026 (−18 Mio. ggü. 2027) = 12,6; Leunas eigener Plan 5,2. Leuna 2029: Leunas Plan 12,3 (T15 BELEGE, T7 B82–B84). Ab 2030 a) Leuna im Mittel 2019–2027 ohne 2025: 23,3 [A]; b) dazu dauerhaft 20 Mio. weniger Gewerbesteuer: −8,1 Kreisumlage brutto (T7-Faktor 0,405); c) b und übrige 19 ab 2028 −5 %. Alles brutto: Nach T7 kommen bei Steuerkraftverlusten 60,0 % bis 80,0 % über höhere Schlüsselzuweisungen zurück, wenn das FAG ab 2027 die Mechanik beibehält (noch nicht beschlossen).

## S3 Jahresergebnis: Plan B0 und korrigierte Planung B1 [F/R]

| Jahr | B0 Plan | B1-a | B1-b | B1-c | B1-a mit Leunas Plan 2028 | B1-a, übrige Bereiche wie Plan | Kassenkreditzins in B1-a |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026 | −38,1 | −38,1 | −38,1 | −38,1 | −38,1 | −38,1 | 0,0 |
| 2027 | −35,0 | −35,0 | −35,0 | −35,0 | −35,0 | −35,0 | 0,0 |
| 2028 | −40,5 | −60,5 | −60,5 | −65,5 | −68,1 | −51,2 | 0,4 |
| 2029 | −44,7 | −72,1 | −72,1 | −77,5 | −72,4 | −55,7 | 1,7 |
| 2030 | −48,0 | −77,2 | −85,4 | −91,2 | −77,5 | −58,6 | 3,7 |
| 2031 | −51,2 [A] | −90,7 | −99,2 | −105,4 | −91,0 | −70,0 | 6,1 |
| 2032 | −54,6 [A] | −105,6 | −114,3 | −120,9 | −105,8 | −82,8 | 8,9 |

**Zerlegung 2029: B1-a gegenüber Plan** [R]

| Block | Plan 2029 | B1-a 2029 | Unterschied (− = schlechter) |
|---|---:|---:|---:|
| Personal | 85,5 | 91,8 | −6,3 |
| Jugend ohne Personal | −69,4 | −74,2 | −4,7 |
| Soziales ohne Personal | −36,3 | −41,1 | −4,8 |
| übrige ohne Personal | −49,9 | −65,9 | −16,0 |
| Deckungsmittel TH 10 (darin Kreisumlage) | 196,5 | 202,5 | 6,1 |
| Kassenkreditzins | 0,0 | 1,7 | −1,7 |

## S4 Eigenkapital 31.12. [R]

| Jahr | B0 Plan | B1-a | B1-b | B1-c |
|---|---:|---:|---:|---:|
| 2026 | 124,7 | 124,7 | 124,7 | 124,7 |
| 2027 | 89,7 | 89,7 | 89,7 | 89,7 |
| 2028 | 49,2 | 29,2 | 29,2 | 24,2 |
| 2029 | 4,5 | −43,0 | −43,0 | −53,2 |
| 2030 | −43,5 | −120,2 | −128,4 | −144,4 |
| 2031 | −94,7 | −210,9 | −227,6 | −249,8 |
| 2032 | −149,3 | −316,5 | −341,9 | −370,7 |

Start: Eigenkapital Ende 2025 168,5 (HH2027_T1 S. 22) abzüglich Haushaltsreste 2025 5,7 (S. 92), Rechnung wie T10 V4. Negativ = Überschuldung (§ 98 Abs. 5 KVG LSA).

## S4c Landeszuweisungen nach Trend (Auftragskostenpauschale, Ergänzungszuweisungen) [F/A/R]

Vorgabe 22.12.2026: Kosten und Zuweisungen gleich behandeln. Auftragskostenpauschale (413101) und Ergänzungszuweisungen (411104–411106, Produkt 61111, TH 10) werden ab Plan 2027 nach dem Ist-Trend fortgeschrieben; die Schlüsselzuweisung (411101) bleibt beim Plan (Steuerkraft; Leuna-Vergleich im Anhang). Fallbezogene Erträge und Gebühren bleiben wie bisher. Die Konten liegen in TH 10, nicht in den Zuschussbedarfen der Fachbereiche: keine Doppelzählung.

Ist: 2018 27,6 (HH2020_HP S. 690), 2020 28,0 (HH2022_E S. 707), 2025 47,9 (HH2027_T1 S. 765). Plan: 2027 49,2, 2030 49,6 (HH2027_T1 S. 765), 2031/32 wie 2030 [A]. Das Land erhöhte in Stufen (2022, 2024); deshalb gilt der lineare Trend (fester Betrag je Jahr) wie bei den übrigen Bereichen, nicht der Prozentsatz.

| Trend (B1-a) | Mehrertrag 2028 | Mehrertrag 2032 | Ergebnis 2032 | Eigenkapital Ende 2032 |
|---|---:|---:|---:|---:|
| wie Plan (bis 21.12.) | 0,0 | 0,0 | −126,6 | −378,0 |
| linear 2020–2025 (Basis) | 3,9 | 19,5 | −105,6 | −316,5 |
| prozentual 2020–2025 | 5,5 | 34,7 | −89,5 | −276,6 |
| linear 2018–2025 | 2,8 | 14,1 | −111,5 | −333,8 |
| prozentual 2018–2025 | 3,9 | 23,3 | −101,6 | −308,6 |

## S4a Sofortmaßnahmen 2027 [R]

Christian 17.12.2026 12:24: Für 2027 kommen nur akute Maßnahmen in Frage, Haushaltssperre und Gebührenanpassung ab Ende 2027.

| Maßnahme 2027 | Wirkung 2027 | Basis |
|---|---:|---|
| Haushaltssperre 5 %, Wirkung 50 % | 1,13 | Sachaufwand und freiwillige Zuschüsse außerhalb Jugend und „echter Pflicht“ Ist 2025: 38,4, auf 2027 mit B1 |
| Haushaltssperre 5 %, Wirkung 100 % | 2,26 | Sachaufwand und freiwillige Zuschüsse außerhalb Jugend und „echter Pflicht“ Ist 2025: 38,4, auf 2027 mit B1 |
| Entgelte freiwillig: erste Stufe Zieldeckung ab 1.12.2027 | 0,03 | Jahreswert erste Stufe 0,34, wirksam 1 Monat [A] |

Gebühren mit Bundes-/Landessätzen bleiben konstant (keine Sofortwirkung). Die Entgelte freiwilliger Einrichtungen steigen ab 2028 in Stufen (H2: Musikschulen fünf Stufen bis 2032, übrige drei bis 2030). Sperre und Gebühren zusammen verbessern 2027 um höchstens 2,3 bei einem geplanten Fehlbetrag von 35,0.

## S4b Ausgleichspfad über fünf Haushalte 2028–2032 [A/R]

Ziel (Christian 12:24): Ausgleich spätestens 2032. Pfad [A]: Der Fehlbetrag 2027 laut Plan (35,0) sinkt in fünf gleichen Schritten auf 0. Nötige Verbesserung = Pfad minus B1.

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Zielergebnis laut Pfad | −28,0 | −21,0 | −14,0 | −7,0 | 0,0 |
| nötige Verbesserung gegenüber B1-a | 32,5 | 51,1 | 63,2 | 83,7 | 105,6 |
| nötige Verbesserung gegenüber B1-b | 32,5 | 51,1 | 71,4 | 92,2 | 114,3 |
| nötige Verbesserung gegenüber B1-c | 37,5 | 56,5 | 77,2 | 98,4 | 120,9 |
| Eigenkapital Ende Jahr auf dem Pfad | 61,7 | 40,7 | 26,7 | 19,7 | 19,7 |

Auf dem Pfad bleibt das Eigenkapital positiv (Tiefpunkt Ende 2031: 19,7). Die aufgelaufenen Fehlbeträge sind damit nicht abgebaut (§ 100 KVG LSA verlangt den Abbau zum nächstmöglichen Zeitpunkt).

## S5 Hebel einzeln: Wirkung gegenüber B1-a [R]

| Hebel | 2028 | 2029 | 2030 | 2031 | 2032 | Basis |
|---|---:|---:|---:|---:|---:|---|
| H1 freiwillige Leistungen −25 % | 2,4 | 2,6 | 2,8 | 2,9 | 3,1 | Zuschussbedarf Ist 2025 der 15 freiwilligen Produkte ohne Abschreibungen: 8,0, davon ohne Personal 2,4 (T5) |
| H1 freiwillige Leistungen −50 % | 4,9 | 5,2 | 5,5 | 5,9 | 6,2 |  |
| H1 freiwillige Leistungen −100 % | 9,7 | 10,3 | 11,0 | 11,7 | 12,5 |  |
| H2 Entgelte freiwillig nach Zieldeckung (KVHS 50 %, Musikschulen 40 %, Museen 15 %) | 0,3 | 0,7 | 1,0 | 1,2 | 1,5 | Lücke bis Zieldeckung 0,00 (KVHS 50 % der Kosten Ist 2025, × 1,035 je Jahr ab 2025) in drei Stufen bis 2030 [A]; Museen und Burg 15 % in drei Stufen bis 2030, Wirkung 2032 0,32, Musikschulen 40 % in fünf Stufen bis 2032 (Christian 13:19), Wirkung 2032 1,15, beide aus TH 05 (Regelwerk B7); Gebühren mit Bundes-/Landessätzen (8,1) konstant; eigene Amtsgebühren konstant (Christian 13:21) |
| H3 Kreisumlage +1 Punkte | 2,6 | 2,7 | 3,0 | 3,1 | 3,3 | 1 Punkt auf alle Hebesätze = 1 % von 287,3 Umlagegrundlagen 2027 (HH2027_ANL3 S. 3) = 2,87, wächst mit der Kreisumlage |
| H3 Kreisumlage +3 Punkte | 7,7 | 8,0 | 9,1 | 9,4 | 9,8 |  |
| H3 Kreisumlage +5 Punkte | 12,8 | 13,3 | 15,1 | 15,7 | 16,3 |  |
| H4 Regenschirm −5 % | 6,8 | 7,3 | 7,9 | 8,5 | 9,1 | Bedarf ohne Personal/Abschreibungen außerhalb „echter Pflicht“: 105,8 (Ist 2025), wächst wie B1 |
| H4 Regenschirm −10 % | 13,6 | 14,6 | 15,7 | 16,9 | 18,1 |  |
| H4 Regenschirm −15 % | 20,4 | 22,0 | 23,6 | 25,4 | 27,2 |  |
| H4 Regenschirm −20 % | 27,2 | 29,3 | 31,5 | 33,8 | 36,3 |  |
| H5 Zuschussbedarf TH 01–09 höchstens +0 %/J | 18,1 | 36,2 | 55,3 | 75,4 | 96,7 | Zuschussbedarf TH 01–09 inkl. Personal 2027: 236,8 |
| H5 Zuschussbedarf TH 01–09 höchstens +2 %/J | 13,3 | 26,6 | 40,8 | 55,9 | 72,0 |  |
| H5 Zuschussbedarf TH 01–09 höchstens +3 %/J | 11,0 | 21,8 | 33,3 | 45,7 | 59,0 |  |
| H6 Top-10-Zuschussprodukte −10 % | 10,3 | 11,1 | 11,9 | 12,8 | 13,7 | zehn größte Zuschussprodukte, ohne „echte Pflicht“, ohne Personal/Abschreibungen: 80,1 |
| H6 Top-10-Zuschussprodukte −20 % | 20,6 | 22,2 | 23,8 | 25,6 | 27,5 |  |
| H7 Top-10-Anstiegsprodukte höchstens +2 %/J | 5,7 | 11,4 | 17,1 | 22,7 | 28,3 | eigener Ist-Anstieg 2021–2025 je Jahr, fortgeschrieben, gegen Deckel |
| H7 Top-10-Anstiegsprodukte eingefroren | 7,5 | 15,0 | 22,5 | 30,0 | 37,5 |  |
| H8-1 Personal: Zuwachs halbiert | 2,4 | 5,1 | 7,9 | 11,0 | 14,4 | Personal B1 (+5,9 %/J); Preis +4,9 %/J; Abgänge = Renten (HH2027_T1 S. 41) + 2,0 % sonstige von 867,4 besetzten Stellen ohne Fallsteuerung; Ziel −89,4 Stellen |
| H8-2 Personal: nominal konstant (Stand 2027) | 4,8 | 10,0 | 15,4 | 21,2 | 27,3 |  |
| H8-3 Personal: Stellen auf 2022 bis 2032 (Abgänge, Digitalisierung) | 2,5 | 5,2 | 8,2 | 11,5 | 15,2 |  |
| H9 Haushaltssperre 5 %, Wirkung 50 % (einmalig je Jahr) | 1,2 | 1,3 | 1,4 | 1,5 | 1,6 | Sachaufwand und freiwillige Zuschüsse außerhalb Jugend und „echter Pflicht“: 38,4 |
| H9 Haushaltssperre 5 %, Wirkung 100 % (einmalig je Jahr) | 2,5 | 2,7 | 2,9 | 3,1 | 3,3 |  |

## S6 Lücke bis zum Ausgleich und Pakete [R]

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Ausgleichspfad: nötige Verbesserung gegenüber B1-a | 32,5 | 51,1 | 63,2 | 83,7 | 105,6 |
| Ausgleichspfad: nötige Verbesserung gegenüber B1-b | 32,5 | 51,1 | 71,4 | 92,2 | 114,3 |
| Ausgleichspfad: nötige Verbesserung gegenüber B1-c | 37,5 | 56,5 | 77,2 | 98,4 | 120,9 |
| Fehlbetrag B1-a | 60,5 | 72,1 | 77,2 | 90,7 | 105,6 |
| Fehlbetrag B1-b | 60,5 | 72,1 | 85,4 | 99,2 | 114,3 |
| Fehlbetrag B1-c | 65,5 | 77,5 | 91,2 | 105,4 | 120,9 |
| Paket 1 „Dämpfen“: H8-1 + H4 −5 % + H2 Zieldeckung: Wirkung | 9,6 | 13,1 | 16,8 | 20,7 | 25,0 |
| → Ergebnis B1-a mit Paket 1 „Dämpfen“ | −51,0 | −59,1 | −60,4 | −70,0 | −80,6 |
| → Hebesatzpunkte bis zum Pfad (B1-a) | 9,0 | 14,3 | 15,3 | 20,1 | 24,7 |
| → Ergebnis B1-b mit Paket 1 „Dämpfen“ | −51,0 | −59,1 | −68,6 | −78,5 | −89,3 |
| → Hebesatzpunkte bis zum Pfad (B1-b) | 9,0 | 14,3 | 19,3 | 24,2 | 29,1 |
| → Ergebnis B1-c mit Paket 1 „Dämpfen“ | −55,9 | −64,4 | −74,4 | −84,6 | −95,9 |
| → Hebesatzpunkte bis zum Pfad (B1-c) | 11,4 | 17,1 | 22,3 | 27,5 | 32,7 |
| Paket 2 „Konsequent“: H8-3 + H4 −10 % + H1 −50 % + H2 Zieldeckung: Wirkung | 17,7 | 21,9 | 26,4 | 31,2 | 36,4 |
| → Ergebnis B1-a mit Paket 2 „Konsequent“ | −42,9 | −50,3 | −50,8 | −59,5 | −69,2 |
| → Hebesatzpunkte bis zum Pfad (B1-a) | 5,8 | 11,0 | 12,2 | 16,7 | 21,2 |
| → Ergebnis B1-b mit Paket 2 „Konsequent“ | −42,9 | −50,3 | −59,0 | −68,0 | −77,9 |
| → Hebesatzpunkte bis zum Pfad (B1-b) | 5,8 | 11,0 | 15,9 | 20,7 | 25,3 |
| → Ergebnis B1-c mit Paket 2 „Konsequent“ | −47,8 | −55,6 | −64,8 | −74,1 | −84,5 |
| → Hebesatzpunkte bis zum Pfad (B1-c) | 8,1 | 13,6 | 18,7 | 23,8 | 28,8 |
| Paket 3 „Inflationsdeckel“: Zuschussbedarf TH 01–09 höchstens +2 %/J (H5): Wirkung | 13,3 | 26,6 | 40,8 | 55,9 | 72,0 |
| → Ergebnis B1-a mit Paket 3 „Inflationsdeckel“ | −47,2 | −45,5 | −36,4 | −34,8 | −33,5 |
| → Hebesatzpunkte bis zum Pfad (B1-a) | 7,5 | 9,2 | 7,4 | 8,9 | 10,3 |
| → Ergebnis B1-b mit Paket 3 „Inflationsdeckel“ | −47,2 | −45,5 | −44,7 | −43,3 | −42,3 |
| → Hebesatzpunkte bis zum Pfad (B1-b) | 7,5 | 9,2 | 10,8 | 12,3 | 13,8 |
| → Ergebnis B1-c mit Paket 3 „Inflationsdeckel“ | −52,1 | −50,8 | −50,4 | −49,5 | −48,9 |
| → Hebesatzpunkte bis zum Pfad (B1-c) | 9,9 | 11,7 | 13,4 | 15,0 | 16,6 |

Hebesatzpunkte: so viele Punkte auf alle Hebesätze wären nötig, um im Jahr den Ausgleichspfad (S4b) zu erreichen. Paket-Wirkung für Szenario a gerechnet; die Hebel wirken in b und c fast gleich (nur H3 hängt an der Kreisumlage). Überschneidung H1 ⊂ H4 herausgerechnet; H4 ohne Personal, Personal nur über H8.

## S6a Best-Case-Varianten unter Kostendeckel [R]

Christian 17.12.2026 12:49. Der Zuschussbedarf der Fachbereiche (TH 01–09, inkl. Personal) wächst ab dem um Regenschirm und freiwillige Leistungen gesenkten Stand 2027 höchstens um 2 % bzw. 4 % im Jahr; Stellenabbau und Entgelte freiwilliger Einrichtungen kommen nominal hinzu (§13); Entgelte freiwilliger Einrichtungen nach Zieldeckung (Regel 13:06, S. 7 in GEBUEHREN_KOSTENDECKUNG.md). Der Deckel ersetzt die Wachstumsbremse beim Personal (Paket 1: Personalzuwachs halbiert); Personal muss sich in den Deckel einfügen.

Niveau-Maßnahmen (Basis Ist 2025; Prozenthebel mit B1 auf 2027, dann mit dem Deckel; Stellen und Entgelte × 1,035^(Jahr−2025)): Regenschirm auf 103,4 (ohne freiwillige Leistungen); freiwillige Leistungen auf 8,3 = 15 freiwillige Produkte inkl. Personal ohne Abschreibungen 8,0, ohne bauliche Unterhaltung der Burg Querfurt 0,05 (Bewirtschaftung wird mitgekürzt), zuzüglich freiwilliger Einzelzuschüsse in Pflichtprodukten 0,33 (T5); Theater und Museum Petersberg stecken in 28121, Museen in 25211/25213. Stellen wie 2022: −89,4 Stellen × 83,9 TEUR (Ist 2025, besetzte Stellen 30.06.2025), gleichmäßig bis 2032 über Altersabgänge und Digitalisierung, ohne Entlassungen (Christian 13:25, Maximalziel). Entgelte: Zieldeckung KVHS 50 %, Musikschulen 40 % (Best Case 50 %, Wirkung nach TH 05), Museen und Burg 15 % (Wirkung nach TH 05), Musikschulen in fünf Stufen bis 2032, übrige in drei bis 2030, 2032 voll 1,96 (Musikschulen im Best Case 50 %; anteilig gekürzt, soweit die freiwilligen Leistungen sinken); Gebühren mit Bundes-/Landessätzen konstant.

| Variante | Deckel | Szenario | 2028 | 2029 | 2030 | 2031 | 2032 | Eigenkapital Ende 2032 | Hebesatzpunkte bis Pfad 2032 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ausgleichspfad | | | −28,0 | −21,0 | −14,0 | −7,0 | 0,0 | | |
| A „Paket 1 plus“: Regenschirm −5 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung | 2 % | a | −37,9 | −34,8 | −23,9 | −20,1 | −16,0 | −43,0 | 4,9 |
| A „Paket 1 plus“: Regenschirm −5 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung | 2 % | b | −37,9 | −34,8 | −32,2 | −28,6 | −24,7 | −68,5 | 8,0 |
| A „Paket 1 plus“: Regenschirm −5 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung | 2 % | c | −42,8 | −40,2 | −37,9 | −34,7 | −31,3 | −97,2 | 10,7 |
| A „Paket 1 plus“: Regenschirm −5 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung | 4 % | a | −42,5 | −44,5 | −39,1 | −41,2 | −43,6 | −121,3 | 13,4 |
| A „Paket 1 plus“: Regenschirm −5 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung | 4 % | b | −42,5 | −44,5 | −47,3 | −49,7 | −52,3 | −146,7 | 17,0 |
| A „Paket 1 plus“: Regenschirm −5 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung | 4 % | c | −47,5 | −49,9 | −53,1 | −55,9 | −58,9 | −175,5 | 20,1 |
| B „Paket 2 plus“: Stellen wie 2022 bis 2032, Regenschirm −10 %, freiwillige Leistungen −25 % des Rests nach Entgelt-Zieldeckung (Regelwerk B4) | 2 % | a | −29,9 | −24,7 | −11,4 | −5,0 | 1,9 | 20,6 | 0,0 |
| B „Paket 2 plus“: Stellen wie 2022 bis 2032, Regenschirm −10 %, freiwillige Leistungen −25 % des Rests nach Entgelt-Zieldeckung (Regelwerk B4) | 2 % | b | −29,9 | −24,7 | −19,6 | −13,5 | −6,8 | −4,9 | 2,2 |
| B „Paket 2 plus“: Stellen wie 2022 bis 2032, Regenschirm −10 %, freiwillige Leistungen −25 % des Rests nach Entgelt-Zieldeckung (Regelwerk B4) | 2 % | c | −34,8 | −30,0 | −25,3 | −19,6 | −13,4 | −33,5 | 4,6 |
| B „Paket 2 plus“: Stellen wie 2022 bis 2032, Regenschirm −10 %, freiwillige Leistungen −25 % des Rests nach Entgelt-Zieldeckung (Regelwerk B4) | 4 % | a | −34,4 | −34,1 | −26,2 | −25,6 | −25,0 | −55,5 | 7,7 |
| B „Paket 2 plus“: Stellen wie 2022 bis 2032, Regenschirm −10 %, freiwillige Leistungen −25 % des Rests nach Entgelt-Zieldeckung (Regelwerk B4) | 4 % | b | −34,4 | −34,1 | −34,4 | −34,0 | −33,7 | −80,9 | 11,0 |
| B „Paket 2 plus“: Stellen wie 2022 bis 2032, Regenschirm −10 %, freiwillige Leistungen −25 % des Rests nach Entgelt-Zieldeckung (Regelwerk B4) | 4 % | c | −39,4 | −39,4 | −40,1 | −40,2 | −40,3 | −109,7 | 13,7 |
| nur Deckel (Vergleich) | 2 % | a | −47,0 | −44,7 | −34,6 | −31,5 | −28,2 | −96,3 | 8,6 |
| nur Deckel (Vergleich) | 2 % | b | −47,0 | −44,7 | −42,8 | −40,0 | −36,9 | −121,7 | 12,0 |
| nur Deckel (Vergleich) | 2 % | c | −51,9 | −50,0 | −48,5 | −46,1 | −43,5 | −150,4 | 14,8 |
| nur Deckel (Vergleich) | 4 % | a | −51,8 | −54,8 | −50,3 | −53,4 | −56,8 | −177,4 | 17,4 |
| nur Deckel (Vergleich) | 4 % | b | −51,8 | −54,8 | −58,6 | −61,9 | −65,5 | −202,8 | 21,3 |
| nur Deckel (Vergleich) | 4 % | c | −56,7 | −60,1 | −64,3 | −68,1 | −72,1 | −231,6 | 24,6 |

Eigenkapital ohne Sofortmaßnahmen 2027. Gebühren mit Bundes-/Landessätzen (Kfz, Aufenthalt, Bauaufsicht u. a.) bleiben konstant; eigene Amtsgebühren des Kreises sind bis zur Zielvereinbarung nicht eingerechnet. Entgelte freiwilliger Einrichtungen ohne Nachfragerückgang gerechnet [A].

## S7 Notwendige Dämpfung: höchstes Wachstum des Zuschussbedarfs TH 01–09 (inkl. Personal) ab 2027 [R]

| Ausgleich im Jahr | B1-a | B1-b | B1-c | zulässiger Zuschussbedarf (B1-a) | Zuschussbedarf B1-a ohne Maßnahmen | zum Vergleich Ist 2020–2025 | Inflationsziel |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2028 | −17,9 % | −17,9 % | −20,0 % | 194,3 | 254,9 | +8,2 % | +2,0 % |
| 2029 | −7,9 % | −7,9 % | −9,1 % | 200,8 | 273,0 | +8,2 % | +2,0 % |
| 2030 | −3,2 % | −4,4 % | −5,3 % | 214,8 | 292,1 | +8,2 % | +2,0 % |
| 2031 | −1,7 % | −2,6 % | −3,3 % | 221,4 | 312,2 | +8,2 % | +2,0 % |
| 2032 | −0,8 % | −1,5 % | −2,1 % | 227,9 | 333,4 | +8,2 % | +2,0 % |

Lesart: „Ausgleich 2029 in B1-a verlangt, dass der Zuschussbedarf der Fachbereiche von 2027 bis 2029 je Jahr um höchstens x % wächst“ (negativ = er muss sinken). Zuschussbedarf TH 01–09 2027: 236,8; Deckungsmittel TH 10 laut Szenario.

## S8 Teilhaushalte: Zuschussbedarf (Ist und Plan) [F/R]

| TH | Ist 2020 | Ist 2025 | Plan 2027 | Plan 2030 | Ist-Wachstum je Jahr | Anteil 2027 | Wirkung Deckel +2 %/J 2029 [R] |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 | 4,0 | 5,8 | 4,0 | 4,2 | 7,6 % | 1,7 % | 0,4 |
| 02 | 11,2 | 14,4 | 23,6 | 24,6 | 5,1 % | 10,0 % | 2,7 |
| 03 | 4,9 | 4,7 | 5,0 | 5,5 | −0,8 % | 2,1 % | 0,6 |
| 04 | 27,1 | 38,5 | 46,7 | 40,5 | 7,2 % | 19,7 % | 5,3 |
| 05 | 2,6 | 7,1 | 7,9 | 9,5 | 22,0 % | 3,3 % | 0,9 |
| 06 | 28,0 | 41,6 | 47,6 | 49,8 | 8,3 % | 20,1 % | 5,4 |
| 07 | 43,2 | 62,2 | 74,0 | 85,0 | 7,5 % | 31,3 % | 8,3 |
| 08 | 4,7 | 6,0 | 7,1 | 7,6 | 4,9 % | 3,0 % | 0,8 |
| 09 | 11,8 | 24,4 | 20,9 | 23,2 | 15,5 % | 8,8 % | 2,4 |

TH 05 und TH 02: Personal wurde zwischen Teilhaushalten umgesetzt (Kultur 2020 1,3 → 2025 5,5); Wachstum je TH daher nur Hinweis. Wirkung je TH = Anteil am Gesamtdeckel [R], keine Einzelplanung.

## S9 Zehn Produkte mit dem höchsten Zuschussbedarf Ist 2025 (H6) [F/E]

| Produkt | TH | Zuschussbedarf Ist 2025 | davon Personal | ohne Personal/AfA | Einstufung T19 | Beleg |
|---|---|---:|---:|---:|---|---|
| 36331 Hilfen zur Erziehung | 07 | 27,4 | 2,3 | 25,1 | Aufgabenkritik | HH2027_T1 S. 648 |
| 36111 Förderung von Kindern in Tageseinrichtungen/T | 07 | 16,4 | 1,1 | 15,3 | echte Pflicht | HH2027_T1 S. 631 |
| 31211 Leistungen für Unterkunft und Heizung | 06 | 14,0 | 0,7 | 13,4 | Aufgabenkritik | HH2027_T1 S. 563 |
| 54211 Bau und Unterhaltung der Kreisstraßen | 09 | 13,2 | 1,1 | 8,8 | Aufgabenkritik | HH2027_T1 S. 744 |
| 54711 ÖPNV | 06 | 12,3 | 0,2 | 11,8 | Aufgabenkritik | HH2027_T1 S. 619 |
| 24111 Schülerbeförderung | 04 | 10,6 | 0,2 | 10,4 | Aufgabenkritik | HH2027_T1 S. 455 |
| 36343 Eingliederungshilfe für seelisch behinderte K | 07 | 6,5 | 0,8 | 5,7 | Aufgabenkritik | HH2027_T1 S. 660 |
| 11171 Immobilienmanagement | 09 | 5,2 | 1,3 | 3,2 | Aufgabenkritik | HH2027_T1 S. 717 |
| 11161 Informationsverarbeitung | 02 | 4,6 | 2,1 | 1,8 | Aufgabenkritik | HH2027_T1 S. 325 |
| 34111 Unterhaltsvorschussleistungen | 07 | 3,5 | 1,1 | 2,4 | echte Pflicht | HH2027_T1 S. 627 |

## S10 Zehn Produkte mit dem stärksten Anstieg 2021–2025 (H7) [F/R/E]

| Produkt | TH | Ist 2021 | Ist 2025 | Anstieg je Jahr | Plan 2027 | Einstufung T19 | Beleg 2021 / 2025 |
|---|---|---:|---:|---:|---:|---|---|
| 54711 ÖPNV | 06 | 5,4 | 12,3 | 1,72 | 14,8 | Aufgabenkritik | HH2023_HP S. 597 / HH2027_T1 S. 619 |
| 36331 Hilfen zur Erziehung | 07 | 20,6 | 27,4 | 1,69 | 34,6 | Aufgabenkritik | HH2023_HP S. 624 / HH2027_T1 S. 648 |
| 54211 Bau und Unterhaltung der Kreisstraßen | 09 | 6,8 | 13,2 | 1,62 | 7,6 | Aufgabenkritik | HH2023_HP S. 707 / HH2027_T1 S. 744 |
| 31311 Leistungen in besonderen Fällen nach § 2 Asyl | 06 | −6,0 | −0,4 | 1,42 | −1,5 | echte Pflicht | HH2023_HP S. 560 / HH2027_T1 S. 577 |
| 36111 Förderung von Kindern in Tageseinrichtungen/T | 07 | 13,9 | 16,4 | 0,63 | 17,8 | echte Pflicht | HH2023_HP S. 609 / HH2027_T1 S. 631 |
| 36343 Eingliederungshilfe für seelisch behinderte K | 07 | 4,0 | 6,5 | 0,61 | 8,5 | Aufgabenkritik | HH2023_HP S. 636 / HH2027_T1 S. 660 |
| 57311 Wirtschaftliche Unternehmen | 01 | −0,1 | 1,9 | 0,51 | 0,1 | Aufgabenkritik | HH2023_HP S. 281 / HH2027_T1 S. 301 |
| 11171 Immobilienmanagement | 09 | 3,4 | 5,2 | 0,45 | 7,1 | Aufgabenkritik | HH2023_HP S. 684 / HH2027_T1 S. 717 |
| 24322 Medienzentrum | 04 | 0,0 | 1,9 | 0,45 | 0,2 | Aufgabenkritik | HH2023_HP S. 448 / HH2027_T1 S. 464 |
| 31211 Leistungen für Unterkunft und Heizung | 06 | 12,3 | 14,0 | 0,45 | 15,1 | Aufgabenkritik | HH2023_HP S. 546 / HH2027_T1 S. 563 |

## S11 Kreisumlage: Belastung je Gemeinde für 1 Hebesatzpunkt (2027er Verhältnisse) [R]

| Gemeinde | Kreisumlage 2027 | +1 Punkt | Anteil |
|---|---:|---:|---:|
| Leuna | 30,6 | 0,71 | 24,7 % |
| Merseburg | 20,1 | 0,47 | 16,2 % |
| Landsberg | 9,9 | 0,23 | 8,0 % |
| Schkopau | 8,6 | 0,20 | 7,0 % |
| Kabelsketal | 6,9 | 0,16 | 5,6 % |
| Teutschenthal | 6,8 | 0,16 | 5,5 % |
| Bad Dürrenberg | 5,1 | 0,12 | 4,1 % |
| Wettin-Löbejün | 5,0 | 0,12 | 4,1 % |
| Salzatal | 5,0 | 0,12 | 4,0 % |
| Petersberg | 4,7 | 0,11 | 3,8 % |
| Querfurt | 4,4 | 0,10 | 3,6 % |
| Bad Lauchstädt | 4,3 | 0,10 | 3,5 % |
| Braunsbedra | 4,2 | 0,10 | 3,4 % |
| Mücheln (Geiseltal) | 3,4 | 0,08 | 2,7 % |
| Farnstädt | 1,7 | 0,04 | 1,4 % |
| Obhausen | 1,0 | 0,02 | 0,8 % |
| Steigra | 0,6 | 0,01 | 0,5 % |
| Barnstädt | 0,5 | 0,01 | 0,4 % |
| Schraplau | 0,5 | 0,01 | 0,4 % |
| Nemsdorf-Göhrendorf | 0,3 | 0,01 | 0,2 % |

Näherung: Verteilung nach Anteil an der Kreisumlage 2027 (HH2027_ANL3 S. 3). Genau hängt sie an den Umlagegrundlagen je Gemeinde. Ein höherer Hebesatz ändert die Schlüsselzuweisung des Kreises nicht (sie hängt an der Umlagekraft, nicht am Satz).

## S12 „Echte Pflicht“ nach Christians Definition (Einstufung T19) [E]

Nur Leistungen, die 1:1 in EUR festgeschrieben oder durchgereicht werden. Bedarf ohne Personal/Abschreibungen 2027 zusammen 23,9; alles andere (105,8) ist Gegenstand der Aufgabenkritik.

| Produkt | Bedarf ohne Personal/AfA 2027 | Begründung |
|---|---:|---|
| 36111 Förderung von Kindern in Tageseinrichtun | 15,3 | Kita-Finanzierung: gesetzlicher Finanzierungsanteil nach KiFöG LSA an die Gemeinden |
| 34111 Unterhaltsvorschussleistungen | 2,4 | Unterhaltsvorschuss: Beträge nach UVG, Kreisanteil gesetzlich (FamBeFöG LSA) |
| 31111 Hilfe zum Lebensunterhalt (3. Kap. SGB X | 2,0 | Hilfe zum Lebensunterhalt: Regelsätze SGB XII |
| 31141 Hilfe zur Gesundheit (5. Kap. SGB XII) | 1,4 | Hilfe zur Gesundheit: Leistungsumfang wie GKV (SGB XII) |
| 31331 Leistungen bei Krankheit, Schwangerschaf | 1,3 | AsylbLG § 4 (Leistungsumfang gesetzlich) |
| 31231 Einmalige Leistungen | 0,6 | Einmalige Leistungen SGB II (Beträge gesetzlich) |
| 31151 Hilfe zur Überwindung besonderer soziale | 0,3 | Hilfen nach 8./9. Kap. SGB XII (u. a. Blindenhilfe, Beträge gesetzlich) |
| 36332 Hilfen für unbegleitete minderjährige Fl | 0,2 | UMA: Land erstattet (durchgereicht) |
| 31261 Leistungen für Bildung und Teilhabe nach | 0,1 | Bildung und Teilhabe SGB II (Beträge gesetzlich, Bund erstattet) |
| 31351 Sonstige Leistungen nach § 6 AsylbLG | 0,1 | AsylbLG § 6 (Leistungsumfang gesetzlich) |
| 34511 Leistungen für Bildung und Teilhabe nach | 0,1 | Bildung und Teilhabe BKGG (Beträge gesetzlich, Bund erstattet) |
| 31161 Grundsicherung im Alter und bei Erwerbsm | 0,0 | Grundsicherung im Alter: 100 % Bundeserstattung (durchgereicht) |
| 31121 Hilfe zur Pflege (7. Kap. SGB XII) | 0,0 | Hilfe zur Pflege: Leistung nach SGB XII, Kostenbeteiligung nach AG SGB XII LSA |
| 31241 Arbeitslosengeld II (ohne KdU)/Optionsge | 0,0 | SGB II Optionskommune: durchgereicht (Bund) |
| 31311 Leistungen in besonderen Fällen nach § 2 | 0,0 | AsylbLG § 2 (Land erstattet) |
| 31321 Grundleistungen nach § 3 AsylbLG | 0,0 | AsylbLG § 3 (Land erstattet) |
| 31322 ZAST Grundleistungen nach § 3 AsylbLG -  | 0,0 | AsylbLG § 3 ZAST (Land erstattet) |
| 31342 ZAST Arbeitsangelegenheiten nach § 5 Asy | 0,0 | AsylbLG § 5 ZAST |
| 31411 Eingliederungshilfe nach SGB IX | 0,0 | Eingliederungshilfe SGB IX: Land Träger, Kreisbeteiligung gesetzlich |
| 53710 Abfallwirtschaft | 0,0 | Abfallwirtschaft: Gebührenhaushalt, kostendeckend |
| 53711 BgA duale Systeme | 0,0 | BgA duale Systeme: kostendeckend |
| 12711 Rettungsdienst | 0,0 | Rettungsdienst: kostendeckend über Entgelte |

## S13 Annahmen [A]

| Annahme | Wert |
|---|---|
| zins_kassenkredit | 0,0300 |
| sonstige_abgaenge | 0,0200 |
| wachstum_uebrige19 | 0,0469 |
| leuna_ku_2028 | 12,6000 |
| leuna_ku_2028_leunaplan | 5,1500 |
| leuna_ku_2029 | 12,3400 |
| leuna_ku_ab2030_a | 23,3209 |
| leuna_gewst_minus_b | 20,0000 |
| ku_je_gewst | 0,4050 |
| fag_ausgleich | (0.6, 0.8) |
| uebrige_minus_c | 0,0500 |
| sperre_satz | 0,0500 |
| sperre_wirkung | (0.5, 1.0) |
| deckel_inflation | 0,0200 |
| zuweisung_trend | linear 2020–2025 |
