# T35 – ÖPNV und Schülerbeförderung (Teil D) – Status

**Stand 23.12.2026:** Sonderkapitel D06-OEPNV mit Anhang AH-D06-OEPNV im Stand Entwurf (vorläufig), PR der Klasse [B] an P.

## Geliefert
- `gesamtanalyse/D_einzelanalysen/TH06/D06-OEPNV_1`–`_4`, Anhang, Daten, vier Grafiken; Generator `erzeuge_d06_oepnv.py` (in `GENERATOREN`).
- Eigene Zeilen (54711, 24111) in der Datengrundlage Teil D, `daten/` neu erzeugt.
- Erreichbares Wachstum 2028–2032 ab Plan 2027 an T19 gemeldet: ÖPNV 3,5 / 1,9 %, Schülerbeförderung 3,5 / 3,5 % im Jahr (Zielpfad 3,5 %). Buskilometer und freigestellter Verkehr sind offen, weil ihre Höhe nicht belegt ist (Klärung mit P und T20).
- Werkzeuge: Anhang-ID mit zwei Gliedern (AH-D06-OEPNV) in `register.py` und `qa/pruefe_form.py` zugelassen.

## Offen
- Vergleichswerte der Nachbarkreise aus deren Haushalten und Berichten (T34); Bautzen nur aus der Presse.
- `daten/wirkung.json` rechnet für 54711 noch mit den alten pauschalen Sätzen aus `annahmen.json` (Änderung nur durch T20).
- Unterschriebener Vertrag Linie 5, Kosten der OBS, Kosten On-Demand-Verkehr, Tarif Schülerticket: Fragen an die Verwaltung.
- T34–T37 in `01_KENNUNGEN.md` prüfen (Koordinator).

## Nachtrag 23.12.2026: Satzungsvergleich eingebaut
- Ergebnis T45 (PR #408, dort Prüfung durch P offen) steht im Anhang unter „Was andere zeigen“, dazu Frage 8 (Stadtverkehr).
- Werte des Saalekreises, des Salzlandkreises (Text S. 60) und von Mansfeld-Südharz (Tab. 12) am Original gegengelesen, übrige Kreise aus den CSV von T45 übernommen.
- Nahverkehrsplan 2026 gilt überall als Vorlage, weil das Beschlussergebnis nicht belegt ist. Keine Einsparung aus dem Vergleich abgeleitet.
- Datendatei: `pfad_zuschussbedarf` ohne/mit Personal (für T19/T20).
