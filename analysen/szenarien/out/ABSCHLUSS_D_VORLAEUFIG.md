# Abschlussrechnung Teil D nach Regel B0 – VORLÄUFIG

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py`. Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. Kapitelprodukte in wirkung.json: 116. Hauptrechnung = Blocksumme (Niveau Plan 2027 + 5 Jahre Blocktrend) − belegte Posten − belegte Einmaleffekte (nach Plan-2027-Anteil im Block); keine Untergrenze. Die Lücke bleibt offen; keine unbelegten Maßnahmen.

## 0 Stufen 2032 (Ergebnis / EK / KK höchstens)

| Stufe | realistisch ohne KU | realistisch KU gestuft | Best Case ohne KU | Best Case KU gestuft |
|---|---:|---:|---:|---:|
| 1 nur belegte Posten | −81,0 / −250,0 / 282,5 | −45,9 / −147,7 / 180,1 | −67,7 / −208,1 / 239,7 | −32,6 / −105,8 / 137,4 |
| 2 Hauptrechnung: zusätzlich belegte Einmaleffekte | −59,1 / −187,7 / 220,1 | −24,0 / −85,3 / 117,8 | −45,8 / −145,8 / 177,3 | −10,7 / −43,4 / 75,0 |

Einmaleffekte bereinigen nur den Sprung: im linearen Block senken (oder erhöhen) sie den Trend 2032 genau um ihren Betrag, in TH 06/07 wirken sie über die Jahresrate (z. B. ÖPNV 2,18 Sprung → 3,8 im Jahr 2032). Beleg je Effekt, P bestätigt.

## 1 Ergebnis, Eigenkapital und Kassenkredit (Stufe 2)

| Fall | Größe | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---|---:|---:|---:|---:|---:|
| realistisch, ohne KU | Ergebnis | −54,1 | −57,1 | −51,9 | −55,1 | −59,1 |
| realistisch, ohne KU | Eigenkapital 31.12. | 35,6 | −21,5 | −73,4 | −128,5 | −187,7 |
| realistisch, ohne KU | Kassenkredit 31.12. | 20,6 | 65,9 | 113,8 | 165,0 | 220,1 |
| realistisch, KU gestuft | Ergebnis | −43,7 | −46,0 | −29,7 | −31,5 | −24,0 |
| realistisch, KU gestuft | Eigenkapital 31.12. | 46,0 | 0,0 | −29,8 | −61,3 | −85,3 |
| realistisch, KU gestuft | Kassenkredit 31.12. | 10,2 | 44,5 | 70,2 | 97,7 | 117,8 |
| Best Case, ohne KU | Ergebnis | −51,0 | −51,0 | −43,4 | −44,3 | −45,8 |
| Best Case, ohne KU | Eigenkapital 31.12. | 38,7 | −12,2 | −55,6 | −99,9 | −145,8 |
| Best Case, ohne KU | Kassenkredit 31.12. | 17,4 | 56,4 | 95,6 | 135,7 | 177,3 |
| Best Case, KU gestuft | Ergebnis | −40,6 | −39,9 | −21,2 | −20,7 | −10,7 |
| Best Case, KU gestuft | Eigenkapital 31.12. | 49,1 | 9,2 | −12,0 | −32,7 | −43,4 |
| Best Case, KU gestuft | Kassenkredit 31.12. | 7,0 | 34,9 | 52,0 | 68,5 | 75,0 |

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
| übrige Produkte des Blocks TH 06 | Rest | 1,3 | 3,9 | 3,9 | −2,3 / −2,3 |  |
| Gesundheit | 0,03 Mio./J | 0,4 | 0,6 | 0,6 | −0,1 / −0,1 | 0,6 |
| übrige Produkte des Blocks TH 07 | Rest | 0,0 | 0,2 | 0,2 | −0,2 / −0,2 |  |
| übrige Produkte des Blocks TH 01–05, 08, 09 | Rest | −0,2 | −4,9 | −4,9 | 4,7 / 4,7 |  |
| Ordnung | 0,00 Mio./J | −1,5 | −1,2 | −1,2 | 0,0 / 0,0 | −1,2 |
| Personal (Querschnitt) | B1-a − Netto-Stopp T25 | 82,3 | 94,7 | 89,0 | 3,1 / 8,8 | |

Prüfstein (B0): Blockrest gegen den eigenen Ist-Trend der übrigen Produkte des Blocks, 2032 realistisch:

- TH 01–05, 08, 09: Rest −4,9, eigener Trend der übrigen Produkte −0,2, Unterschied −4,7: −4,6 aus der Gruppe 24111/54711 (Gegenbuchung zu TH 06), −0,2 Ist-Abweichung Block gegen Produkte.
- TH 06: Rest 3,9, eigener Trend der übrigen Produkte 1,3, Unterschied 2,6 (Blocksumme bleibt, Festlegung Koordinator 23.12.).
- TH 07: Rest 0,2, eigener Trend der übrigen Produkte 0,0, Unterschied 0,2.
- Zusammen −1,9: so viel ungünstiger (+) bzw. günstiger (−) ist die Blocksumme als die Summe der eigenen Trends.
- Risiko ÖPNV (nur Risikoband, B0): Einzelrate 54711 13,4 %/J statt gemeinsamer Rate.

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

Weitere Spanne aus der tiefen QA (Wirkung auf das Ergebnis 2032, von … bis; + besser, − schlechter; nicht in der Hauptrechnung):

| Punkt | Wirkung 2032 |
|---|---:|
| Rückfluss der Kreisumlage über das FAG (N1) | −2,8 bis −2,1 |
| Substanzerhalt nach V-02: Gebäude 3–6, Straßen bis 5, Schul-IT rund 1 (B3; nicht im Plan) | −10,7 bis −4,0 |
| Klinikum: Abschnitt K nicht enthalten, belegt ist der Rest Investitionszuschuss (N1) | −2,5 |
| OBS-Endabrechnung 0,231 über die Rate (N6) | −0,4 |
| Stufen im Trend der Landeszuweisungen herausgerechnet (G1; Grundsatzfrage, entscheidet Christian) | −17,0 bis 0,0 |
| Planvorsicht: Ist besser als Plan (N1) | 5,7 bis 11,0 |

Festlegung 14:03: Hauptrechnung bleibt Blocksumme; „aus Teilen“ weicht netto um −1,3 / −1,3 ab.

Ungünstige Seite der Spanne (offengelegt, nicht in der Hauptrechnung): steigende Gebühren im Zuschusstrend, 2032 zusammen rund 0,6 Mio. EUR: Ordnung, Zulassungsgebühren (Gegenrechnung je Konto, #453) 0,35; Bau und Umwelt, Bauaufsicht (aus 0,22 über Finanzplanung 2030, #456) 0,25 (Schätzung).

## 3 Wachstum und Überleitung (mit gestufter Kreisumlage)

- Wachstum Zuschussbedarf TH 01–09 je Jahr ab Plan 2027 (236,8), alles in einer Zahl: realistisch 4,27 %, Best Case 3,42 %.
- Dieselbe Prognose in der Zählweise Teil 1.2 (Personal T25, freiwillige Leistungen −25 % und Entgelte zusätzlich zur Rate, ohne pauschale 10 %): realistisch 5,59 %, Best Case 5,18 %.
- Grenze für den Ausgleich 2032 in dieser Zählweise (Start 2028, KU gestuft, ohne pauschale 10 %): 3,98 % je Jahr. Nur Vergleichsrechnung; Teil 1–6 unverändert.

| Überleitung Ergebnis 2032 | realistisch | Best Case |
|---|---:|---:|
| Realszenario B1-a | −104,3 | −104,3 |
| Personal-Stopp (T25) | 14,4 | 20,2 |
| belegte Posten der Kapitel | 5,3 | 10,1 |
| belegte Einmaleffekte (Trend bereinigt) | 20,4 | 20,4 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,7 |
| Investitionsvariante | 0,6 | 1,0 |
| Kreisumlage gestuft (+10 Punkte 2032) | 32,6 | 32,6 |
| Zinsen auf den Kassenkredit (Rest) | 5,5 | 6,6 |
| **Hauptrechnung** | **−24,0** | **−10,7** |

## 4 Vorschlag: Realszenario B1-a nach B0 (ohne Maßnahmen, ohne KU, ohne Kapitelposten; Teil 1–6 unverändert)

- 2032: Ergebnis −82,4, EK −249,3, KK 282,6 (B1-a #389: −104,3).
- Differenz 21,9: Einmaleffekte 20,4 (TH 01–05, 08, 09 13,1, TH 06 5,0, TH 07 2,3), Zinsen 1,5; Startpunkt und Methode 0, weil B1-a schon Plan 2027 + Blocktrend rechnet.

- Abgleich: Blocktrend ohne Posten + Personal ohne Netto-Stopp = Realszenario 2032 (Rest 0,00).
- Substanzerhalt: Die Stufen Bau, Schulen und IT sind als Einmaleffekte aus dem Trend bereinigt; der Anstieg steckt also nicht mehr im Trend. Den Bedarf nach V-02 (nicht im Plan, daher kein Posten) zeigt die Spanne als ungünstige Seite.
- Kreisumlage gestuft +4/+7/+10 ab 2028; Zins 3 % auf den ganzen Kassenkredit; Investitionsvariante wie Abschlussrechnung.

## Bekannte Basisabweichungen (Korrektur mit dem gesammelten Basisstand)

- UVG 34111: Modell ersetzt nur den Rückgriff (Plan 2,3 → Ist 0,92); Wertberichtigung und Abführung ans Land sinken mit. Realszenario rund 0,8 Mio. EUR je Jahr zu ungünstig (2032 rund 1). Befund T48 (PR #420), Korrektur nach P-Bestätigung; dann nicht zusätzlich über den Kapitelpfad Jugend zählen.
