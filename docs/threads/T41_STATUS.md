# T41 – Vergleichsdaten Stadt Halle (Saale) 2026: Status

**Stand 23.12.2026:** Datenbank aufgebaut, Summenprüfung ohne offene Abweichung, PR an P gestellt. Baut auf dem Schema aus PR #398 (T38) auf.

- Ort: `analysen/vergleichskreise/hal/`. `erfassen.py` liest die PDFs, `einstufung.csv` enthält je Produkt kommunale Ebene, Gegenstück im Saalekreis und Begründung.
- Geltende Fassung: Neufassung, Stadtrat 25.03.2026, genehmigt mit Auflagen (Verfügung 04.05.2026). Der Nachtrag vom 27.05.2026 ändert nur Investitionen und steht als eigene Fassung daneben.
- Die Planwerte sind der Stand 25.03.2026. Haushaltssperre (mindestens 20 Mio. EUR) und Kürzung der Kredite sind darin nicht eingerechnet.

**Kommunale Ebene (177 Produkte)**
- 13 verwendbar: Leistungen nach SGB XII, SGB II ohne Unterkunft, SGB IX, unbegleitete minderjährige Ausländer, Unterhaltsvorschuss, Bildung und Teilhabe BKGG, Elterngeld, BAföG.
- 5 als Ausnahme geprüft (P2, PR #411), nur als Summe und nur Zeile 22: 1.36303 gegen 36331 + 36321; 1.36304 + 1.36343 gegen 36341 + 36343; 1.36307 + 1.36701 gegen 36342.
- 42 Kreisaufgaben gesperrt, weil die Abgrenzung nicht passt oder noch nicht geprüft ist. 87 nicht trennbar, 30 reine Gemeindeaufgaben.
- Alle Kennzahlen gesperrt: Der Saalekreis druckt keine gleich abgegrenzten Werte oder die Abgrenzung ist nicht geprüft.
- Ergänzungszuweisungen nach §§ 9–11 FAG: Halle bucht das gesamte Finanzausgleichsgesetz in 1.61101 (261,1 Mio. EUR, Band I S. 52 und 1178), nicht in den Fachprodukten. Das entspricht dem Saalekreis.
- Interne Leistungsverrechnung: bei den verwendbaren Produkten höchstens 470 EUR. Für Vergleiche Zeile 22 verwenden.

**Als Ausnahme nicht genehmigt (P2):** Unterkunft und Heizung, Schülerbeförderung, Asylbewerberleistungen, Zahl der Kita-Kinder.

**Lücken**
- Für Leistungen nach SGB II, SGB XII, SGB IX, AsylbLG und Wohngeld druckt Halle keine Fallzahlen. Bei den Hilfen zur Erziehung gibt es Kostensätze, aber keine Fallzahlen.
- Konsolidierungskonzept S. 6–47, Verfügung S. 2–13 und Wirtschaftspläne (Band II S. 168–289) haben keine lesbare Textebene.
- Entscheidung der Kommunalaufsicht zum Nachtrag fehlt.
- Einzelmaßnahmen der Investitionen im Hauptplan sind noch nicht erfasst.
- Vollständige Liste: Tabelle `luecke`.
