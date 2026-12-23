# Mansfeld-Südharz: Haushalt 2026

Regeln, Schema und Abfragen: [../README.md](../README.md). Hier steht nur, was für diesen Kreis besonders ist. Stand der Prüfung: `PRUEFBERICHT.md`.

## Fassungen
| Fassung | Beschluss | Rolle |
|---|---|---|
| Beschluss | 10.12.2025 | Kreisumlage 35 %, am 15.01.2026 beanstandet. Keine Planwerte. |
| Planband | – | Teil I, Stand 14.01.2026. Druckt die **Kreisumlage mit 0**. Reine Rechenbasis, nicht zitieren. |
| **Neufassung** | 11.02.2026, Beitritt 15.04.2026 | **Gilt.** Kreisumlage 40 %, genehmigt mit Auflagen am 18.03.2026. |
| Nachtrag1 | 29.07.2026 | Genehmigt am 01.09.2026, nur Satzungswerte. Kein Vergleichswert. |

Die Neufassung ist nicht als Planband veröffentlicht. Sie entsteht aus dem Planband und neun Änderungen (`aenderung`), belegt im Vorbericht vom 25.03.2026, und stimmt mit § 1 der bekannt gemachten Satzung überein.

## Eigenheiten
- **Finanzplanung 2027–2029** enthält keine Kreisumlage und ist auch deshalb nicht verwendbar.
- **Teilhaushalte** kennt der Plan nicht. `th_nr` ist der Produktbereich, ohne Planwerte. `baue_db.py` kann Produkte daher nicht gegen den Gesamtplan prüfen; das macht `erfassen.py` (Ergebnis in `pruefung`).
- **Jugendhilfe:** Das Personal des Sozialen Dienstes steht in Produkt 363002, nicht bei den Hilfen. Mit dem Saalekreis nur Zeile 22 ohne Zeile 10 vergleichen. Produkt 363401 fasst §§ 35a, 41 und 42 SGB VIII zusammen und ist nur gegen die Summe 36341 bis 36343 vergleichbar (Ausnahme von P).
- **SGB II:** gemeinsame Einrichtung mit eigenem Kreispersonal; der Saalekreis ist Optionskommune.
- **Asyl:** Unterkünfte stehen in 315501, im Saalekreis in den Leistungsprodukten.
- **Landesmittel zum SGB II** (Konten 405200 und 405300, zusammen 4.980.000 EUR) stehen wie im Saalekreis nur in 611101.
- **Ergänzungszuweisungen** §§ 9–11 FAG stehen wie im Saalekreis zentral in Produkt 611101 (Konto 411100), nicht bei den Aufgaben: Jugendhilfe 6.595.800 EUR, Schülerbeförderung 1.698.100 EUR, Kreisstraßen 1.712.600 EUR (Teil I S. 757).
- **Ergebnis 2024** ist im Vorbericht zweimal verschieden gedruckt: −54.934.023 EUR (S. 74) und −45.579.950 EUR (S. 69).
- **Nullen:** Zeilen, die in allen Jahren 0 drucken, sind weggelassen, Summen und Salden nicht.
- **Stellen:** Gleiche Zeilen eines Produkts (Funktion und Bewertung) sind addiert; die Zahl der Zeilen steht in `hinweis`.
- **Lücken** stehen in der Tabelle `luecke`, vor allem Nachtragsplan und Fallzahlen.
