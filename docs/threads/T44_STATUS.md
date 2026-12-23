# T44 – Vergleichsdaten Wittenberg 2026

**Stand 23.12.2026:** Datensatz Landkreis Wittenberg aufgebaut, Zahlen von P ohne Befund geprüft (PR #409). Vergleichsstatus je Produkt von P2 geprüft (PR #418).

## Ergebnis
- Datenbank `analysen/vergleichskreise/wb/vergleich_wb.sqlite`: 123 Produkte, 12.264 Planwerte, 559 Kennzahlen, 1.577 Stellenwerte, 110 Textabschnitte aus Vorbericht, Stellenplan, Konsolidierungs- und Liquiditätskonzept. Prüfbericht: `wb/PRUEFBERICHT.md`.
- Geltende Fassung: beschlossener Haushalt 2026 (Hauptplan, Vorlage D 20/021/2025). Die acht Gesamtbeträge stimmen mit § 1 der Satzung überein.
- 3.082 Summenprüfungen, keine offene Abweichung. 29 erklärte Abweichungen betreffen nur 2024 und 2025.

## Eigenheiten
- Je Produkt druckt der Plan nur Erträge, Aufwendungen und Ergebnis. Aufwandsarten und Personal stehen nur je Teilplan.
- In sieben Teilplänen sind interne Leistungen gebucht. Dort ist je Produkt nur das Ergebnis erfasst (Zeile 25).
- Hilfe zur Erziehung (363300) enthält seit 2026 auch Hilfen für junge Volljährige und Eingliederungshilfe § 35a. Die Zuweisung nach § 9 FAG steht zentral in 611100.
- Die Kennzahl „Kosten der Unterkunft je Fall“ rechnet offenbar mit den gesamten Produktkosten. Sie ist deshalb keiner Normkennzahl zugeordnet (Einstufung, im Plan nicht erläutert).
- Vorbericht und Ergebnisplan weichen 2026 um je 420.000 EUR bei Erträgen und Aufwendungen ab. Erfasst ist der Ergebnisplan.

## Vergleichsstatus (geprüft von P2, PR #418)
- Verwendbar, nur Zuschuss Zeile 22: Hilfe zum Lebensunterhalt, Hilfe zur Pflege, Hilfe zur Gesundheit (auch Aufwand), Grundsicherung, einmalige Leistungen SGB II, Eingliederungshilfe, Unterhaltsvorschuss, Betreuungsbehörde, Kita.
- Ausnahme geprüft, nur als Summe und nur Zeile 22: Hilfe zur Erziehung gegen 36331, 36341 und 36343; Schülerbeförderung mit ÖPNV; Bildung und Teilhabe (312600 mit 345100).
- Gesperrt: alles Übrige. Gründe je Produkt in `wb/daten/zuordnung.csv`.

## Offen
- Alle Kennzahlen sind noch gesperrt.
- Fehlt: Genehmigungsbescheid (nur Pressemitteilung), bekannt gemachte Satzung.
- Der Plan nennt keine Fallzahlen zu Hilfen zur Erziehung, Asyl und Wohngeld.
- Vollständige Liste: Tabelle `luecke`.

## Neu erzeugen
`python3 -I analysen/vergleichskreise/wb/erfassen.py`, danach `python3 -I analysen/vergleichskreise/baue_db.py wb`. Die Originale liegen unter `/mnt/project-files/vergleichskreise/wittenberg/`, von Hand gepflegte Eingaben in `wb/eingabe/`.
