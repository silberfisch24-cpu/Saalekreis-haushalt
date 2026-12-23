# T46 – Straßen, Immobilien, Bau und Umwelt (Teil D) – Status

**Stand 23.12.2026:** Sonderkapitel D09-BAU mit Anhang AH-D09-BAU im Stand Entwurf (vorläufig), PR der Klasse [B] an P.

## Geliefert
- `gesamtanalyse/D_einzelanalysen/TH09/D09-BAU_1`–`_4`, Anhang, Daten, drei Grafiken; Generator `erzeuge_d09_bau.py` (in `GENERATOREN`).
- Umfang laut T20: 13 Produkte des Bereichs „Bau, Straßen, Umwelt“ plus 11171 und 11172. Straßen und Immobilien vertieft, übrige als Sammelzeilen im Anhang, Abfallwirtschaft haushaltsneutral.
- Eigene Zeilen (54211, 11171, 56151) in der Datengrundlage Teil D, `daten/` neu erzeugt.
- Jahrespfad ohne Personal ab Plan 2027 (`pfad_zuschussbedarf`): Kreisstraßen 5,9 / 5,2 %, Immobilien und Hochbau 2,7 / 2,4 %, zusammen 4,4 / 3,9 % im Jahr (Zielpfad 3,5 %). Bau und Umwelt nur als Betrag (Überschuss ohne Personal).
- Werkzeuge: Anhang-ID mit zwei Gliedern in `register.py` und `qa/pruefe_form.py` (wortgleich mit PR #401).

## Festlegungen
- Einzelne Bauvorhaben an Verwaltungsgebäuden (521102 bei 11171) folgen seit 23.12.2026 (Vorgabe Christian) einem festen Rahmen statt dem Trend: Ø 2020–2024 mit 3 % im Jahr, getrennt von den Schulen, als Summe 2028–2032 (1,24 Mio. EUR). Zahlung im Jahr der Maßnahme (`daten/D09-BAU_prioritaet.csv`, `rahmen_gebaeude`, `pfad_real`/`pfad_best` am Posten). Sonst kürzt kein Betrag den Erhalt. Der Pfad ersetzt bei T19 den Trend dieser Produkte (mit T20 abgestimmt). Mehrbedarf nach Straßenzustand (V-02) ist nicht enthalten.
- Energie nur im Best Case mit dem unteren Wert 10 % (dokumentierte Wirkung, Beleggrad 2, Festlegung T20 23.12.2026), realistisch offen. Gemietete Büros offen und ohne Betrag, bis Mietverträge mit Laufzeit vorliegen (Befund P). Kündigung Straßenmeisterei bis Ende 2027 ist eine Entscheidungsfrage 2027, ohne Kündigung ist ein Wechsel frühestens 2031 möglich.
- Schulgebäude gehören zu T47, neue Investitionen und ihre Abschreibungen zu T31.
- Regel B0 (Fassung PR #407): Plan 2027 plus fünf Jahre bereinigter linearer Anstieg 2020–2025, keine Untergrenze (`abweichung_trend`, Einmaleffekte in `D09-BAU_einmaleffekte.csv`). 2032: Straßen 8,63 (8,28 Trend plus 0,35), Immobilien 6,52 Mio. EUR (6,69 Trend plus 0,34 minus 0,50 fester Rahmen); die Zuschläge sind Abschreibungen aus dem Investitionsprogramm als `entwicklung`, höchstens der Betrag 2030 (Befund P). 0,13 bei den Immobilien sind `plan_niveau`. Bei V-02 ist nichts mehr abzuziehen, `trendzuschlag` entfällt.

## Offen
- Straßenzustand, Umstufungskilometer, Kündigung und Kalkulation Vertrag Straßenmeisterei (nächste Frist 31.12.2027, § 8; ausgewertet ist der Entwurf aus BV 418/2017), Mietlaufzeiten, Energieverbrauch: Fragen an die Verwaltung.
- Vergleich 54211/11171 mit anderen Kreisen erst nach Freigabe der Vergleichsdaten. Kandidat für eine geprüfte Ausnahme (P): Preis je Kilometer Straßenmeisterei im Salzlandkreis (Konsolidierungskonzept 2026–2034 S. 25).
