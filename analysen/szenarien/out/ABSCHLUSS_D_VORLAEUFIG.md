# Abschlussrechnung Teil D nach Regel B0 – VORLÄUFIG

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py`. Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. Kapitelprodukte in wirkung.json: 116. Hauptrechnung = Blocksumme (Niveau Plan 2027 + 5 Jahre Blocktrend) − belegte Posten − belegte Einmaleffekte (nach Plan-2027-Anteil im Block); keine Untergrenze. Die Lücke bleibt offen; keine unbelegten Maßnahmen.

## 0 Stufen 2032 (Ergebnis / EK / KK höchstens)

| Stufe | realistisch ohne KU | realistisch KU gestuft | Best Case ohne KU | Best Case KU gestuft |
|---|---:|---:|---:|---:|
| 1 nur belegte Posten | −71,3 / −217,9 / 256,1 | −36,2 / −115,6 / 153,7 | −58,7 / −178,3 / 215,5 | −23,6 / −75,9 / 113,2 |
| 2 Hauptrechnung: zusätzlich belegte Einmaleffekte | −52,3 / −163,6 / 201,7 | −17,1 / −61,2 / 99,4 | −39,7 / −123,9 / 161,2 | −4,6 / −21,6 / 58,8 |

Einmaleffekte bereinigen nur den Sprung: im linearen Block senken (oder erhöhen) sie den Trend 2032 genau um ihren Betrag, in TH 06/07 wirken sie über die Jahresrate (z. B. ÖPNV 2,18 Sprung → 3,8 im Jahr 2032). Beleg je Effekt, P bestätigt.

## 1 Ergebnis, Eigenkapital und Kassenkredit (Stufe 2)

| Fall | Größe | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---|---:|---:|---:|---:|---:|
| realistisch, ohne KU | Ergebnis | −51,8 | −53,2 | −46,8 | −49,2 | −52,3 |
| realistisch, ohne KU | Eigenkapital 31.12. | 37,9 | −15,3 | −62,1 | −111,3 | −163,6 |
| realistisch, ohne KU | Kassenkredit 31.12. | 24,0 | 65,4 | 108,2 | 153,4 | 201,7 |
| realistisch, KU gestuft | Ergebnis | −41,5 | −42,1 | −24,7 | −25,6 | −17,1 |
| realistisch, KU gestuft | Eigenkapital 31.12. | 48,2 | 6,2 | −18,5 | −44,1 | −61,2 |
| realistisch, KU gestuft | Kassenkredit 31.12. | 13,6 | 43,9 | 64,6 | 86,2 | 99,4 |
| Best Case, ohne KU | Ergebnis | −48,9 | −47,3 | −38,8 | −39,0 | −39,7 |
| Best Case, ohne KU | Eigenkapital 31.12. | 40,8 | −6,4 | −45,2 | −84,2 | −123,9 |
| Best Case, ohne KU | Kassenkredit 31.12. | 21,0 | 56,2 | 90,8 | 125,6 | 161,2 |
| Best Case, KU gestuft | Ergebnis | −38,5 | −36,2 | −16,6 | −15,4 | −4,6 |
| Best Case, KU gestuft | Eigenkapital 31.12. | 51,2 | 15,0 | −1,6 | −17,0 | −21,6 |
| Best Case, KU gestuft | Kassenkredit 31.12. | 10,6 | 34,7 | 47,2 | 58,4 | 58,8 |

## 2 Bereiche 2032 (ohne Personal, mit KU-Fall gleich): eigener Gruppentrend und Blockrest

Regel B0 (DOKUPRAXIS, #407): Hauptrechnung = Summe je Block wie im Realszenario (Abschnitt 1). Bereiche mit Kapitel zeigen den eigenen Gruppentrend (Plan 2027 + 5 Jahre, Ist 2020–2025 um belegte Einmaleffekte bereinigt; TH 06/07 Jahresrate, übrige linear) minus belegte Posten (massnahme, entwicklung). Der Rest jedes Blocks steht als eigene Zeile. Die Zeilen ergeben zusammen genau die Hauptrechnung.

Abstand = Zielpfad 3,5 % je Jahr ab Plan 2027 − Wert 2032 (+ frei / − verbraucht). Kontrollwert = Summe `trend_2032` des Kapitels − belegte Posten (Kapitel rechnen teils ab Ist 2025 oder mit Umbuchungen zwischen Gruppen; nur Hinweis).

| Bereich | Trend der Gruppe | Plan 2027 | 2032 realistisch | 2032 Best Case | Abstand real / best | Kontrollwert Kapitel real |
|---|---|---:|---:|---:|---:|---:|
| Hilfen zur Erziehung | 9,05 %/J | 41,5 | 62,6 | 61,2 | −13,3 / −11,9 | 62,6 |
| ÖPNV und Schülerbeförderung | 7,57 %/J | 28,5 | 40,1 | 37,6 | −6,3 / −3,8 | 40,1 |
| Schulen | 1,09 Mio./J | 25,6 | 23,7 | 23,4 | 6,6 / 6,9 | 23,6 |
| Soziales | 4,06 %/J | 19,0 | 23,1 | 23,1 | −0,6 / −0,6 | 23,1 |
| Kita | 3,59 %/J | 16,4 | 16,1 | 16,1 | 3,5 / 3,5 | 16,1 |
| Verwaltung | 0,11 Mio./J | 13,3 | 14,9 | 14,8 | 0,9 / 1,0 | 14,9 |
| Übrige Jugend | 4,38 %/J | 4,9 | 6,2 | 6,2 | −0,5 / −0,5 | 6,2 |
| Bau, Straßen, Umwelt | 0,00 Mio./J | 3,3 | 5,1 | 4,8 | −1,1 / −0,8 | 5,1 |
| Kultur und freiwillige Leistungen (Übernahme) | Wirkung gegen Blocktrend | 1,9 | 0,7 | −0,1 | 1,7 / 2,4 |  |
| übrige Produkte des Blocks TH 06 | Rest | 1,3 | 5,2 | 5,2 | −3,7 / −3,7 |  |
| Gesundheit | 0,03 Mio./J | 0,4 | 0,6 | 0,6 | −0,1 / −0,1 | 0,6 |
| übrige Produkte des Blocks TH 07 | Rest | 0,0 | −2,2 | −2,2 | 2,2 / 2,2 |  |
| übrige Produkte des Blocks TH 01–05, 08, 09 | Rest | −0,2 | −4,9 | −4,9 | 4,8 / 4,8 |  |
| Ordnung | 0,00 Mio./J | −1,5 | −1,2 | −1,2 | 0,0 / 0,0 | −1,2 |
| Personal (Querschnitt) | B1-a − Netto-Stopp T25 | 82,3 | 94,7 | 89,0 | 3,1 / 8,8 | |

Prüfstein (B0): Blockrest gegen den eigenen Ist-Trend der übrigen Produkte des Blocks, 2032 realistisch:

- TH 01–05, 08, 09: Rest −4,9, eigener Trend der übrigen Produkte −0,2, Unterschied −4,8: −4,6 aus der Gruppe 24111/54711 (Gegenbuchung zu TH 06), −0,2 Ist-Abweichung Block gegen Produkte.
- TH 06: Rest 5,2, eigener Trend der übrigen Produkte 2,0, Unterschied 3,2 (Blocksumme bleibt, Festlegung Koordinator 23.12.).
- TH 07: Rest −2,2, eigener Trend der übrigen Produkte 0,0, Unterschied −2,2: mit der Korrektur beim Unterhaltsvorschuss (Blockrate TH 07) ist der Block günstiger als die Summe der eigenen Gruppentrends; als ungünstige Zeile in der Spanne.
- Zusammen −3,8: so viel ungünstiger (+) bzw. günstiger (−) ist die Blocksumme als die Summe der eigenen Trends.
- Risiko ÖPNV (nur Risikoband, B0): Einzelrate 54711 13,4 %/J statt gemeinsamer Rate.

## Spanne und Empfindlichkeit (2032 mit KU)

| Lesart | Differenz real / best | Ergebnis real / best | EK real / best |
|---|---:|---:|---:|
| **Hauptrechnung (Blocksummen)** | 0 | **−17,1 / −4,6** | −61,2 / −21,6 |
| *ungünstiger* | | | |
| Einmaleffekte ohne die drei größten (54211, 24321, 54711) [a] | −14,1 / −14,1 | −31,3 / −18,7 | −101,7 / −62,0 |
| Kreisumlage ein Jahr später (0/4/4/7/7) [d] | −10,6 / −10,6 | −27,7 / −15,1 | −92,6 / −53,0 |
| Stufen im Trend der Landeszuweisungen gleich behandelt (Grundsatzfrage an den Auftraggeber) | −18,0 bis 0,0 | | |
| Stufen streng: alle Stufen im Trend außer den Bausprüngen in den Rahmen (Schulen, Verwaltungsgebäude), nur einmalige Effekte bereinigt [a] | −7,5 / −7,5 | −24,6 / −12,1 | −81,9 / −42,2 |
| ÖPNV allein 13,4 %/J (Einzelraten je Produkt) | −6,9 / −6,9 | −24,1 / −11,5 | −79,1 / −39,5 |
| Rahmen Bau Schulen nicht gehalten: Niveau 2024–2027 −4,6 bis Trend −6,8 (vor Zins), mit Zins [e] | −7,3 bis −4,9 | | |
| ohne schwach belegte günstige Effekte (Planwert, Schätzung) [a] | −6,0 / −6,0 | −23,1 / −10,6 | −77,4 / −37,7 |
| Substanzerhalt nach V-02 nicht im Trend (nicht im Plan): V-02 Gebäude ab 3 und Schul-IT rund 1 bis bereinigte Erhaltungsschritte wieder im Trend (Straßen, Schulen Unterhaltung und IT) [a] | −6,9 bis −4,0 | | |
| Personal-Stopp zusätzlich mit Preis 4,92 %/J: 10,3 statt 14,4 [d] | −4,1 | | |
| Rückfluss der Kreisumlage über das FAG bei KU über Plan | −2,8 bis −2,1 | | |
| Blockrest TH 07 nach eigenem Trend statt Blockrate | −2,4 / −2,4 | −19,5 / −7,0 | −68,2 / −28,6 |
| Stufen streng: Preis- und Unterhaltsschritte im Trend (Schulen Unterhaltung und Energie) [a] | −1,7 / −1,7 | −18,8 / −6,2 | −66,1 / −26,5 |
| Personal-Stopp mit Stellenmenge 0,95 %/J (Stand 30.06. des Vorjahres): 13,0 statt 14,4 [d] | −1,4 | | |
| ÖPNV-Einmaleffekte auf beide Teilhaushalte verteilt [c] | −0,9 | | |
| Klinikum: eigener Abschnitt nicht enthalten, belegt ist der Rest Investitionszuschuss 2,5 | −1,5 bis 0,0 | | |
| Steigende Gebühren im Zuschusstrend (Ordnung 0,35; Bauaufsicht rund 0,25, geschätzt) | −0,6 | | |
| Rahmen Bau Verwaltungsgebäude nicht gehalten: Trend −0,5 (vor Zins), mit Zins [e] | −0,6 | | |
| TH 06 aus eigenen Gruppentrends, 24111 mit Anteil an der Gruppenrate („aus Teilen“) [c] | −0,3 / −0,3 | −17,4 / −4,9 | −61,9 / −22,2 |
| *günstiger* | | | |
| Planvorsicht: Ist 2020–2025 besser als Plan [b] | 5,7 bis 11,0 | | |
| ÖPNV und Schülerbeförderung linear fortgeschrieben (Grenze, nicht Methode B0) | 2,6 / 2,6 | −14,5 / −2,0 | −54,3 / −14,7 |
| Kreisumlage sofort +10 ab 2028 [d] | 1,6 / 1,6 | −15,5 / −3,0 | −6,4 / 33,1 |
| Kreisumlage ein Jahr früher (4/7/7/10/10) [d] | 0,5 / 0,5 | −16,6 / −4,0 | −42,5 / −2,9 |

Jede Zeile einzeln gegen die Hauptrechnung (Ergebnis 2032 mit KU; Zeilen mit Festwert nur realistisch, mit Zins). Nicht addieren: [a] überschneiden sich (gleiche Effekte), die größte gilt; [b] können sich überschneiden; [c] nicht miteinander addieren; [d] Alternativen; [e] überschneiden sich mit dem Substanzerhalt (Gebäude). Festlegung: Hauptrechnung bleibt Blocksumme.

## 3 Wachstum und Überleitung (mit gestufter Kreisumlage)

- Wachstum Zuschussbedarf TH 01–09 je Jahr ab Plan 2027 (236,8), alles in einer Zahl: realistisch 3,75 %, Best Case 2,93 %.
- Realszenario ohne Maßnahmen und ohne KU (Methode B0): 5,76 % je Jahr (Ergebnis 2032 −83,7).
- Eine Zählweise (Regel „Einsparung ist die Bremse“): alle Maßnahmen stecken in der Rate, kein Sparbündel zusätzlich. Nötig je Beginn (Rate ab Beginn auf den Zuschussbedarf des Vorjahres nach dem Realszenario, KU gestuft ab Beginn):

| Beginn | nötig für Ausgleich 2032 | nötig für EK nie negativ | bei 3,5 %: Ergebnis 2032 | EK 2032 | Kassenkredit Ende 2032 |
|---|---:|---:|---:|---:|---:|
| 2028 | 2,51 % | 2,01 % | −14,1 | −53,0 | 91,9 |
| 2029 | 0,74 % | −3,19 % | −31,2 | −113,3 | 152,2 |
| 2030 | −1,08 % | nicht erreichbar | −38,9 | −160,8 | 199,8 |
| 2031 | −6,39 % | nicht erreichbar | −56,2 | −203,6 | 242,5 |

| Überleitung Ergebnis 2032 | realistisch | Best Case |
|---|---:|---:|
| Realszenario (Methode B0) | −83,7 | −83,7 |
| Personal-Stopp (T25) | 14,4 | 20,2 |
| Fester Rahmen Einzelmaßnahmen am Bau, Schulen (Vorgabe des Kreises) | 6,8 | 6,8 |
| Fester Rahmen Einzelmaßnahmen am Bau, Verwaltungsgebäude (Vorgabe des Kreises) | 0,5 | 0,5 |
| übrige belegte Posten der Kapitel | 5,3 | 9,9 |
| Freiwillige Zuschüsse und Sachmittel stufenweise abbauen (ab Ist 2025) | 0,3 | 0,3 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,2 |
| Investitionsvariante | 0,6 | 1,0 |
| Kreisumlage gestuft (+10 Punkte 2032) | 32,6 | 32,6 |
| Zinsen auf den Kassenkredit (Rest) | 4,6 | 5,6 |
| **Hauptrechnung** | **−17,1** | **−4,6** |

## 4 Realszenario nach Methode B0 (ohne Maßnahmen, ohne KU; Entscheidung des Auftraggebers 24.12.2026)

- 2032: Ergebnis −83,7, EK −250,3, Kassenkredit 289,3; Wachstum des Zuschussbedarfs TH 01–09 5,76 % je Jahr ab Plan 2027.
- Herleitung: B1-a #389 −104,3 → ohne die belegten Einmaleffekte −85,2 (Einmaleffekte 17,7: TH 01–05, 08, 09 11,7, TH 06 3,7, TH 07 2,3; Zinsen 1,3) → mit den Prüfungskorrekturen wie in der Hauptrechnung −83,7 (Unterhaltsvorschuss, Umbuchung Ist 2020, Haushaltsreste 2025 im Kassenkredit; Zinsen eingerechnet). Startpunkt und Methode 0, weil B1-a schon Plan 2027 + Blocktrend rechnet. Die Hauptrechnung hängt nicht am Ergebnis des Realszenarios; nur der Startwert der Überleitung ändert sich.

- Abgleich: Blocktrend ohne Posten + Personal ohne Netto-Stopp = Realszenario 2032 (Rest 0,00).
- Substanzerhalt: Die Erhaltungsschritte bei Straßen und Schulen (Unterhaltung, IT) sind als Einmaleffekte aus dem Trend bereinigt; der Anstieg steckt also nicht mehr im Trend. Die Einzelmaßnahmen am Bau hält der Kreis mit festen Rahmen (Vorgabe des Kreises, getrennt vom Trend; Posten 2032: Schulen 6,8, Verwaltungsgebäude 0,5). Den Bedarf nach V-02 (nicht im Plan, daher kein Posten) und das Risiko, dass ein Rahmen nicht gehalten wird, zeigt die Spanne als ungünstige Seite.
- Kreisumlage gestuft +4/+7/+10 ab 2028; Zins 3 % auf den ganzen Kassenkredit; Investitionsvariante wie Abschlussrechnung.

## Landeszuweisungen nach Trend (Auftragskostenpauschale und Ergänzungszuweisungen, Produkt 61111)

- Ist: 2020 28,0 (HH2022_E S. 707), 2021 28,0 (HH2023_HP S. 727), 2022 35,7 (HH2024_HP S. 767), 2023 37,1 (HH2025_T1 S. 773), 2024 46,8 (HH2026_T1 S. 769), 2025 47,9 (HH2027_T1 S. 765).
- Sprünge: 2022 +7,7 (netto +6,9 ohne die Umbuchung der Landeserstattung); 2024 +9,7; dazwischen je rund +1.
- Trend (linear 2020–2025, mit Korrektur Ist 2020): +3,8 je Jahr ab Plan 2027 (49,2), 2032 68,3; Anstieg ab Plan 2027 19,1, ab Ist 2025 20,4. Das entspricht rund 2,3 Sprüngen der Größe 2022/2024.
- Risiko „ein Sprung bleibt aus“ (Ergebnis 2032): kleiner Sprung −6,9 ohne, −7,4 mit Zins; großer Sprung −9,7 ohne, −10,5 mit Zins.
- Finanzplan zum Vergleich: Plan 2027 49,2, 2030 49,6 (+0,14 je Jahr; HH2027_T1 S. 765).

## Belegte Einmaleffekte mit Belegstärke

| Produkt | Jahr | Sprung im Ist | Typ | Belegstärke | Wirkung 2032 auf den Trend | Beleg |
|---|---:|---:|---|---|---:|---|
| 11171 | 2020 | −0,331 | einmalig | Kontozeile | 0,33 | HH2022_E S. 664 |
| 11171 | 2025 | −0,493 | einmalig | Kontozeile | −0,49 | HH2027_T1 S. 715 |
| 11171 | 2025 | 0,854 | stufe | Kontozeile | 0,85 | HH2027_T1 S. 97–98, 715, 716 |
| 12241 | 2025 | 0,285 | einmalig | Ist | 0,29 | Einzelfall: Tierfortnahme aus 2024 (HH2027_T1 S. 86) |
| 12241 | 2020 | −0,110 | stufe | Ist | 0,11 | Mittel nach dem 2. Funktionalreformgesetz, ab 2022 in der Auftragskostenpauschale (HH2022 S. 28) |
| 24321 | 2025 | 2,160 | stufe | Ist | 2,16 | Ist 521102: HH2024_T1 PDF S. 366–500, HH2025_T1 S. 375–507, HH2026_T1 S. 383–510, HH2027_T1 S. 375–492; Einzelmaßnahmen 2027: HH2027_T1 S. 98–102 |
| 24321 | 2025 | 0,923 | stufe | Ist | 0,92 | Bildungsausschuss 23.02.2026, Unterlage Sanierungsmaßnahmen an Schulen, PDF S. 18; Niederschrift, PDF S. 2; HH2024_T1 PDF S. 366–500; HH2027_T1 S. 375–492 |
| 24321 | 2025 | 0,628 | stufe | Schätzung | 0,63 | Ist der Konten 524101 und 524104: HH2023_HP PDF S. 354–485, HH2024_T1 PDF S. 366–500, HH2025_T1 S. 375–507, HH2026_T1 S. 383–510, HH2027_T1 S. 375–492 |
| 24321 | 2025 | 0,410 | stufe | Ist | 0,41 | Kreistag 21.04.2021, BV 092/2020/1, Anlage 5 „Übersicht zu den Folgekosten“, S. 1; HH2027_T1 S. 463 |
| 31111 | 2022 | 0,227 | stufe | Schätzung | 0,40 | HH2023_HP S. 46; StaLA 6K101 2021 S. 10, 2022 S. 11 |
| 31141 | 2023 | 0,450 | stufe | Schätzung | 0,78 | Sozial- und Gesundheitsausschuss 25.09.2023, Niederschrift S. 4; HH2025_T1 S. 555 |
| 31161 | 2020 | 0,484 | einmalig | Kontozeile | −1,31 | HH2022_HP S. 48–49 (Grundsicherung, 100 % Bundeserstattung; 2019, 2021–2025 je < 0,1) |
| 36111 | 2020 | −0,324 | einmalig | Ist | 0,79 | HH2021_T1 S. 62; HH2022_E S. 595; HH2023_HP S. 607 |
| 36311 | 2024 | −0,208 | einmalig | Kontozeile | 0,00 | HH2027_T1 S. 639, HH2026_T1 S. 647, Konto 458202: Auflösung einer Rückstellung, läuft 2027 aus |
| 36311 | 2025 | −0,120 | einmalig | Kontozeile | −0,21 | HH2027_T1 S. 639, HH2026_T1 S. 647, Konto 458202: Auflösung einer Rückstellung, läuft 2027 aus |
| 36332 | 2020 | −0,549 | einmalig | Kontozeile | 1,33 | HH2022_E S. 614, Konto 458300: Auflösung zweifelhafter Forderungen (vorläufiges Ist) |
| 36341 | 2020 | 0,333 | einmalig | Ist | −0,83 | Buchung: Inobhutnahme in Einrichtungen bis 2022 bei 36341, seit 2023 bei 36342 (HH2025_T1 S. 72) |
| 36342 | 2020 | −0,333 | einmalig | Ist | 0,81 | HH2025_T1 S. 72: Aufwand für Inobhutnahmen in Einrichtungen 2020 |
| 36371 | 2022 | 0,234 | stufe | Ist | 0,40 | HH2023_HP S. 24, 643: Erstattung seit 2022 in der allgemeinen Zuweisung |
| 36711 | 2025 | 0,059 | stufe | Kontozeile | 0,06 | HH2027_T1 S. 470, Konto 529100 |
| 41411 | 2025 | −0,188 | einmalig | Kontozeile | −0,19 | Landesgeld für Personal aus dem Pakt für den öffentlichen Gesundheitsdienst (HH2027_T1 S. 37, 86, 689–703, Konto 414105): Teil, der nach 2026 wegfällt |
| 41431 | 2025 | −0,333 | einmalig | Kontozeile | −0,33 | Landesgeld für Personal aus dem Pakt für den öffentlichen Gesundheitsdienst (HH2027_T1 S. 37, 86, 689–703, Konto 414105): Teil, der nach 2026 wegfällt |
| 41431 | 2025 | −0,091 | stufe | Kontozeile | −0,09 | Landesgeld für Personal aus dem Pakt für den öffentlichen Gesundheitsdienst (HH2027_T1 S. 37, 86, 689–703, Konto 414105): Teil, der laut Plan 2027 bleibt |
| 41441 | 2025 | −0,278 | einmalig | Kontozeile | −0,28 | Landesgeld für Personal aus dem Pakt für den öffentlichen Gesundheitsdienst (HH2027_T1 S. 37, 86, 689–703, Konto 414105): Teil, der nach 2026 wegfällt |
| 41442 | 2020 | −0,021 | einmalig | Ist | 0,02 | Impfzentrum, seit 2024 ohne Kosten (HH2022_E und HH2027_T1, Teilergebnisplan 41442) |
| 54211 | 2025 | 5,098 | einmalig | Kontozeile | 5,10 | HH2027_T1 S. 743 |
| 54211 | 2020 | −0,434 | einmalig | Kontozeile | 0,43 | HH2022_E S. 685 |
| 54211 | 2025 | −0,055 | einmalig | Kontozeile | −0,05 | HH2027_T1 S. 743 |
| 54211 | 2020 | 0,244 | einmalig | Kontozeile | −0,24 | HH2022_E S. 686 |
| 54711 | 2025 | 1,400 | stufe | Planwert | 2,44 | HH2025_T1 S. 61; HH2025_NT1 S. 12 |
| 54711 | 2025 | 0,262 | stufe | Planwert | 0,46 | HH2025_T1 S. 62 |
| 54711 | 2022 | 0,200 | stufe | Planwert | 0,35 | HH2022_HP S. 55; HH2023_HP S. 54 |
| 54711 | 2024 | 0,090 | stufe | Planwert | 0,16 | HH2023_HP S. 55 |
| 54711 | 2025 | 0,231 | einmalig | Planwert | 0,40 | HH2025_NT1 S. 12 |
| 55411 | 2020 | −0,099 | einmalig | Kontozeile | 0,10 | HH2022_E S. 691 |
| 55411 | 2025 | −0,080 | einmalig | Kontozeile | −0,08 | HH2027_T1 S. 749 |
| 56141 | 2020 | −0,059 | einmalig | Kontozeile | 0,06 | HH2022_E S. 697 |
| 56151 | 2020 | −0,339 | einmalig | Kontozeile | 0,34 | HH2022_E S. 700 |
| 56151 | 2020 | −0,202 | einmalig | Kontozeile | 0,20 | HH2022_E S. 700 |
| 57311 | 2020 | 0,500 | einmalig | Ist | −0,50 | HH2022_E S. 285 |
| 57311 | 2024 | 0,196 | einmalig | Ist | 0,00 | Jahresabschluss 2024 S. 59 |
| 57311 | 2024 | −0,139 | einmalig | Ist | 0,00 | Jahresabschluss 2024 S. 59 |
| 57311 | 2025 | 2,000 | einmalig | Ist | 2,00 | HH2027_T1 S. 301 |

Belegstärke ohne Angabe im Kapitel: die in der Prüfung als schwach eingestuften Belege fest (ÖPNV-Planwerte, Ukraine-Wechsel, Energie Schulen), sonst „Kontozeile“, wenn ein Konto genannt ist, sonst „Ist“. Ohne schwach belegte ungünstige Effekte: es gibt keine.

## Bekannte Basisabweichungen (Korrektur mit dem gesammelten Basisstand)

- UVG 34111: Modell ersetzt nur den Rückgriff (Plan 2,3 → Ist 0,92); Wertberichtigung und Abführung ans Land sinken mit. Realszenario rund 0,8 Mio. EUR je Jahr zu ungünstig (2032 rund 1). Befund T48 (PR #420): in der Abschlussrechnung korrigiert (nur Kapitelposten); im Realszenario B1-a unverändert bis zur Entscheidung des Auftraggebers.
