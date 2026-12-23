# T43 – Status: Vergleichsdaten Landkreis Harz 2026

Stand 23.12.2026. Auftrag: beschlossenen Haushalt 2026 als eigene Datenbank aufbauen, ohne Vergleichsaussagen.

## Ergebnis
- `analysen/vergleichskreise/hrz/vergleich_hrz.sqlite`: 134 Produkte, 5 Teilpläne, Gesamtpläne, Investitionen je Maßnahme, Stellen je Amt und Produkt, 107 Kennzahlenwerte, Vorbericht, Stellenplan-Vorbericht und Haushaltskonsolidierungskonzept als Text, Zuordnung zu Saalekreis-Produkten.
- Prüfung: `analysen/vergleichskreise/hrz/PRUEFBERICHT.md`, keine offene Abweichung. Fassung und Eigenheiten: `analysen/vergleichskreise/hrz/README.md`.
- Zahlenprüfung durch P2 am 23.12.2026: Werte stimmen. Ausnahmen für Hilfen zur Erziehung und Kita genehmigt, nur als Summe und nur Zeile 22; Finanzwirtschaft gesperrt.

## Offen
| Punkt | Wer |
|---|---|
| Wohngeld: amtlicher Beleg, ob Quedlinburg eine eigene Wohngeldstelle hat | T38 |
| Beteiligungsbericht (Leistungsdaten ÖPNV) und Abwägung zur Kreisumlage liegen vor, sind nicht erfasst | T43 bei Bedarf |

## Befunde für T38 (Schema, kein Änderungswunsch)
- Ämter als Ebene zwischen Teilplan und Produkt haben keinen Platz.
- „Bisher bereitgestellt“ und Gesamtbetrag je Maßnahme haben kein Feld.
- Die Maßnahme ist nur über `schluessel` (Produkt/Nummer) mit dem Produkt verbunden.
