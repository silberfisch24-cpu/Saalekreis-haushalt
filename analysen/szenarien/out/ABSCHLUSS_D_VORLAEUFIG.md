# Abschlussrechnung Teil D nach Regel B0 – VORLÄUFIG

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py`. Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. Kapitelprodukte in wirkung.json: 116. Hauptrechnung = Blocksumme (Niveau Plan 2027 + 5 Jahre Blocktrend) − belegte Posten − belegte Einmaleffekte (nach Plan-2027-Anteil im Block); keine Untergrenze. Die Lücke bleibt offen; keine unbelegten Maßnahmen.

## 0 Stufen 2032 (Ergebnis / EK / KK höchstens)

| Stufe | realistisch ohne KU | realistisch KU gestuft | Best Case ohne KU | Best Case KU gestuft |
|---|---:|---:|---:|---:|
| 1 nur belegte Posten | −79,5 / −243,1 / 281,2 | −44,3 / −140,7 / 178,8 | −66,2 / −201,2 / 238,4 | −31,0 / −98,8 / 136,0 |
| 2 Hauptrechnung: zusätzlich belegte Einmaleffekte | −59,0 / −184,4 / 222,5 | −23,8 / −82,0 / 120,2 | −45,7 / −142,5 / 179,7 | −10,5 / −40,1 / 77,4 |

Einmaleffekte bereinigen nur den Sprung: im linearen Block senken (oder erhöhen) sie den Trend 2032 genau um ihren Betrag, in TH 06/07 wirken sie über die Jahresrate (z. B. ÖPNV 2,18 Sprung → 3,8 im Jahr 2032). Beleg je Effekt, P bestätigt.

## 1 Ergebnis, Eigenkapital und Kassenkredit (Stufe 2)

| Fall | Größe | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---|---:|---:|---:|---:|---:|
| realistisch, ohne KU | Ergebnis | −53,0 | −56,3 | −51,2 | −54,7 | −59,0 |
| realistisch, ohne KU | Eigenkapital 31.12. | 36,7 | −19,5 | −70,7 | −125,4 | −184,4 |
| realistisch, ohne KU | Kassenkredit 31.12. | 25,1 | 69,6 | 116,8 | 167,5 | 222,5 |
| realistisch, KU gestuft | Ergebnis | −42,6 | −45,2 | −29,1 | −31,1 | −23,8 |
| realistisch, KU gestuft | Eigenkapital 31.12. | 47,1 | 2,0 | −27,1 | −58,2 | −82,0 |
| realistisch, KU gestuft | Kassenkredit 31.12. | 14,8 | 48,1 | 73,2 | 100,3 | 120,2 |
| Best Case, ohne KU | Ergebnis | −49,8 | −50,1 | −42,7 | −43,9 | −45,7 |
| Best Case, ohne KU | Eigenkapital 31.12. | 39,9 | −10,2 | −52,9 | −96,8 | −142,5 |
| Best Case, ohne KU | Kassenkredit 31.12. | 21,9 | 60,0 | 98,5 | 138,3 | 179,7 |
| Best Case, KU gestuft | Ergebnis | −39,5 | −39,0 | −20,6 | −20,3 | −10,5 |
| Best Case, KU gestuft | Eigenkapital 31.12. | 50,2 | 11,3 | −9,3 | −29,6 | −40,1 |
| Best Case, KU gestuft | Kassenkredit 31.12. | 11,6 | 38,5 | 54,9 | 71,0 | 77,4 |

## 2 Bereiche 2032 (ohne Personal, mit KU-Fall gleich): eigener Gruppentrend und Blockrest

Regel B0 (DOKUPRAXIS, #407): Hauptrechnung = Summe je Block wie im Realszenario (Abschnitt 1). Bereiche mit Kapitel zeigen den eigenen Gruppentrend (Plan 2027 + 5 Jahre, Ist 2020–2025 um belegte Einmaleffekte bereinigt; TH 06/07 Jahresrate, übrige linear) minus belegte Posten (massnahme, entwicklung). Der Rest jedes Blocks steht als eigene Zeile. Die Zeilen ergeben zusammen genau die Hauptrechnung.

Abstand = Zielpfad 3,5 % je Jahr ab Plan 2027 − Wert 2032 (+ frei / − verbraucht). Kontrollwert = Summe `trend_2032` des Kapitels − belegte Posten (Kapitel rechnen teils ab Ist 2025 oder mit Umbuchungen zwischen Gruppen; nur Hinweis).

| Bereich | Trend der Gruppe | Plan 2027 | 2032 realistisch | 2032 Best Case | Abstand real / best | Kontrollwert Kapitel real |
|---|---|---:|---:|---:|---:|---:|
| Hilfen zur Erziehung | 9,05 %/J | 41,5 | 62,6 | 61,2 | −13,3 / −11,9 | 62,6 |
| ÖPNV und Schülerbeförderung | 7,57 %/J | 28,5 | 40,1 | 37,6 | −6,3 / −3,8 | 40,1 |
| Schulen | 0,82 Mio./J | 25,6 | 29,2 | 28,9 | 1,2 / 1,5 | 29,0 |
| Soziales | 4,06 %/J | 19,0 | 23,1 | 23,1 | −0,6 / −0,6 | 23,1 |
| Kita | 3,59 %/J | 16,4 | 16,1 | 16,1 | 3,5 / 3,5 | 16,1 |
| Verwaltung | 0,11 Mio./J | 13,3 | 15,4 | 15,2 | 0,4 / 0,6 | 15,4 |
| Übrige Jugend | 4,38 %/J | 4,9 | 6,2 | 6,2 | −0,5 / −0,5 | 6,2 |
| Bau, Straßen, Umwelt | 0,00 Mio./J | 3,3 | 5,1 | 4,8 | −1,1 / −0,9 | 5,1 |
| Kultur und freiwillige Leistungen (Übernahme) | Wirkung gegen Blocktrend | 1,9 | 0,8 | −0,5 | 1,5 / 2,8 |  |
| übrige Produkte des Blocks TH 06 | Rest | 1,3 | 5,2 | 5,2 | −3,7 / −3,7 |  |
| Gesundheit | 0,03 Mio./J | 0,4 | 0,6 | 0,6 | −0,1 / −0,1 | 0,6 |
| übrige Produkte des Blocks TH 07 | Rest | 0,0 | 0,2 | 0,2 | −0,2 / −0,2 |  |
| übrige Produkte des Blocks TH 01–05, 08, 09 | Rest | −0,2 | −4,9 | −4,9 | 4,7 / 4,7 |  |
| Ordnung | 0,00 Mio./J | −1,5 | −1,2 | −1,2 | 0,0 / 0,0 | −1,2 |
| Personal (Querschnitt) | B1-a − Netto-Stopp T25 | 82,3 | 94,7 | 89,0 | 3,1 / 8,8 | |

Prüfstein (B0): Blockrest gegen den eigenen Ist-Trend der übrigen Produkte des Blocks, 2032 realistisch:

- TH 01–05, 08, 09: Rest −4,9, eigener Trend der übrigen Produkte −0,2, Unterschied −4,7: −4,6 aus der Gruppe 24111/54711 (Gegenbuchung zu TH 06), −0,2 Ist-Abweichung Block gegen Produkte.
- TH 06: Rest 5,2, eigener Trend der übrigen Produkte 2,0, Unterschied 3,2 (Blocksumme bleibt, Festlegung Koordinator 23.12.).
- TH 07: Rest 0,2, eigener Trend der übrigen Produkte 0,0, Unterschied 0,2.
- Zusammen −1,3: so viel ungünstiger (+) bzw. günstiger (−) ist die Blocksumme als die Summe der eigenen Trends.
- Risiko ÖPNV (nur Risikoband, B0): Einzelrate 54711 13,4 %/J statt gemeinsamer Rate.

## Spanne und Empfindlichkeit (2032 mit KU, realistisch / Best Case)

| Lesart | Ergebnis | EK |
|---|---:|---:|
| günstige Grenze, nicht B0: ÖPNV und Schülerbeförderung linear (D06-OEPNV ist_trend) | −21,6 / −8,3 | −76,2 / −34,3 |
| **Hauptrechnung (Blocksummen)** | −23,8 / −10,5 | −82,0 / −40,1 |
| Vergleich „aus Teilen“: TH 06 aus eigenen Gruppentrends, 24111 mit Anteil an der Gruppenrate [c] | −24,5 / −11,2 | −83,7 / −41,8 |
| Risiko: ÖPNV allein 13,4 %/J (Einzelraten je Produkt) | −31,1 / −17,8 | −101,0 / −59,1 |
| Kreisumlage ein Jahr später (0/4/4/7/7) | −34,4 / −21,1 | −113,4 / −71,5 |
| Kreisumlage ein Jahr früher (4/7/7/10/10) | −23,3 / −10,0 | −63,3 / −21,4 |
| Kreisumlage sofort +10 ab 2028 | −22,2 / −8,9 | −27,2 / 14,6 |
| Einmaleffekte ohne die drei größten (24321, 54211, 54711) | −39,4 / −26,1 | −126,8 / −84,9 |
| Stufen streng: Preis- und Unterhaltsschritte im Trend (24321 Bau, Unterhaltung, Energie; 11171) [a] | −30,1 / −16,8 | −100,3 / −58,4 |
| Stufen streng: alle Stufen im Trend, nur „einmalig“ bereinigt [a] | −36,1 / −22,8 | −116,5 / −74,6 |
| ohne schwach belegte günstige Effekte (Planwert, Schätzung) [a] | −30,0 / −16,7 | −98,6 / −56,7 |
| ohne schwach belegte ungünstige Effekte (Planwert, Schätzung) | −23,8 / −10,5 | −82,0 / −40,1 |

Weitere Spanne aus der tiefen QA (Wirkung auf das Ergebnis 2032, von … bis; + besser, − schlechter; nicht in der Hauptrechnung). Jede Zeile einzeln gegen die Hauptrechnung: [a] überschneiden sich (gleiche Effekte), nicht addieren, die größte gilt; [b] können sich überschneiden; [c] nicht mit „aus Teilen“ addieren.

| Punkt | Wirkung 2032 |
|---|---:|
| Substanzerhalt nach V-02 nicht im Trend: Gebäude 3–6, Straßen bis 5, Schul-IT rund 1 (P B3; nicht im Plan) [a] | −10,7 bis −4,0 |
| Rückfluss der Kreisumlage über das FAG bei KU über Plan (P) | −2,8 bis −2,1 |
| Klinikum: Abschnitt K nicht enthalten, belegt ist der Rest Investitionszuschuss 2,5 (P) | −1,5 bis 0,0 |
| ÖPNV-Einmaleffekte auf beide Teilhaushalte verteilt (Q B5) [c] | −0,8 |
| Stufen im Trend der Landeszuweisungen gleich behandelt (G1; entscheidet Christian) | −17,5 bis 0,0 |
| Planvorsicht: Ist 2020–2025 besser als Plan (P, A3/A5) [b] | 5,7 bis 11,0 |
| Hoher Startpunkt Schulen: 6,9 Einzelmaßnahmen im Plan 2027, Mittel 2024–2027 (P2) [b] | 1,3 |

Festlegung 14:03: Hauptrechnung bleibt Blocksumme; „aus Teilen“ weicht netto um −0,7 / −0,7 ab.

Ungünstige Seite der Spanne (offengelegt, nicht in der Hauptrechnung): steigende Gebühren im Zuschusstrend, 2032 zusammen rund 0,6 Mio. EUR: Ordnung, Zulassungsgebühren (Gegenrechnung je Konto, #453) 0,35; Bau und Umwelt, Bauaufsicht (aus 0,22 über Finanzplanung 2030, #456) 0,25 (Schätzung).

## 3 Wachstum und Überleitung (mit gestufter Kreisumlage)

- Wachstum Zuschussbedarf TH 01–09 je Jahr ab Plan 2027 (236,8), alles in einer Zahl: realistisch 4,37 %, Best Case 3,51 %.
- Dieselbe Prognose in der Zählweise Teil 1.2 (Personal T25, freiwillige Leistungen −25 % und Entgelte zusätzlich zur Rate, ohne pauschale 10 %): realistisch 5,68 %, Best Case 5,27 %.
- Grenze für den Ausgleich 2032 in dieser Zählweise (Start 2028, KU gestuft, ohne pauschale 10 %): 3,98 % je Jahr. Nur Vergleichsrechnung; Teil 1–6 unverändert.

| Überleitung Ergebnis 2032 | realistisch | Best Case |
|---|---:|---:|
| Realszenario B1-a | −104,3 | −104,3 |
| Personal-Stopp (T25) | 14,4 | 20,2 |
| belegte Posten der Kapitel | 5,3 | 10,1 |
| belegte Einmaleffekte (Trend bereinigt) | 19,1 | 19,1 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,7 |
| Investitionsvariante | 0,6 | 1,0 |
| Kreisumlage gestuft (+10 Punkte 2032) | 32,6 | 32,6 |
| K1 UVG nur Kapitelposten (Modellersetzung Rückgriff entfällt) | 2,4 | 2,4 |
| K2 Umbuchung Landeserstattung → AKP auch im Ist 2020 der Landeszuweisungen | −0,8 | −0,8 |
| Zinsen auf den Kassenkredit (Rest; enthält K4 Haushaltsreste im Kassenkredit) | 5,4 | 6,5 |
| **Hauptrechnung** | **−23,8** | **−10,5** |

## 4 Vorschlag: Realszenario B1-a nach B0 (ohne Maßnahmen, ohne KU, ohne Kapitelposten; Teil 1–6 unverändert)

- 2032: Ergebnis −83,8, EK −253,0, KK 286,3 (B1-a #389: −104,3).
- Differenz 20,5: Einmaleffekte 19,1 (TH 01–05, 08, 09 13,1, TH 06 3,7, TH 07 2,3), Zinsen 1,4; Startpunkt und Methode 0, weil B1-a schon Plan 2027 + Blocktrend rechnet.

- Abgleich: Blocktrend ohne Posten + Personal ohne Netto-Stopp = Realszenario 2032 (Rest 0,00).
- Substanzerhalt: Die Stufen Bau, Schulen und IT sind als Einmaleffekte aus dem Trend bereinigt; der Anstieg steckt also nicht mehr im Trend. Den Bedarf nach V-02 (nicht im Plan, daher kein Posten) zeigt die Spanne als ungünstige Seite.
- Kreisumlage gestuft +4/+7/+10 ab 2028; Zins 3 % auf den ganzen Kassenkredit; Investitionsvariante wie Abschlussrechnung.

## Belegte Einmaleffekte mit Belegstärke (K9)

| Produkt | Jahr | Sprung im Ist | Typ | Belegstärke | Wirkung 2032 auf den Trend | Beleg |
|---|---:|---:|---|---|---:|---|
| 11171 | 2020 | −0,331 | einmalig | Kontozeile | 0,33 | HH2022_E S. 664 |
| 11171 | 2025 | −0,493 | einmalig | Kontozeile | −0,49 | HH2027_T1 S. 715 |
| 11171 | 2025 | 0,854 | stufe | Kontozeile | 0,85 | HH2027_T1 S. 97–98, 715, 716 |
| 12241 | 2025 | 0,285 | einmalig | Ist | 0,29 | Einzelfall: Tierfortnahme aus 2024 (HH2027_T1 S. 86) |
| 12241 | 2020 | −0,110 | stufe | Ist | 0,11 | Mittel nach dem 2. Funktionalreformgesetz, ab 2022 in der Auftragskostenpauschale (HH2022 S. 28) |
| 24321 | 2025 | 3,067 | stufe | Ist | 3,07 | Ist 521102: HH2025_T1 S. 375–507, HH2026_T1 S. 383–510, HH2027_T1 S. 375–492; Einzelmaßnahmen 2027: HH2027_T1 S. 98–102 |
| 24321 | 2025 | 1,111 | stufe | Ist | 1,11 | Bildungsausschuss 23.02.2026, Unterlage Sanierungsmaßnahmen an Schulen, PDF S. 18; Niederschrift, PDF S. 2; HH2027_T1 S. 375–492 |
| 24321 | 2025 | 0,747 | stufe | Schätzung | 0,75 | HH2023_HP S. 43; HH2025_T1 S. 44 |
| 24321 | 2025 | 0,553 | stufe | Ist | 0,55 | Kreistag 2021, Folgekosten DigitalPakt; HH2027_T1 S. 463 |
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

Belegstärke ohne Angabe im Kapitel: schwache Belege nach QA (P2 5–7) fest, sonst „Kontozeile“, wenn ein Konto genannt ist, sonst „Ist“.

## Bekannte Basisabweichungen (Korrektur mit dem gesammelten Basisstand)

- UVG 34111: Modell ersetzt nur den Rückgriff (Plan 2,3 → Ist 0,92); Wertberichtigung und Abführung ans Land sinken mit. Realszenario rund 0,8 Mio. EUR je Jahr zu ungünstig (2032 rund 1). Befund T48 (PR #420), Korrektur nach P-Bestätigung; dann nicht zusätzlich über den Kapitelpfad Jugend zählen.
