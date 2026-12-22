# Abschlussrechnung – VORLÄUFIG (nur Logik, Werte noch nicht abgenommen)

Erzeugt von `analysen/szenarien/erzeuge_t19_abschluss.py`, Auftrag 22.12.2026. Mio. EUR des jeweiligen Jahres. [M] Modell; Eingänge: Teil D `grundlage/daten/wirkung.json` (T33, vorläufig), Personal T25 (Netto-Stopp ab 04/2027), Investitionen T19 S4d, Realszenario B1-a (T19). Ein Lauf erneuert alles.

## Fall realistisch (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 3,8 | 5,8 | 8,0 | 10,2 | 12,7 |
| Personal (T25) | 2,9 | 5,8 | 8,6 | 11,5 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,3 | 0,9 | 1,8 | 3,1 | 4,8 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −43,0 | −48,1 | −35,8 | −42,1 | −39,3 |
| Eigenkapital 31.12. | 46,7 | −1,4 | −37,2 | −79,3 | −118,5 |
| Kassenkredit 31.12. | 9,5 | 45,8 | 77,6 | 115,7 | 151,0 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 151,0 (2032), Ende 2032 151,0. Noch fehlend 2032: 39,3, das sind 12,0 weitere Hebesatzpunkte.

## Fall realistisch ohne Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 3,8 | 5,8 | 8,0 | 10,2 | 12,7 |
| Personal (T25) | 2,9 | 5,8 | 8,6 | 11,5 | 14,4 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,0 | 0,2 | 0,6 | 0,6 | 0,6 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,1 | 0,4 | 0,8 | 1,5 | 2,3 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −53,4 | −59,2 | −57,9 | −65,7 | −74,4 |
| Eigenkapital 31.12. | 36,3 | −22,9 | −80,8 | −146,5 | −220,9 |
| Kassenkredit 31.12. | 19,9 | 67,3 | 121,3 | 182,9 | 253,4 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 253,4 (2032), Ende 2032 253,4. Noch fehlend 2032: 74,4, das sind 22,8 weitere Hebesatzpunkte.

## Fall best (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 7,3 | 10,8 | 14,4 | 18,2 | 22,2 |
| Personal (T25) | 4,0 | 8,1 | 12,1 | 16,2 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| Zinseffekt Kassenkredit | 0,2 | 0,7 | 1,4 | 2,4 | 3,7 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −48,4 | −51,2 | −47,0 | −51,7 | −57,2 |
| Eigenkapital 31.12. | 41,3 | −9,9 | −56,9 | −108,6 | −165,8 |
| Kassenkredit 31.12. | 14,8 | 54,0 | 96,9 | 144,4 | 197,4 |

Kreisumlage-Punkte: 2028: 0, 2029: 0, 2030: 0, 2031: 0, 2032: 0. Kassenkredit: Höchststand 197,4 (2032), Ende 2032 197,4. Noch fehlend 2032: 57,2, das sind 17,5 weitere Hebesatzpunkte.

## Fall best mit Kreisumlage (vorläufig)

| | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|
| Lücke im Realszenario (Fehlbetrag B1-a) | 60,2 | 71,4 | 76,0 | 89,5 | 104,3 |
| Maßnahmen Teil D (ohne Personal) | 7,3 | 10,8 | 14,4 | 18,2 | 22,2 |
| Personal (T25) | 4,0 | 8,1 | 12,1 | 16,2 | 20,2 |
| Investitionen über Bundesmittel hinaus (S4d) | 0,3 | 0,7 | 1,1 | 1,1 | 1,0 |
| Kreisumlage | 10,2 | 10,6 | 21,2 | 22,0 | 32,6 |
| Zinseffekt Kassenkredit | 0,3 | 1,1 | 2,4 | 4,0 | 6,2 |
| Ergebnis mit allen Maßnahmen (− = fehlt noch) | −38,0 | −40,1 | −24,9 | −28,1 | −22,0 |
| Eigenkapital 31.12. | 51,7 | 11,6 | −13,3 | −41,4 | −63,4 |
| Kassenkredit 31.12. | 4,4 | 32,5 | 53,3 | 77,2 | 95,0 |

Kreisumlage-Punkte: 2028: 4, 2029: 4, 2030: 7, 2031: 7, 2032: 10. Kassenkredit: Höchststand 95,0 (2032), Ende 2032 95,0. Noch fehlend 2032: 22,0, das sind 6,8 weitere Hebesatzpunkte.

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
- Personal T25: realistisch 14,4, Best Case 20,2 im Jahr 2032, bis Jahreswerte vorliegen gleichmäßig ab 2028 [A].
- Kreisumlage realistisch gestuft +4/+7/+10 Punkte ab 2028, Best Case ohne Erhöhung, zum Vergleich auch gestuft; höchstens 10 Punkte.
- Zins 3 % auf den ganzen Kassenkredit; Kassenkredit und Eigenkapital wie T19 (Plan-Finanzmittelbestand, Bundesmittel kassenwirksam).
