# T41 – Vergleichsdaten Stadt Halle (Saale) 2026: Status

**Stand 23.12.2026:** Datenbank aufgebaut, Summenprüfung ohne offene Abweichung, PR an P gestellt. Baut auf dem Schema aus PR #398 (T38) auf.

- Ort: `analysen/vergleichskreise/hal/`. `erfassen.py` liest die PDFs, `einstufung.csv` enthält je Produkt kommunale Ebene, Gegenstück im Saalekreis und Begründung.
- Geltende Fassung: Neufassung, Stadtrat 25.03.2026, genehmigt mit Auflagen (Verfügung 04.05.2026). Der Nachtrag vom 27.05.2026 ändert nur Investitionen und steht als eigene Fassung daneben.
- Die Planwerte sind der Stand 25.03.2026. Haushaltssperre (mindestens 20 Mio. EUR) und Kürzung der Kredite sind darin nicht eingerechnet.

**Kommunale Ebene (177 Produkte)**
- 16 verwendbar: Hilfen zur Erziehung und § 35a SGB VIII, Leistungen nach SGB XII, SGB II ohne Unterkunft, SGB IX, Unterhaltsvorschuss, Bildung und Teilhabe BKGG, Elterngeld, BAföG.
- 44 Kreisaufgaben gesperrt, weil die Abgrenzung nicht passt oder noch nicht geprüft ist. 87 nicht trennbar, 30 reine Gemeindeaufgaben.
- Ergänzungszuweisungen nach §§ 9–11 FAG: Halle bucht das gesamte Finanzausgleichsgesetz in 1.61101 (261,1 Mio. EUR, Band I S. 52 und 1178), nicht in den Fachprodukten. Das entspricht dem Saalekreis.
- Interne Leistungsverrechnung: bei den verwendbaren Produkten höchstens 470 EUR. Für Vergleiche Zeile 22 verwenden.

**Vorschläge für Ausnahmen (nicht freigegeben, Prüfung durch P)**
1. Unterkunft und Heizung: nur Leistung 1.31210.01.
2. Schülerbeförderung: Leistungen 1.24101.01, .02 und .04 ohne Unterrichtsfahrten (.03).
3. Asylbewerberleistungen: Summe der fünf Produkte 1.31311 bis 1.31351.
4. Inobhutnahme: Summe aus 1.36307 und 1.36701.
5. Kita: nur Zahl der betreuten Kinder, keine Beträge.

**Lücken**
- Für Leistungen nach SGB II, SGB XII, SGB IX, AsylbLG und Wohngeld druckt Halle keine Fallzahlen. Bei den Hilfen zur Erziehung gibt es Kostensätze, aber keine Fallzahlen.
- Konsolidierungskonzept S. 6–47, Verfügung S. 2–13 und Wirtschaftspläne (Band II S. 168–289) haben keine lesbare Textebene.
- Entscheidung der Kommunalaufsicht zum Nachtrag fehlt.
- Einzelmaßnahmen der Investitionen im Hauptplan sind noch nicht erfasst.
- Vollständige Liste: Tabelle `luecke`.
