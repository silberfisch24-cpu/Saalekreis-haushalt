# Abschlussrechnung – VORLÄUFIG (nur Logik, Werte noch nicht abgenommen)

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss.py`, Auftrag 22.12.2026. Mio. EUR des jeweiligen Jahres. [M] Modell; Eingänge: Teil D `grundlage/daten/wirkung.json` (T33, vorläufig), Personal T25 (Netto-Stopp ab 04/2027), Investitionen T19 S4d, Realszenario B1-a (T19). Ein Lauf erneuert alles.

## Fall realistisch (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 1,3 | 2,8 | 4,5 | 6,2 | 8,2 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,2 | 0,6 | 1,4 | 2,5 | 4,1 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −47,5 | −53,8 | −41,6 | −47,6 | −44,5 |
| Eigenkapital 31.12. | 42,2 | −11,6 | −53,2 | −100,7 | −145,2 |
| Kassenkredit 31.12. | 14,0 | 56,0 | 93,6 | 137,2 | 177,7 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 177,7 (2032), Ende 2032 177,7. Noch fehlend 2032: 44,5, das sind 13,6 weitere Hebesatzpunkte.

## Fall realistisch ohne Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 1,3 | 2,8 | 4,5 | 6,2 | 8,2 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,0 | 0,2 | 0,4 | 0,9 | 1,5 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −57,9 | −64,9 | −63,7 | −71,2 | −79,6 |
| Eigenkapital 31.12. | 31,8 | −33,1 | −96,8 | −168,0 | −247,6 |
| Kassenkredit 31.12. | 24,4 | 77,5 | 137,2 | 204,4 | 280,1 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 280,1 (2032), Ende 2032 280,1. Noch fehlend 2032: 79,6, das sind 24,4 weitere Hebesatzpunkte.

## Fall best (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 2,5 | 5,1 | 7,9 | 10,9 | 14,2 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,1 | 0,4 | 0,9 | 1,6 | 2,6 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −54,8 | −58,9 | −55,4 | −60,5 | −66,3 |
| Eigenkapital 31.12. | 34,9 | −24,0 | −79,4 | −139,9 | −206,2 |
| Kassenkredit 31.12. | 21,3 | 68,1 | 119,3 | 175,7 | 237,8 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 237,8 (2032), Ende 2032 237,8. Noch fehlend 2032: 66,3, das sind 20,3 weitere Hebesatzpunkte.

## Fall best mit Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 2,5 | 5,1 | 7,9 | 10,9 | 14,2 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,2 | 0,8 | 1,8 | 3,2 | 5,1 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −44,4 | −47,8 | −33,3 | −36,9 | −31,1 |
| Eigenkapital 31.12. | 45,3 | −2,5 | −35,8 | −72,7 | −103,8 |
| Kassenkredit 31.12. | 10,9 | 46,6 | 75,7 | 108,5 | 135,4 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 135,4 (2032), Ende 2032 135,4. Noch fehlend 2032: 31,1, das sind 9,5 weitere Hebesatzpunkte.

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
