# T35 – ÖPNV und Schülerbeförderung (Teil D) – Status

**Stand 23.12.2026:** Sonderkapitel D06-OEPNV mit Anhang AH-D06-OEPNV im Stand Entwurf (vorläufig), PR #401 gemergt.

## Geliefert
- `gesamtanalyse/D_einzelanalysen/TH06/D06-OEPNV_1`–`_4`, Anhang, Daten, vier Grafiken; Generator `erzeuge_d06_oepnv.py` (in `GENERATOREN`).
- Eigene Zeilen (54711, 24111) in der Datengrundlage Teil D, `daten/` neu erzeugt.
- Erreichbares Wachstum 2028–2032 ab Plan 2027 an T19 gemeldet: beide zusammen ohne Personal 7,1 / 5,7 % im Jahr (Zielpfad 3,5 %). Buskilometer und freigestellter Verkehr sind offen, weil ihre Höhe nicht belegt ist (Klärung mit P und T20).
- Werkzeuge: Anhang-ID mit zwei Gliedern (AH-D06-OEPNV) in `register.py` und `qa/pruefe_form.py` zugelassen.

## Offen
- Kreisvergleich: geprüfte Auswertung ist eingebaut (nur Summe 24111 + 54711); Ursachen des höheren Zuschusses je Einwohner offen. Bautzen nur aus der Presse.
- `daten/wirkung.json` rechnet für 54711 noch mit den alten pauschalen Sätzen aus `annahmen.json` (Änderung nur durch T20).
- Unterschriebener Vertrag Linie 5, Kosten der OBS, Kosten On-Demand-Verkehr, Tarif Schülerticket: Fragen an die Verwaltung.
- T34–T37 in `01_KENNUNGEN.md` prüfen (Koordinator).

## Nachtrag 23.12.2026: Satzungsvergleich eingebaut
- Ergebnis T45 (PR #408, dort Prüfung durch P offen) steht im Anhang unter „Was andere zeigen“, dazu Frage 8 (Stadtverkehr).
- Werte des Saalekreises, des Salzlandkreises (Text S. 60) und von Mansfeld-Südharz (Tab. 12) am Original gegengelesen, übrige Kreise aus den CSV von T45 übernommen.
- Nahverkehrsplan 2026 gilt überall als Vorlage, weil das Beschlussergebnis nicht belegt ist. Keine Einsparung aus dem Vergleich abgeleitet.
- Datendatei: `pfad_zuschussbedarf` ohne/mit Personal (für T19/T20).

## Nachtrag 23.12.2026: Pfad nur mit Beleg unter dem Ist-Trend (Regel B0)
- Schlüssel `abweichung_trend` je Produkt ergänzt. ÖPNV: bereinigter Ist-Trend 2032 ohne Personal 19,39 Mio. EUR; belegt darunter liegt nur die Zahlung an die PNVG laut Wirtschaftsplan (0,2 / 2,0 Mio. EUR).
- Finanzplanung für OBS und Linie 5 zählt nicht mehr als Beleg. Schülerbeförderung liegt mit dem Plan 2027 über dem Trend, Pfad unverändert.

## Nachtrag 23.12.2026: Geprüfter Kreisvergleich
- Zuschuss je Einwohner, Ansatz 2026: Saalekreis 141, fünf Landkreise 61 bis 137 EUR; ohne Linie 5 127 EUR. Nur Befund mit Frage, kein Sparbetrag, nicht in den Pfaden.
- Der frühere Einzelvergleich mit Mansfeld-Südharz je Produkt ist entfallen, weil beide Produkte nur als Summe vergleichbar sind.

## Nachtrag 23.12.2026: Trend als Jahresrate der Produktgruppe (Regel B0, neue Fassung)
- Ersetzt die lineare Rechnung je Produkt. Rate aus Ist 2020 und Ist 2025 minus Stufen, beide Produkte zusammen ohne Personal: 8,11 %, Trend 2032 38,91 Mio. EUR. Auslegung mit T20 abgestimmt (Gruppe, Aufteilung nach Plan 2027 nur zur Darstellung).
- Pfad 2032: 39,87 / 37,16 Mio. EUR, Zielpfad 33,81. Posten: Neuvergabe Schülerbeförderung +1,80 (Plan 2027 gegen den Wert, den der Gruppentrend enthält, ohne weiteres Wachstum), Zahlung an die PNVG −0,83 / −3,54 (gegen die Gruppenrate).
- Die Einzelraten, die lineare Rechnung und die Ausgleichsgerade stehen als Unsicherheit in `ist_trend.unsicherheit`.

## Nachtrag 23.12.2026: Belegte Sprünge ergänzt, gemeinsame Rechnung als Ausnahme
- Ersetzt die Werte des vorigen Nachtrags. Der Koordinator hat entschieden: 24111 (TH 04) und 54711 (TH 06) gemeinsam rechnen, Rückverteilung nach Anteil am Plan 2027 (54711 51,07 %, 24111 48,93 %). Grund: Das Deutschlandticket verschiebt Kosten, Richtung belegt (JA 2023 S. 61, JA 2024 S. 65, 74), Höhe nicht.
- Stufen jetzt 1,952 (neu: Landesmittel Linie 5 0,2; Linie 708 0,09), einmalig 0,231 (Endabrechnung OBS, Planwert). Die Rückzahlung der HAVAG für 2025 (0,1225, Nachtrag 2026 S. 11) ist nicht abgezogen.
- Trend nach der neuesten Fassung von B0 ab Plan 2027 fortgeschrieben: Rate 7,57 %, Trend 2032 41,00; Pfad 40,10 / 37,60 Mio. EUR, 7,1 / 5,7 % im Jahr. Die Neuvergabe der Schülerbeförderung (1,92) ist nur noch `plan_niveau` und zählt nicht.
- Einzelraten nur als Risiko (`ist_trend.risiko_einzelraten`): ÖPNV 13,4 %, Schülerbeförderung 3,3 % im Jahr, zusammen 2032 43,66 Mio. EUR.

## Nachtrag 01.01.2027: Sonderrecherche ÖPNV allgemein und Schülerbeförderung
- Ergebnis: `analysen/oepnv_schuelerbefoerderung/` (BERICHT, `daten/`, `out/`), Generator `erzeuge_t35.py` in `GENERATOREN`. Kapitel, Anhang, Modell und Zahlenstand unverändert.
- Neu belegt: 651 Kinder im freigestellten Verkehr, Vergaben 2021 und 2026 je Los (2,29 auf 4,24 Mio. EUR je Schuljahr), Laufzeit bis 12.07.2030, Tarife für Schüler, Beschlüsse zu Nahverkehrsplan (142-17/26) und Deutschlandticket (167-19/26).
- Im Kapitel später zu berichtigen: Der Nahverkehrsplan 2026 ist beschlossen, nicht nur Vorlage; Frage 5 ist weitgehend beantwortet.
- Kein Sparbetrag abgeleitet, alle Höhen offen. Fragen liegen als eigenes Dokument in der Projektablage.
- Offen: Nettowirkung eines günstigeren Schülertarifs auf PNVG und OBS, Wert Los 3 (2026), Kilometer je Tour.
