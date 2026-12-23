# T42 – Status: Vergleichsdaten Salzlandkreis 2026

**Stand 23.12.2026: Datenbank fertig, Zahlenprüfung durch P steht aus.**

- Ergebnis: `analysen/vergleichskreise/slk/` (README zuerst lesen, dann `PRUEFBERICHT.md`).
- Grundlage: beschlossener Haushalt vom 03.12.2025 (B/0152/2025), genehmigt mit Auflagen und Haushaltssperre; Haushaltskonsolidierungskonzept 2026–2034.
- Verwendbar: vier Produkte des Jobcenters, neun reine Leistungsaufwendungen und der Umlagesatz. Zuschüsse je Produkt sind gesperrt, weil sie verteilte Gemeinkosten enthalten (mit T38 abgestimmt).
- Keine Vergleichsaussagen geschrieben.

## Für P
- Freigaben prüfen: `festlegungen.py`, `_FREI` und `ZUORDNUNG`.
- Mögliche Ausnahmen: Hilfe zur Erziehung (54.560.000 EUR, nur gegen Summe 36331 und 36332), vorläufige Maßnahmen (3.650.000 EUR).

## Für T0 / T38
- Kein eigener Code in `kennzahl_norm.csv` für: Rückgriffsquote Unterhaltsvorschuss, Länge der Kreisstraßen und Pauschale je Kilometer, Kostendeckungsgrad, Kredite je Einwohner, Anteil freiwilliger Leistungen, Kosten je Pflegefamilie. Die Werte sind ohne Code erfasst.

## Offen
- Genehmigungsbescheid und Bekanntmachung der Satzung fehlen (bei T34 nicht auffindbar).
- Nicht erfasst: Wirtschaftspläne und Beteiligungen (S. 282–387), Teilfinanzpläne B, Abwägung der Kreisumlage. Siehe Tabelle `luecke`.
