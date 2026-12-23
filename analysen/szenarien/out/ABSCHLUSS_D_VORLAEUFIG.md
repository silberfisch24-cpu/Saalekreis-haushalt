# Abschlussrechnung Teil D nach Regel B0 – VORLÄUFIG

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py`. Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. Kapitelprodukte in wirkung.json: 116. Hauptrechnung = Blocksumme (Niveau Plan 2027 + 5 Jahre Blocktrend) − belegte Posten − belegte Einmaleffekte (nach Plan-2027-Anteil im Block); keine Untergrenze. Die Lücke bleibt offen; keine unbelegten Maßnahmen.

## 0 Stufen 2032 (Ergebnis / EK / KK höchstens)

| Stufe | realistisch ohne KU | realistisch KU gestuft | Best Case ohne KU | Best Case KU gestuft |
|---|---:|---:|---:|---:|
| 1 nur belegte Posten | −81,0 / −250,0 / 282,5 | −45,9 / −147,7 / 180,1 | −67,7 / −208,1 / 239,7 | −32,6 / −105,8 / 137,4 |
| 2 Hauptrechnung: zusätzlich belegte Einmaleffekte | −60,4 / −191,5 / 224,0 | −25,3 / −89,1 / 121,6 | −47,1 / −149,6 / 181,2 | −12,0 / −47,2 / 78,8 |

Einmaleffekte bereinigen nur den Sprung: im linearen Block senken (oder erhöhen) sie den Trend 2032 genau um ihren Betrag, in TH 06/07 wirken sie über die Jahresrate (z. B. ÖPNV 2,18 Sprung → 3,8 im Jahr 2032). Beleg je Effekt, P bestätigt.

## 1 Ergebnis, Eigenkapital und Kassenkredit (Stufe 2)

| Fall | Größe | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---|---:|---:|---:|---:|---:|
| realistisch, ohne KU | Ergebnis | −54,3 | −57,6 | −52,6 | −56,2 | −60,4 |
| realistisch, ohne KU | Eigenkapital 31.12. | 35,4 | −22,3 | −74,9 | −131,1 | −191,5 |
| realistisch, ohne KU | Kassenkredit 31.12. | 20,9 | 66,7 | 115,3 | 167,5 | 224,0 |
| realistisch, KU gestuft | Ergebnis | −44,0 | −46,5 | −30,5 | −32,5 | −25,3 |
| realistisch, KU gestuft | Eigenkapital 31.12. | 45,7 | −0,8 | −31,3 | −63,8 | −89,1 |
| realistisch, KU gestuft | Kassenkredit 31.12. | 10,5 | 45,2 | 71,7 | 100,3 | 121,6 |
| Best Case, ohne KU | Ergebnis | −51,2 | −51,5 | −44,1 | −45,4 | −47,1 |
| Best Case, ohne KU | Eigenkapital 31.12. | 38,5 | −13,0 | −57,1 | −102,5 | −149,6 |
| Best Case, ohne KU | Kassenkredit 31.12. | 17,7 | 57,1 | 97,1 | 138,3 | 181,2 |
| Best Case, KU gestuft | Ergebnis | −40,8 | −40,4 | −22,0 | −21,8 | −12,0 |
| Best Case, KU gestuft | Eigenkapital 31.12. | 48,9 | 8,5 | −13,5 | −35,3 | −47,2 |
| Best Case, KU gestuft | Kassenkredit 31.12. | 7,3 | 35,6 | 53,5 | 71,0 | 78,8 |

## 2 Bereiche 2032 (ohne Personal, mit KU-Fall gleich): eigener Gruppentrend und Blockrest

Regel B0 (DOKUPRAXIS, #407): Hauptrechnung = Summe je Block wie im Realszenario (Abschnitt 1). Bereiche mit Kapitel zeigen den eigenen Gruppentrend (Plan 2027 + 5 Jahre, Ist 2020–2025 um belegte Einmaleffekte bereinigt; TH 06/07 Jahresrate, übrige linear) minus belegte Posten (massnahme, entwicklung). Der Rest jedes Blocks steht als eigene Zeile. Die Zeilen ergeben zusammen genau die Hauptrechnung.

Abstand = Zielpfad 3,5 % je Jahr ab Plan 2027 − Wert 2032 (+ frei / − verbraucht). Kontrollwert = Summe `trend_2032` des Kapitels − belegte Posten (Kapitel rechnen teils ab Ist 2025 oder mit Umbuchungen zwischen Gruppen; nur Hinweis).

| Bereich | Trend der Gruppe | Plan 2027 | 2032 realistisch | 2032 Best Case | Abstand real / best | Kontrollwert Kapitel real |
|---|---|---:|---:|---:|---:|---:|
| Hilfen zur Erziehung | 9,05 %/J | 41,5 | 62,6 | 61,2 | −13,3 / −11,9 | 62,6 |
| ÖPNV und Schülerbeförderung | 7,57 %/J | 28,5 | 40,1 | 37,6 | −6,3 / −3,8 | 40,1 |
| Schulen | 1,07 Mio./J | 25,6 | 30,4 | 30,1 | 0,0 / 0,3 | 30,2 |
| Soziales | 4,06 %/J | 19,0 | 23,1 | 23,1 | −0,6 / −0,6 | 23,1 |
| Kita | 3,59 %/J | 16,4 | 16,1 | 16,1 | 3,5 / 3,5 | 16,1 |
| Verwaltung | 0,11 Mio./J | 13,3 | 15,4 | 15,2 | 0,4 / 0,6 | 15,4 |
| Übrige Jugend | 4,38 %/J | 4,9 | 6,2 | 6,2 | −0,5 / −0,5 | 6,2 |
| Bau, Straßen, Umwelt | 0,00 Mio./J | 3,3 | 5,1 | 4,8 | −1,1 / −0,9 | 5,1 |
| Kultur und freiwillige Leistungen (Übernahme) | Wirkung gegen Blocktrend | 1,9 | 0,8 | −0,4 | 1,5 / 2,7 |  |
| übrige Produkte des Blocks TH 06 | Rest | 1,3 | 3,9 | 3,9 | −2,3 / −2,3 |  |
| Gesundheit | 0,03 Mio./J | 0,4 | 0,6 | 0,6 | −0,1 / −0,1 | 0,6 |
| übrige Produkte des Blocks TH 07 | Rest | 0,0 | 0,2 | 0,2 | −0,2 / −0,2 |  |
| übrige Produkte des Blocks TH 01–05, 08, 09 | Rest | −0,2 | −4,9 | −4,9 | 4,8 / 4,8 |  |
| Ordnung | 0,00 Mio./J | −1,5 | −1,2 | −1,2 | 0,0 / 0,0 | −1,2 |
| Personal (Querschnitt) | B1-a − Netto-Stopp T25 | 82,3 | 94,7 | 89,0 | 3,1 / 8,8 | |

Prüfstein (B0): Blockrest gegen den eigenen Ist-Trend der übrigen Produkte des Blocks, 2032 realistisch:

- TH 01–05, 08, 09: Rest −4,9, eigener Trend der übrigen Produkte −0,2, Unterschied −4,7: −4,6 aus der Gruppe 24111/54711 (Gegenbuchung zu TH 06), −0,2 Ist-Abweichung Block gegen Produkte.
- TH 06: Rest 3,9, eigener Trend der übrigen Produkte 1,3, Unterschied 2,6 (Blocksumme bleibt, Festlegung Koordinator 23.12.).
- TH 07: Rest 0,2, eigener Trend der übrigen Produkte 0,0, Unterschied 0,2.
- Zusammen −2,0: so viel ungünstiger (+) bzw. günstiger (−) ist die Blocksumme als die Summe der eigenen Trends.

Spanne, Vergleich „aus Teilen“ (TH 06 aus eigenen Gruppentrends, 24111 mit Anteil an der Gruppenrate; Festlegung 14:03: Hauptrechnung bleibt Blocksumme): Ergebnis 2032 −26,3 / −13,0, EK −91,4 / −49,5 (realistisch / Best Case, mit KU).

Ungünstige Seite der Spanne (offengelegt, nicht in der Hauptrechnung): steigende Gebühren im Zuschusstrend, 2032 zusammen rund 0,6 Mio. EUR: Ordnung, Zulassungsgebühren (Gegenrechnung je Konto, #453) 0,35; Bau und Umwelt, Bauaufsicht (aus 0,22 über Finanzplanung 2030, #456) 0,25 (Schätzung).

## 3 Wachstum und Überleitung (mit gestufter Kreisumlage)

- Wachstum Zuschussbedarf TH 01–09 je Jahr ab Plan 2027 (236,8), alles in einer Zahl: realistisch 4,36 %, Best Case 3,51 %.
- Dieselbe Prognose in der Zählweise Teil 1.2 (Personal T25, freiwillige Leistungen −25 % und Entgelte zusätzlich zur Rate, ohne pauschale 10 %): realistisch 5,68 %, Best Case 5,26 %.
- Grenze für den Ausgleich 2032 in dieser Zählweise (Start 2028, KU gestuft, ohne pauschale 10 %): 3,98 % je Jahr. Nur Vergleichsrechnung; Teil 1–6 unverändert.

| Überleitung Ergebnis 2032 | realistisch | Best Case |
|---|---:|---:|
| Realszenario B1-a | −104,3 | −104,3 |
| Personal-Stopp (T25) | 14,4 | 20,2 |
| belegte Posten der Kapitel | 5,3 | 10,1 |
| belegte Einmaleffekte (Trend bereinigt) | 19,2 | 19,2 |
| Kultur und freiwillige Leistungen (Übernahme) | 1,5 | 2,7 |
| Investitionsvariante | 0,6 | 1,0 |
| Kreisumlage gestuft (+10 Punkte 2032) | 32,6 | 32,6 |
| Zinsen auf den Kassenkredit (Rest) | 5,4 | 6,5 |
| **Hauptrechnung** | **−25,3** | **−12,0** |

## 4 Vorschlag: Realszenario B1-a nach B0 (ohne Maßnahmen, ohne KU, ohne Kapitelposten; Teil 1–6 unverändert)

- 2032: Ergebnis −83,7, EK −253,1, KK 286,4 (B1-a #389: −104,3).
- Differenz 20,6: Einmaleffekte 19,2 (TH 01–05, 08, 09 11,9, TH 06 5,0, TH 07 2,3), Zinsen 1,4; Startpunkt und Methode 0, weil B1-a schon Plan 2027 + Blocktrend rechnet.

- Abgleich: Blocktrend ohne Posten + Personal ohne Netto-Stopp = Realszenario 2032 (Rest 0,00).
- Substanzerhalt (Bau, Schulen) steckt nur im Blocktrend und zählt einmal. Den Mehrbedarf nach Straßenzustand (V-02) enthält kein Pfad.
- Kreisumlage gestuft +4/+7/+10 ab 2028; Zins 3 % auf den ganzen Kassenkredit; Investitionsvariante wie Abschlussrechnung.

## Bekannte Basisabweichungen (Korrektur mit dem gesammelten Basisstand)

- UVG 34111: Modell ersetzt nur den Rückgriff (Plan 2,3 → Ist 0,92); Wertberichtigung und Abführung ans Land sinken mit. Realszenario rund 0,8 Mio. EUR je Jahr zu ungünstig (2032 rund 1). Befund T48 (PR #420), Korrektur nach P-Bestätigung; dann nicht zusätzlich über den Kapitelpfad Jugend zählen.
