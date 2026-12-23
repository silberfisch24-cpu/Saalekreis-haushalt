# Abschlussrechnung – VORLÄUFIG (nur Logik, Werte noch nicht abgenommen)


> **Überholt, Zahlen nicht verwenden.** Maßgeblich ist die Hauptrechnung Abschluss D nach DOKUPRAXIS B0 (Kapitelpfade).

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss.py`, Auftrag 22.12.2026. Mio. EUR des jeweiligen Jahres. [M] Modell; Eingänge: Teil D `grundlage/daten/wirkung.json` (T33, vorläufig), Personal T25 (Netto-Stopp ab 04/2027), Investitionen T19 S4d, Realszenario B1-a (T19). Ein Lauf erneuert alles.

## Fall realistisch (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 0,3 | 0,7 | 1,0 | 1,2 | 1,5 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,2 | 0,6 | 1,3 | 2,3 | 3,6 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −48,5 | −56,0 | −45,2 | −52,9 | −51,6 |
| Eigenkapital 31.12. | 41,2 | −14,9 | −60,1 | −112,9 | −164,6 |
| Kassenkredit 31.12. | 15,1 | 59,3 | 100,5 | 149,4 | 197,0 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 197,0 (2032), Ende 2032 197,0. Noch fehlend 2032: 51,6, das sind 15,8 weitere Hebesatzpunkte.

## Fall realistisch ohne Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 0,3 | 0,7 | 1,0 | 1,2 | 1,5 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,0 | 0,1 | 0,3 | 0,6 | 1,1 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −58,9 | −67,1 | −67,3 | −76,5 | −86,8 |
| Eigenkapital 31.12. | 30,8 | −36,3 | −103,7 | −180,2 | −266,9 |
| Kassenkredit 31.12. | 25,4 | 80,7 | 144,1 | 216,6 | 299,4 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 299,4 (2032), Ende 2032 299,4. Noch fehlend 2032: 86,8, das sind 26,6 weitere Hebesatzpunkte.

## Fall best (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 0,7 | 1,3 | 1,9 | 2,4 | 2,9 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,1 | 0,2 | 0,6 | 1,1 | 1,8 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −56,7 | −62,8 | −61,7 | −69,6 | −78,4 |
| Eigenkapital 31.12. | 33,0 | −29,7 | −91,4 | −161,0 | −239,5 |
| Kassenkredit 31.12. | 23,1 | 73,9 | 131,4 | 196,8 | 271,0 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 271,0 (2032), Ende 2032 271,0. Noch fehlend 2032: 78,4, das sind 24,0 weitere Hebesatzpunkte.

## Fall best mit Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 0,7 | 1,3 | 1,9 | 2,4 | 2,9 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,2 | 0,7 | 1,6 | 2,7 | 4,3 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −46,3 | −51,7 | −39,6 | −46,0 | −43,3 |
| Eigenkapital 31.12. | 43,4 | −8,3 | −47,8 | −93,8 | −137,1 |
| Kassenkredit 31.12. | 12,7 | 52,4 | 87,8 | 129,6 | 168,7 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 168,7 (2032), Ende 2032 168,7. Noch fehlend 2032: 43,3, das sind 13,3 weitere Hebesatzpunkte.

## Bereinigung Personal in der Kultur-Kürzung (Best Case)

| Produkt | Personalanteil Ist 2025 | Abzug 2032 |
|---|---:|---:|
| 25211 | 68,8 % | 0,188 |
| 25212 | 29,9 % | 0,138 |
| 25213 | 45,7 % | 0,047 |
| 28121 | 20,6 % | 0,057 |
| 57111 | 46,5 % | 0,055 |
| 57511 | 64,4 % | 0,050 |

## Annahmen (vorläufig)

- Teil D: `gesamt` aus wirkung.json (vorläufig, rechnerische Obergrenze nach den vorhandenen Regeln); Kultur und Hilfen zur Erziehung einmal als Übernahme, nicht erneut gerechnet. Hilfen zur Erziehung ohne Personalabzug (Fallsteuerung vom Stopp ausgenommen).
- Personal T25: Jahrespfad Netto-Stopp ab 04/2027 (realistisch 14,4, Best Case 20,2 im Jahr 2032; Summe 2028–2032 35,9 bzw. 55,2).
- Kreisumlage realistisch gestuft +4/+7/+10 Punkte ab 2028, Best Case ohne Erhöhung, zum Vergleich auch gestuft; höchstens 10 Punkte.
- Zins 3 % auf den ganzen Kassenkredit; Kassenkredit und Eigenkapital wie T19 (Plan-Finanzmittelbestand, Bundesmittel kassenwirksam).
