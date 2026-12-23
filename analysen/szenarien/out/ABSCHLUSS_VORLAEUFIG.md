# Abschlussrechnung – VORLÄUFIG (nur Logik, Werte noch nicht abgenommen)

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss.py`, Auftrag 22.12.2026. Mio. EUR des jeweiligen Jahres. [M] Modell; Eingänge: Teil D `grundlage/daten/wirkung.json` (T33, vorläufig), Personal T25 (Netto-Stopp ab 04/2027), Investitionen T19 S4d, Realszenario B1-a (T19). Ein Lauf erneuert alles.

## Fall realistisch (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 1,8 | 3,7 | 5,8 | 8,0 | 10,3 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,2 | 0,7 | 1,5 | 2,7 | 4,2 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −47,1 | −52,9 | −40,2 | −45,8 | −42,2 |
| Eigenkapital 31.12. | 42,6 | −10,3 | −50,5 | −96,2 | −138,4 |
| Kassenkredit 31.12. | 13,6 | 54,7 | 90,9 | 132,7 | 170,9 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 170,9 (2032), Ende 2032 170,9. Noch fehlend 2032: 42,2, das sind 12,9 weitere Hebesatzpunkte.

## Fall realistisch ohne Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 1,8 | 3,7 | 5,8 | 8,0 | 10,3 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,0 | 0,2 | 0,5 | 1,0 | 1,7 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −57,5 | −64,0 | −62,3 | −69,4 | −77,3 |
| Eigenkapital 31.12. | 32,2 | −31,8 | −94,1 | −163,5 | −240,8 |
| Kassenkredit 31.12. | 24,0 | 76,2 | 134,5 | 199,9 | 273,2 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 273,2 (2032), Ende 2032 273,2. Noch fehlend 2032: 77,3, das sind 23,7 weitere Hebesatzpunkte.

## Fall best (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 3,2 | 6,5 | 10,0 | 13,6 | 17,5 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,1 | 0,4 | 0,9 | 1,8 | 2,9 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −54,1 | −57,4 | −53,2 | −57,7 | −62,7 |
| Eigenkapital 31.12. | 35,6 | −21,8 | −75,1 | −132,8 | −195,5 |
| Kassenkredit 31.12. | 20,5 | 65,9 | 115,0 | 168,5 | 227,1 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 227,1 (2032), Ende 2032 227,1. Noch fehlend 2032: 62,7, das sind 19,2 weitere Hebesatzpunkte.

## Fall best mit Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 3,2 | 6,5 | 10,0 | 13,6 | 17,5 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,2 | 0,9 | 1,9 | 3,4 | 5,4 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −43,7 | −46,3 | −31,1 | −34,1 | −27,6 |
| Eigenkapital 31.12. | 46,0 | −0,3 | −31,4 | −65,5 | −93,1 |
| Kassenkredit 31.12. | 10,1 | 44,5 | 71,4 | 101,3 | 124,7 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 124,7 (2032), Ende 2032 124,7. Noch fehlend 2032: 27,6, das sind 8,5 weitere Hebesatzpunkte.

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
