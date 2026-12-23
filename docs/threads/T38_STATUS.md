# T38 – Vergleichsdaten Burgenlandkreis 2026

**Stand 23.12.2026:** Datensatz Burgenlandkreis vollständig aufgebaut, liegt zur Prüfung bei P.

## Ergebnis
- Gemeinsamer Aufbau für alle Vergleichskreise: `analysen/vergleichskreise/` (Regeln `README.md`, Schema und Listen `gemeinsam/`, Bau und Prüfung `baue_db.py`).
- Burgenlandkreis: `blk/vergleich_blk.sqlite`, 121 Produkte, 38.591 Planwerte, Vorbericht, Stellenplan, Konsolidierungskonzept. Prüfbericht: `blk/PRUEFBERICHT.md`.
- Geltende Fassung: Entwurf vom 21.01.2026 mit den Änderungen vom 18.03.2026, Kreistagsbeschluss 099-10/2026 KT vom 30.03.2026. Die acht Gesamtbeträge stimmen mit § 1 der Satzung überein.
- Für Vergleiche freigegeben: 15 Produkte (Jugendhilfe, Kita, ÖPNV, Schülerbeförderung, Soziales). Unterkunft und Wohngeld sind seit der Regel zur Verrechnung gesperrt. Alles andere ist gesperrt, Begründung in `blk/daten/zuordnung.csv`.

## Offen
- Kennzahlen: Der Kreis druckt bewusst keine. Fallzahlen zu Jugendhilfe, Sozialem und ÖPNV fehlen (`luecke`).
- Investitionsmaßnahmen (S. 59–72) nicht einzeln erfasst, nur je Produkt.
- Verfügung der Kommunalaufsicht fehlt, nur Pressemitteilung. Nachtrag 2026 nicht gefunden, aber nicht sicher ausgeschlossen.
- Asyl: nur als Summe aller Asylprodukte vergleichbar, deshalb je Produkt gesperrt.
- Schema ist eingefroren. Änderungen nur durch T38.

- Verrechnung je Kreis (`gemeinsam/verrechnung.csv`), Wohngeld-Zuständigkeit (`gemeinsam/wohngeld_zustaendigkeit.csv`) und Überblick (`VERGLEICHBARKEIT.md`) ergänzt. Entscheidungen von P2 vom 23.12.2026 eingearbeitet. Zerbst belegt, offen: Beleg für Quedlinburg.
- Vergleichsauswertung `auswertung/` (Ergebnis je Wert mit Quelle, Lesefassung). Alle sieben Kreise enthalten; Abzüge nach §§ 9 und 10 FAG bei Anhalt-Bitterfeld in `auswertung/sonderwerte.csv`.
