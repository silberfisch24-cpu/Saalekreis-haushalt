# T48 – Übrige Jugendleistungen (Teil D): Status

**Stand 23.12.2026: Kapitel D07-UEJ „vorläufig“ fertig, PR `[B]` zur Prüfung an P.**

## Geliefert
- Kapitel `gesamtanalyse/D_einzelanalysen/TH07/D07-UEJ_1` bis `_4` (4 Seiten), Anhang `gesamtanalyse/anhang/AH-D07-UEJ_uebrige_jugend.md`.
- Generator `gesamtanalyse/werkzeuge/erzeuge_d07_uej.py` (in `GENERATOREN`), Daten `TH07/daten/D07-UEJ.json` mit `pfad_zuschussbedarf` je Produkt, fünf Grafiken.
- Datengrundlage Teil D: Befund 34111 berichtigt, drei Fragen in `hebel.csv` (36321, 36342, 34111) ersetzt.

## Ergebnis (Mio. EUR, ohne Personal, ab Plan 2027, Start Haushalt 2028)
| | Plan 2027 | 2032 | Wachstum im Jahr | Abstand zum Zielpfad 2032 |
|---|---|---|---|---|
| realistisch und Best Case | 4,85 | 6,95 | 7,4 % | −1,18 |

- Pfad nach Regel B0 (unter dem Ist-Trend nur mit Beleg), Schlüssel `abweichung_trend` je Produkt. Größter Posten: Inobhutnahme mit der Rate aus Ist 2020 und Ist 2025 (+16,9 % im Jahr, 2032 2,15 Mio. EUR), Trend unsicher, Spanne 0,92 bis 2,92 (Ausgleichsgerade nur noch hier). Jugendarbeit ebenso (+7,1 %, 0,54; Spanne 0,43 bis 0,54).
- Ausnahme von der Jahresrate: Jugendsozialarbeit und internationale Jugendarbeit linear, weil das Ist 2020 ohne Personal nahe null liegt. Flüchtlinge: Mittel 2022–2025.
- Gemeinsame Wohnformen liegen über dem fallenden Trend (`entwicklung`, +0,50): Der Kreis plant 2027 bis 2030 selbst 1,18 Mio. EUR im Jahr; der Pfad bleibt 2032 darunter (1,16).

- Keine Maßnahme beziffert. Der Landesdurchschnitt der Rückholquote ist nach der Prüfung durch P nicht mehr Zielwert (Regel B9).
- Zuschuss 2020–2025 +4,26: Personal 2,12, umgebucht oder einmalig 1,77, Unterhaltsvorschuss 0,36.
- Der Rückgriff beim Unterhaltsvorschuss ist nicht eingebrochen; nur der gebuchte Ertrag fiel. Beim Kreis fehlen gegenüber dem Plan 2027 rund 0,57, nicht 1,4 Mio. EUR (Hinweis für T19).

## Für P besonders zu prüfen
- Abgetippte Konstanten im Generator: Zahlfälle je Altersstufe, Mindestunterhalt 2025–2028, Kindergeld, StaLA 6A111, Kosten der Inobhutnahme 2020–2023 (HH 2025 S. 72), Anteil Einkommensgrenze 265 von 3.270 Mio. EUR.
- Die Zahlfälle 2022 sind aus den gedruckten Kosten je Zahlfall abgeleitet.
- Der tatsächliche Eingang ist abgeleitet: Abführung an das Land geteilt durch 70 %.
- Von Hand gesetzte Zahlen im Anhang: Inobhutnahme (Tage, 89 und 15 Unterbringungen), Zuschuss je Einwohner beim Vergleich.

## Offen
- Nur aus Suchauszügen: Quoten 2025, Achte Änderungsverordnung zum Mindestunterhalt, finanzielle Folgen des Gesetzentwurfs, Stuttgart.
- Vergleich Unterhaltsvorschuss je Einwohner nach dem geprüften Kreisvergleich (fünf Landkreise, Ansatz 2026). Warum der Saalekreis über dem Median liegt, ist offen.
- Ändern sich die Kita-Werte (D07-KITA), Generator neu laufen lassen.
