# Abschlussrechnung Teil D nach Regel B0 – VORLÄUFIG

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss_d.py`. Mio. EUR des jeweiligen Jahres. [M] Modell T19, Realszenario B1-a. Kapitelprodukte in wirkung.json: 116. Hauptrechnung = Blocksumme (Niveau Plan 2027 + 5 Jahre Blocktrend) − belegte Posten − belegte Einmaleffekte (nach Plan-2027-Anteil im Block); keine Untergrenze. Die Lücke bleibt offen; keine unbelegten Maßnahmen.

## 0 Stufen 2032 (Ergebnis / EK / KK höchstens)

| Stufe | realistisch ohne KU | realistisch KU gestuft | Best Case ohne KU | Best Case KU gestuft |
|---|---:|---:|---:|---:|
| 1 nur belegte Posten | −80,7 / −248,9 / 281,4 | −45,5 / −146,6 / 179,0 | −67,3 / −207,0 / 238,6 | −32,2 / −104,7 / 136,3 |
| 2 Hauptrechnung: zusätzlich belegte Einmaleffekte | −58,7 / −186,5 / 219,0 | −23,6 / −84,2 / 116,7 | −45,4 / −144,6 / 176,2 | −10,3 / −42,3 / 73,9 |

Einmaleffekte senken (oder erhöhen) den Trend des Teilhaushalts genau um ihren Betrag (Vorgabe 23.12.); Beleg je Effekt, P bestätigt.

## 1 Ergebnis, Eigenkapital und Kassenkredit (Stufe 2)

| Fall | Größe | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---|---:|---:|---:|---:|---:|
| realistisch, ohne KU | Ergebnis | −54,0 | −57,0 | −51,6 | −54,8 | −58,7 |
| realistisch, ohne KU | Eigenkapital 31.12. | 35,7 | −21,3 | −73,0 | −127,8 | −186,5 |
| realistisch, ohne KU | Kassenkredit 31.12. | 20,5 | 65,7 | 113,4 | 164,2 | 219,0 |
| realistisch, KU gestuft | Ergebnis | −43,6 | −45,9 | −29,5 | −31,2 | −23,6 |
| realistisch, KU gestuft | Eigenkapital 31.12. | 46,1 | 0,2 | −29,4 | −60,6 | −84,2 |
| realistisch, KU gestuft | Kassenkredit 31.12. | 10,2 | 44,2 | 69,8 | 97,0 | 116,7 |
| Best Case, ohne KU | Ergebnis | −50,9 | −50,8 | −43,1 | −44,0 | −45,4 |
| Best Case, ohne KU | Eigenkapital 31.12. | 38,8 | −12,0 | −55,2 | −99,2 | −144,6 |
| Best Case, ohne KU | Kassenkredit 31.12. | 17,3 | 56,2 | 95,1 | 135,0 | 176,2 |
| Best Case, KU gestuft | Ergebnis | −40,5 | −39,7 | −21,0 | −20,4 | −10,3 |
| Best Case, KU gestuft | Eigenkapital 31.12. | 49,2 | 9,5 | −11,6 | −32,0 | −42,3 |
| Best Case, KU gestuft | Kassenkredit 31.12. | 7,0 | 34,7 | 51,5 | 67,8 | 73,9 |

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
| Verwaltung | 0,11 Mio./J | 13,3 | 15,4 | 15,2 | 0,4 / 0,6 | 14,5 |
| Übrige Jugend | 4,38 %/J | 4,9 | 6,2 | 6,2 | −0,5 / −0,5 | 6,2 |
| Bau, Straßen, Umwelt | 0,00 Mio./J | 3,3 | 4,7 | 4,5 | −0,8 / −0,5 | 6,4 |
| Kultur und freiwillige Leistungen (Übernahme) | Wirkung gegen Blocktrend | 1,9 | 0,8 | −0,5 | 1,5 / 2,8 |  |
| übrige Produkte des Blocks TH 06 | Rest | 1,3 | 3,9 | 3,9 | −2,3 / −2,3 |  |
| Gesundheit | 0,03 Mio./J | 0,4 | 0,6 | 0,6 | −0,1 / −0,1 | 0,6 |
| übrige Produkte des Blocks TH 07 | Rest | 0,0 | 0,2 | 0,2 | −0,2 / −0,2 |  |
| übrige Produkte des Blocks TH 01–05, 08, 09 | Rest | −0,2 | −4,9 | −4,9 | 4,7 / 4,7 |  |
| Ordnung | 0,00 Mio./J | −1,5 | −1,2 | −1,2 | 0,0 / 0,0 | −1,2 |
| Personal (Querschnitt) | B1-a − Netto-Stopp T25 | 82,3 | 94,7 | 89,0 | 3,1 / 8,8 | |

Prüfstein (B0): Blockrest gegen den eigenen Ist-Trend der übrigen Produkte des Blocks, 2032 realistisch:

- TH 01–05, 08, 09: Rest −4,9, eigener Trend der übrigen Produkte −0,2, Unterschied −4,7.
- TH 06: Rest 3,9, eigener Trend der übrigen Produkte 1,3, Unterschied 2,6 (Blocksumme bleibt, Festlegung Koordinator 23.12.).
- TH 07: Rest 0,2, eigener Trend der übrigen Produkte 0,0, Unterschied 0,2.
- Zusammen −1,9: so viel ungünstiger (+) bzw. günstiger (−) ist die Blocksumme als die Summe der eigenen Trends.

Ungünstige Seite der Spanne (offengelegt, nicht in der Hauptrechnung): steigende Gebühren im Zuschusstrend, 2032 zusammen rund 0,6 Mio. EUR: Ordnung, Zulassungsgebühren (Gegenrechnung je Konto, #453) 0,35; Bau und Umwelt, Bauaufsicht (aus 0,22 über Finanzplanung 2030, #456) 0,25 (Schätzung).

- Abgleich: Blocktrend ohne Posten + Personal ohne Netto-Stopp = Realszenario 2032 (Rest 0,00).
- Substanzerhalt (Bau, Schulen) steckt nur im Blocktrend und zählt einmal. Den Mehrbedarf nach Straßenzustand (V-02) enthält kein Pfad.
- Kreisumlage gestuft +4/+7/+10 ab 2028; Zins 3 % auf den ganzen Kassenkredit; Investitionsvariante wie Abschlussrechnung.

## Bekannte Basisabweichungen (Korrektur mit dem gesammelten Basisstand)

- UVG 34111: Modell ersetzt nur den Rückgriff (Plan 2,3 → Ist 0,92); Wertberichtigung und Abführung ans Land sinken mit. Realszenario rund 0,8 Mio. EUR je Jahr zu ungünstig (2032 rund 1). Befund T48 (PR #420), Korrektur nach P-Bestätigung; dann nicht zusätzlich über den Kapitelpfad Jugend zählen.
