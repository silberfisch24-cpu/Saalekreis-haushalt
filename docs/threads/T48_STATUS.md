# T48 – Übrige Jugendleistungen (Teil D): Status

**Stand 23.12.2026: Kapitel D07-UEJ „vorläufig“ fertig, PR `[B]` zur Prüfung an P.**

## Geliefert
- Kapitel `gesamtanalyse/D_einzelanalysen/TH07/D07-UEJ_1` bis `_4` (4 Seiten), Anhang `gesamtanalyse/anhang/AH-D07-UEJ_uebrige_jugend.md`.
- Generator `gesamtanalyse/werkzeuge/erzeuge_d07_uej.py` (in `GENERATOREN`), Daten `TH07/daten/D07-UEJ.json` mit `pfad_zuschussbedarf` je Produkt, fünf Grafiken.
- Datengrundlage Teil D: Befund 34111 berichtigt, drei Fragen in `hebel.csv` (36321, 36342, 34111) ersetzt.

## Ergebnis (Mio. EUR, ohne Personal, ab Plan 2027, Start Haushalt 2028)
| | Plan 2027 | 2032 | Wachstum im Jahr | Abstand zum Zielpfad 2032 |
|---|---|---|---|---|
| realistisch | 4,85 | 6,95 | 7,4 % | −1,18 |
| Best Case | 4,85 | 6,82 | 7,0 % | −1,06 |

- Pfad nach Regel B0 (unter dem Ist-Trend nur mit Beleg), Schlüssel `abweichung_trend` je Produkt. Größter Posten: Inobhutnahme folgt dem Trend (+16,9 % im Jahr, 2032 2,15 Mio. EUR). Nur mit 3,5 % wären es 0,92.
- Gemeinsame Wohnformen liegen über dem fallenden Trend (`fortschreibung`, +0,50): Vorsichtsannahme, kein Beleg.

- Einzige bezifferte Maßnahme: Rückholquote Unterhaltsvorschuss auf den Landesdurchschnitt, nur Best Case, 0,13 Mio. EUR 2032.
- Zuschuss 2020–2025 +4,26: Personal 2,12, umgebucht oder einmalig 1,77, Unterhaltsvorschuss 0,36.
- Der Rückgriff beim Unterhaltsvorschuss ist nicht eingebrochen; nur der gebuchte Ertrag fiel. Beim Kreis fehlen gegenüber dem Plan 2027 rund 0,57, nicht 1,4 Mio. EUR (Hinweis für T19).

## Für P besonders zu prüfen
- Abgetippte Konstanten im Generator: Zahlfälle je Altersstufe, Mindestunterhalt 2025–2028, Kindergeld, StaLA 6A111 (die Datei liegt nur im Kita-Branch), Kosten der Inobhutnahme 2020 (333,4 TEUR, HH 2022 S. 66), Landesquote 15,2 %, Anteil Einkommensgrenze 265 von 3.270 Mio. EUR.
- Die Zahlfälle 2022 sind aus den gedruckten Kosten je Zahlfall abgeleitet.
- Der tatsächliche Eingang ist abgeleitet: Abführung an das Land geteilt durch 70 %.
- Von Hand gesetzte Zahlen im Anhang: Inobhutnahme (Tage, 89 und 15 Unterbringungen), Zuschuss je Einwohner beim Vergleich.

## Offen
- Nur aus Suchauszügen: Quoten 2025, Achte Änderungsverordnung zum Mindestunterhalt, finanzielle Folgen des Gesetzentwurfs, Stuttgart, Sächsischer Rechnungshof.
- Der Vergleich mit Burgenlandkreis und Mansfeld-Südharz ist vorläufig, bis deren Datenbanken geprüft sind.
- Grafik und Tabelle Jugend gesamt nutzen die Kita-Werte aus PR #400; ändern sie sich, Generator neu laufen lassen.
