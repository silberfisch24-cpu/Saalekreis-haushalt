# T48 – Übrige Jugendleistungen (Teil D): Status

**Stand 23.12.2026: Kapitel D07-UEJ „vorläufig“ fertig, PR #420 gemergt (Prüfung P2 ohne offenen Befund). Umstellung auf das Niveau Plan 2027 (Regel B0) in PR #444 gemergt. Umbuchung der Inobhutnahme 2020 als Einmaleffekt im Folge-PR, Prüfung durch P2 offen.**

## Geliefert
- Kapitel `gesamtanalyse/D_einzelanalysen/TH07/D07-UEJ_1` bis `_4` (4 Seiten), Anhang `gesamtanalyse/anhang/AH-D07-UEJ_uebrige_jugend.md`.
- Generator `gesamtanalyse/werkzeuge/erzeuge_d07_uej.py` (in `GENERATOREN`), Daten `TH07/daten/D07-UEJ.json` mit `pfad_zuschussbedarf` je Produkt, fünf Grafiken.
- Datengrundlage Teil D: Befund 34111 berichtigt, drei Fragen in `hebel.csv` (36321, 36342, 34111) ersetzt.

## Ergebnis (Mio. EUR, ohne Personal, ab Plan 2027, Start Haushalt 2028)
| | Plan 2027 | 2032 | Wachstum im Jahr | Abstand zum Zielpfad 2032 |
|---|---|---|---|---|
| realistisch und Best Case | 4,85 | 6,23 | 5,1 % | −0,46 |

- Trend nach Regel B0: Niveau Plan 2027, dann fünf Jahre mit der bereinigten Rate der Gruppe 4,38 % (`trend_gruppe`), Trend 2032 6,01. Belegte Abweichungen: Jugendsozialarbeit −0,07 (Abstand im letzten Planjahr 2030), Unterhaltsvorschuss +0,54 (Rückgriff im Plan 2027 zu hoch, fehlt auch danach) und −0,26 (weniger Kinder, gesetzliche Beträge).
- Auslegung: Die +0,54 zählt als `entwicklung`, nicht als `plan_niveau`, weil der Plan hier unter dem erwartbaren Wert liegt. Ohne sie läge der Pfad bei 5,68 und 0,08 unter dem Zielpfad.
- Flüchtlinge 2025 (0,20) ist nicht bereinigt, weil ein gedruckter Beleg für die offene Erstattung fehlt.
- **Das Ergebnis hängt an der Bereinigung:** ohne sie 8,4 % im Jahr und Trend 2032 7,25. Größter Posten: einmaliger Ertrag Flüchtlinge 2020 (0,55).
- Inobhutnahme 2020 (0,33) steht als Einmaleffekt mit −0,33 bei 36342, gegengleich zu +0,33 bei 36341 im Kapitel Hilfen zur Erziehung. Die zentrale Rechnung ergibt damit denselben Gruppentrend (6,01).
- Risikoband: Steigt die Inobhutnahme weiter mit 16,9 % im Jahr, liegt die Summe 2032 bei 7,10 (−1,33 zum Zielpfad), obere Grenze 7,59.

- Keine Maßnahme beziffert. Der Landesdurchschnitt der Rückholquote ist nach der Prüfung durch P nicht mehr Zielwert (Regel B9).
- Zuschuss 2020–2025 +4,26: Personal 2,12, umgebucht oder einmalig 1,77, Unterhaltsvorschuss 0,36.
- Der Rückgriff beim Unterhaltsvorschuss ist nicht eingebrochen; nur der gebuchte Ertrag fiel. Beim Kreis fehlen gegenüber dem Plan 2027 rund 0,57, nicht 1,4 Mio. EUR (Hinweis für T19).

## Für P besonders zu prüfen
- Abgetippte Konstanten im Generator: Zahlfälle je Altersstufe, Mindestunterhalt 2025–2028, Kindergeld, StaLA 6A111, Kosten der Inobhutnahme 2020–2023 (HH 2025 S. 72), Anteil Einkommensgrenze 265 von 3.270 Mio. EUR.
- Die Zahlfälle 2022 sind aus den gedruckten Kosten je Zahlfall abgeleitet.
- Der tatsächliche Eingang ist abgeleitet: Abführung an das Land geteilt durch 70 %.
- Von Hand gesetzte Zahlen im Anhang: Inobhutnahme (Tage, 89 und 15 Unterbringungen), Zuschuss je Einwohner beim Vergleich.

## Offen
- Nur aus Suchauszügen: Quoten 2025, finanzielle Folgen des Gesetzentwurfs, Stuttgart.
- Vergleich Unterhaltsvorschuss je Einwohner nach dem geprüften Kreisvergleich (fünf Landkreise, Ansatz 2026). Warum der Saalekreis über dem Median liegt, ist offen.
- Ändern sich die Kita-Werte (D07-KITA), Generator neu laufen lassen.
