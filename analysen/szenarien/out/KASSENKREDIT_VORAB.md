# Vorabrechnung: Kassenkredite nach Szenario (Nebenziel „Kassenkredite vermeiden“)

Stand 22.12.2026, Auftrag Auftraggeber 22.12.2026. Mio. EUR, Kassenkredit zum Jahresende. [M] Modell T19 (Realszenario mit Landeszuweisungen nach Trend und Bundesmitteln). Erzeugt von `erzeuge_t19_kassenkredit.py`.

## 1 Kassenkredit je Fall [M]

| Fall | 2028 | 2029 | 2030 | 2031 | 2032 | Höchststand (Jahr) | Zins 2028–2032 | Ergebnis 2032 | Abbau nach 2032 |
|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| Plan HH 2027 | 7,2 | 40,4 | 85,1 | 133,1 | 184,4 | 184,4 (2032) | 0,0 | −54,6 | kein Abbau, wächst weiter |
| Realszenario ohne Maßnahmen | 26,8 | 86,4 | 158,7 | 244,4 | 344,9 | 344,9 (2032) | 20,4 | −104,3 | kein Abbau, wächst weiter |
| Paket 1 „Dämpfen“ | 17,1 | 63,2 | 117,7 | 181,1 | 254,4 | 254,4 (2032) | 15,0 | −77,1 | kein Abbau, wächst weiter |
| Paket 2 „Konsequent“ | 8,8 | 45,7 | 90,0 | 141,9 | 202,5 | 202,5 (2032) | 11,5 | −64,3 | kein Abbau, wächst weiter |
| Paket 3 „Inflationsdeckel“ | 13,2 | 45,4 | 75,1 | 101,6 | 124,7 | 124,7 (2032) | 8,8 | −26,9 | kein Abbau, wächst weiter |
| realistisch (Bündel 1.2), Start 2028 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 (2028) | 0,0 | 18,1 | kein Kassenkredit |
| realistisch (Bündel 1.2), Start 2029 | 26,7 | 47,4 | 64,8 | 70,3 | 72,9 | 72,9 (2032) | 7,3 | −6,3 | kein Abbau, wächst weiter |
| realistisch (Bündel 1.2), Start 2030 | 26,7 | 86,2 | 115,9 | 144,0 | 160,5 | 160,5 (2032) | 13,4 | −20,3 | kein Abbau, wächst weiter |
| Best Case B (Deckel 2 %, ohne Kreisumlage) | 0,0 | 7,4 | 12,8 | 11,6 | 3,6 | 12,8 (2030) | 1,0 | 4,3 | rund 1 Jahr(e) mit dem Überschuss 2032 |

## 2 Was „vermeiden“ verlangt (Start 2028, Maßnahmen des Best Case B) [M]

| Kreisumlage | höchstes Wachstum des Zuschussbedarfs danach | Ergebnis 2032 |
|---|---:|---:|
| ohne Kreisumlage | 0,8 % | 18,1 |
| Kreisumlage gestuft (+4/+7/+10) | 3,9 % | 13,2 |
| Kreisumlage +10 ab 2028 | 5,8 % | −13,0 |

## Annahmen

- Realistisch = Bündel aus Teil 1.2: Maßnahmen des Best Case B (Stellen bis 2032 auf Stand 2022 über Abgänge, Regenschirm −10 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung), danach Zuschussbedarf höchstens +3,5 % je Jahr, Kreisumlage +4/+7/+10 Punkte ab Start; Investitionsvariante realistisch (T19 S4d). Best Case B: Deckel 2 %, ohne Kreisumlage, Investitionsvariante Best Case.
- Pakete 1–3 wie T19 S6, ohne Kreisumlage. Zins 3 % auf den ganzen Kassenkredit (Jahresmittel), wie im Realszenario.
- Auch der Plan braucht ab 2028 Kassenkredite (Finanzmittelbestand HH2027_T1 S. 122), unter anderem für die Tilgung der Investitionskredite; „vermeiden“ heißt deshalb besser als der Plan.
- Abbau nach 2032: Überschuss 2032 bleibt gleich, ohne weitere Zinsersparnis [A]. Plan: Zinsen für Kassenkredite sind nicht veranschlagt (0,0).
