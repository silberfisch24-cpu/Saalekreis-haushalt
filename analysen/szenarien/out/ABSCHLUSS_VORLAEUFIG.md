# Abschlussrechnung – VORLÄUFIG (nur Logik, Werte noch nicht abgenommen)

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss.py`, Auftrag 22.12.2026. Mio. EUR des jeweiligen Jahres. [M] Modell; Eingänge: Teil D `grundlage/daten/wirkung.json` (T33, vorläufig), Personal T25 (Netto-Stopp ab 04/2027), Investitionen T19 S4d, Realszenario B1-a (T19). Ein Lauf erneuert alles.

## Fall realistisch (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 3,8 | 5,8 | 8,0 | 10,2 | 12,7 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,2 | 0,8 | 1,6 | 2,9 | 4,5 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −45,0 | −50,7 | −37,8 | −43,2 | −39,5 |
| Eigenkapital 31.12. | 44,7 | −6,0 | −43,8 | −87,0 | −126,5 |
| Kassenkredit 31.12. | 11,5 | 50,4 | 84,2 | 123,5 | 159,0 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 159,0 (2032), Ende 2032 159,0. Noch fehlend 2032: 39,5, das sind 12,1 weitere Hebesatzpunkte.

## Fall realistisch ohne Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 3,8 | 5,8 | 8,0 | 10,2 | 12,7 |
| Personal (T25) | 0,9 | 3,3 | 6,8 | 10,6 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,1 | 0,3 | 0,7 | 1,2 | 2,0 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −55,4 | −61,8 | −60,0 | −66,9 | −74,6 |
| Eigenkapital 31.12. | 34,3 | −27,4 | −87,4 | −154,3 | −228,9 |
| Kassenkredit 31.12. | 21,9 | 71,8 | 127,8 | 190,7 | 261,4 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 261,4 (2032), Ende 2032 261,4. Noch fehlend 2032: 74,6, das sind 22,9 weitere Hebesatzpunkte.

## Fall best (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 7,3 | 10,8 | 14,4 | 18,2 | 22,2 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,2 | 0,6 | 1,3 | 2,2 | 3,5 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −49,9 | −53,0 | −48,5 | −52,7 | −57,4 |
| Eigenkapital 31.12. | 39,8 | −13,2 | −61,7 | −114,4 | −171,7 |
| Kassenkredit 31.12. | 16,4 | 57,3 | 101,7 | 150,1 | 203,3 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 203,3 (2032), Ende 2032 203,3. Noch fehlend 2032: 57,4, das sind 17,6 weitere Hebesatzpunkte.

## Fall best mit Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 7,3 | 10,8 | 14,4 | 18,2 | 22,2 |
| Personal (T25) | 2,5 | 6,4 | 10,8 | 15,4 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,3 | 1,1 | 2,2 | 3,9 | 6,0 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −39,5 | −41,9 | −26,4 | −29,1 | −22,2 |
| Eigenkapital 31.12. | 50,2 | 8,3 | −18,1 | −47,1 | −69,4 |
| Kassenkredit 31.12. | 6,0 | 35,8 | 58,0 | 82,9 | 101,0 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 101,0 (2032), Ende 2032 101,0. Noch fehlend 2032: 22,2, das sind 6,8 weitere Hebesatzpunkte.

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
