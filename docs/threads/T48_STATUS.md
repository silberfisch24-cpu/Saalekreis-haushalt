# T48 – Übrige Jugendleistungen (Teil D): Status

**Stand 23.12.2026: Kapitel D07-UEJ „vorläufig“ fertig, PR `[B]` zur Prüfung an P.**

## Geliefert
- Kapitel `gesamtanalyse/D_einzelanalysen/TH07/D07-UEJ_1` bis `_4` (4 Seiten), Anhang `gesamtanalyse/anhang/AH-D07-UEJ_uebrige_jugend.md`.
- Generator `gesamtanalyse/werkzeuge/erzeuge_d07_uej.py` (in `GENERATOREN`), Daten `TH07/daten/D07-UEJ.json` mit `pfad_zuschussbedarf` je Produkt, fünf Grafiken.
- Datengrundlage Teil D: Befund 34111 berichtigt, drei Fragen in `hebel.csv` (36321, 36342, 34111) ersetzt.

## Ergebnis (Mio. EUR, ohne Personal, ab Plan 2027, Start Haushalt 2028)
| | Plan 2027 | 2032 | Wachstum im Jahr | Abstand zum Zielpfad 2032 |
|---|---|---|---|---|
| realistisch und Best Case | 4,85 | 6,44 | 5,8 % | −0,68 |

- Trend nach Regel B0 als eine Rate für die Summe der Gruppe (`trend_gruppe`): 4,38 % im Jahr, Trend 2032 6,44, nach Plan 2027 auf die Produkte verteilt. Belegte Abweichungen: Unterhaltsvorschuss +0,11, Jugendsozialarbeit −0,10.
- Flüchtlinge 2025 (0,20) ist nach dem Befund von P nicht mehr bereinigt, weil ein gedruckter Beleg für die offene Erstattung fehlt. Mit Beleg läge der Trend bei 5,78.
- **Das Ergebnis hängt an der Bereinigung:** ohne sie 8,4 % im Jahr und Trend 2032 8,16. Größter Posten: einmaliger Ertrag Flüchtlinge 2020 (0,55).
- Inobhutnahme 2020 (0,33) ist dem Vergleichswert zugerechnet; das Kapitel Hilfen zur Erziehung rechnet sie dort heraus.
- Risikoband: Steigt die Inobhutnahme weiter mit 16,9 % im Jahr, liegt die Summe 2032 bei 7,36 (−1,60 zum Zielpfad), obere Grenze 8,13.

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
