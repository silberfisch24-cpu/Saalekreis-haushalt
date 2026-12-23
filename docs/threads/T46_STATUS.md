# T46 – Straßen, Immobilien, Bau und Umwelt (Teil D) – Status

**Stand 23.12.2026:** Sonderkapitel D09-BAU mit Anhang AH-D09-BAU im Stand Entwurf (vorläufig), PR der Klasse [B] an P.

## Geliefert
- `gesamtanalyse/D_einzelanalysen/TH09/D09-BAU_1`–`_4`, Anhang, Daten, drei Grafiken; Generator `erzeuge_d09_bau.py` (in `GENERATOREN`).
- Umfang laut T20: 13 Produkte des Bereichs „Bau, Straßen, Umwelt“ plus 11171 und 11172. Straßen und Immobilien vertieft, übrige als Sammelzeilen im Anhang, Abfallwirtschaft haushaltsneutral.
- Eigene Zeilen (54211, 11171, 56151) in der Datengrundlage Teil D, `daten/` neu erzeugt.
- Jahrespfad ohne Personal ab Plan 2027 (`pfad_zuschussbedarf`): Kreisstraßen 8,1 / 7,4 %, Immobilien und Hochbau 2,6 / 1,8 %, zusammen 5,7 / 5,0 % im Jahr (Zielpfad 3,5 %). Bau und Umwelt nur als Betrag (Überschuss ohne Personal).
- Werkzeuge: Anhang-ID mit zwei Gliedern in `register.py` und `qa/pruefe_form.py` (wortgleich mit PR #401).

## Festlegungen
- Kein Betrag kürzt den Erhalt. Der zusätzliche Gebäudeerhalt (521102) läuft im Pfad nach 2028 weiter und steht je Jahr in `erhalt_ueber_plan`. Der Pfad ersetzt bei T19 den Trend dieser Produkte (mit T20 abgestimmt). Mehrbedarf nach Straßenzustand (V-02) ist nicht enthalten.
- Schulgebäude gehören zu T47, neue Investitionen und ihre Abschreibungen zu T31.
- Regel B0: Kein Produkt liegt ohne Beleg unter dem bereinigten Trend 2020–2025 (`trendzuschlag`, `abweichung_trend`, Einmaleffekte in `D09-BAU_einmaleffekte.csv`). Straßen 2032 +1,28 Mio. EUR gegenüber der fortgeschriebenen Finanzplanung; dieser Betrag ist bei V-02 abzuziehen. Gebäudeerhalt 521102 als Stufe nur in Höhe des Sprungs 2024 (0,95, davon 2025 noch 0,85 Mio. EUR netto), Preisanstieg +0,28 als unbelegte Fortschreibung (Vorgabe T20); Untergrenze Immobilien 2032 6,24 Mio. EUR, höhere Abschreibungen: +0,34 nach 2027 als `entwicklung` (Investitionsprogramm), +0,13 als `plan_niveau` (neue Fassung B0). Nicht angeglichen: Trendbasis Plan 2027, dazu Rückfrage an T20 (Straßen 2032 8,28 statt 9,57). Straßentrend unsicher: Ausgleichsgerade 9,1 statt 9,6 Mio. EUR.

## Offen
- Eintrag in `kapitelpfade` und Kennung durch T20 in PR #407.
- Straßenzustand, Umstufungskilometer, Kündigung und Kalkulation Vertrag Straßenmeisterei (nächste Frist 31.12.2027, § 8; ausgewertet ist der Entwurf aus BV 418/2017), Mietlaufzeiten, Energieverbrauch: Fragen an die Verwaltung.
- Vergleich 54211/11171 mit anderen Kreisen erst nach Freigabe der Vergleichsdaten. Kandidat für eine geprüfte Ausnahme (P): Preis je Kilometer Straßenmeisterei im Salzlandkreis (Konsolidierungskonzept 2026–2034 S. 25).
