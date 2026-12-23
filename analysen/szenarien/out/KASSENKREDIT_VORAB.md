# Vorabrechnung: Kassenkredite nach Szenario (Nebenziel „Kassenkredite vermeiden“)

Stand 22.12.2026, Auftrag Auftraggeber 22.12.2026. Mio. EUR, Kassenkredit zum Jahresende. [M] Modell T19 (Realszenario mit Landeszuweisungen nach Trend und Bundesmitteln). Erzeugt von `erzeuge_t19_kassenkredit.py`.

## 1 Kassenkredit je Fall [M]

| Fall | 2028 | 2029 | 2030 | 2031 | 2032 | Höchststand (Jahr) | Zins 2028–2032 | Ergebnis 2032 | Abbau nach 2032 |
|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| Plan HH 2027 | 7,2 | 40,4 | 85,1 | 133,1 | 184,4 | 184,4 (2032) | 0,0 | −54,6 | kein Abbau, wächst weiter |
| Realszenario ohne Maßnahmen | 26,8 | 86,4 | 158,7 | 244,4 | 344,9 | 344,9 (2032) | 20,4 | −104,3 | kein Abbau, wächst weiter |
| Paket 1 „Dämpfen“ | 17,1 | 63,2 | 117,7 | 181,1 | 254,5 | 254,5 (2032) | 15,0 | −77,1 | kein Abbau, wächst weiter |
| Paket 2 „Konsequent“ | 8,8 | 45,7 | 90,0 | 141,9 | 202,5 | 202,5 (2032) | 11,5 | −64,3 | kein Abbau, wächst weiter |
| Paket 3 „Inflationsdeckel“ | 13,2 | 45,4 | 75,1 | 101,6 | 124,7 | 124,7 (2032) | 8,8 | −26,9 | kein Abbau, wächst weiter |
| realistisch (Bündel 1.2, Personal T25), Start 2028 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 (2028) | 0,0 | 23,0 | kein Kassenkredit |
| realistisch (Bündel 1.2, Personal T25), Start 2029 | 26,7 | 48,1 | 65,6 | 69,6 | 68,9 | 69,6 (2031) | 7,2 | −3,3 | kein Abbau, wächst weiter |
| realistisch (Bündel 1.2, Personal T25), Start 2030 | 26,7 | 86,1 | 116,4 | 144,7 | 159,9 | 159,9 (2032) | 13,4 | −19,2 | kein Abbau, wächst weiter |
| Best Case B mit Personal T25 (Deckel 2 %, ohne Kreisumlage) | 0,0 | 3,2 | 2,5 | 0,0 | 0,0 | 3,2 (2029) | 0,2 | 15,2 | kein Kassenkredit |

## 2 Was „vermeiden“ verlangt (Start 2028, Maßnahmen des Best Case B) [M]

| Kreisumlage | höchstes Wachstum des Zuschussbedarfs danach | Ergebnis 2032 | Hauptziel Ausgleich 2032 |
|---|---:|---:|---|
| ohne Kreisumlage | 0,7 % | 24,3 | erreicht |
| Kreisumlage gestuft (+4/+7/+10) | 3,8 % | 19,5 | erreicht |
| Kreisumlage +10 ab 2028 | 6,1 % | −11,5 | verfehlt (Kassenkredit beginnt nach 2032) |

## Annahmen

- Realistisch = Bündel aus Teil 1.2: Maßnahmen des Best Case B (Stellen bis 2032 auf Stand 2022 über Abgänge, Regenschirm −10 %, freiwillige Leistungen −25 %, Entgelte nach Zieldeckung), danach Zuschussbedarf höchstens +3,5 % je Jahr, Kreisumlage +4/+7/+10 Punkte ab Start; Investitionsvariante realistisch (T19 S4d). Best Case B: Deckel 2 %, ohne Kreisumlage, Investitionsvariante Best Case.
- Abweichung zu C-11, S4d und S6a (Best Case B 2032 +3,2 bzw. +4,4, Bündel 1.2 Start 2028 +17,6/+18,1): Dort zählt Personal als „Stellen wie 2022“; hier gilt der T25-Pfad (Netto-Stopp, 2032 14,4 bzw. 20,2), der mehr bringt. Die Bündelzeilen tragen deshalb den Zusatz „Personal T25“.
- Pakete 1–3 wie T19 S6, ohne Kreisumlage. Zins 3 % auf den ganzen Kassenkredit (Jahresmittel), wie im Realszenario.
- Auch der Plan braucht ab 2028 Kassenkredite (Finanzmittelbestand HH2027_T1 S. 122), unter anderem für die Tilgung der Investitionskredite; „vermeiden“ heißt deshalb besser als der Plan.
- Abbau nach 2032: Überschuss 2032 bleibt gleich, ohne weitere Zinsersparnis [A]. Plan: Zinsen für Kassenkredite sind nicht veranschlagt (0,0).
