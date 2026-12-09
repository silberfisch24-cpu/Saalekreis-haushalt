# V4 – Eigenkapital und Überschuldung 2021–2030

> **Thread T10** · erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` aus `db/haushalt.sqlite` (SHA-256 b42599e7b306…). HH 2027, Planstand **Vorlage**; Ist 2021–2025 laut Vorbericht und Jahresabschlüssen 2022 und 2024. Rechtsgrundlage: KVG LSA (R-Q01, Seitenzahlen der Broschüre), KomHVO (R-Q15).
>
> **Belege:** „S.“ = PDF-Seite in `HH2027_T1`; `JA2022`/`JA2024` = Jahresabschluss, PDF-Seite. **Kennzeichnung:** ohne Zusatz = Fakt · **[R]** = Rechnung · **[KI]** = Einschätzung der KI.

## Kernaussage

Nach dem Haushaltsentwurf ist das Eigenkapital des Landkreises **im Jahr 2030 aufgebraucht**; damit wäre der Kreis 2030 überschuldet im Sinne von § 98 Abs. 5 KVG LSA [R]. Die geplanten Fehlbeträge 2026 bis 2030 von zusammen 206,3 Mio. EUR (S. 120) zehren das Eigenkapital von 168,5 Mio. EUR Ende 2025 (S. 22) auf; Ende 2029 bleiben nur 4,5 Mio. EUR, Ende 2030 fehlen 43,5 Mio. EUR [R]. Auch mit der von der Verwaltung erwarteten Verbesserung 2026 um 10 Mio. EUR (S. 92) tritt die Überschuldung 2030 ein.

## 1 Eigenkapital und Überschuldung

### Worum es geht

Das Eigenkapital ist in der Bilanz der Teil des Vermögens, der nicht durch Schulden und Fördermittel finanziert ist. Jeder Fehlbetrag im Ergebnishaushalt verringert es. Ist es aufgebraucht, ist der Kreis überschuldet: Das Gesetz verbietet das und verlangt dann ein Konsolidierungskonzept.

### Auf einen Blick

Bis 2025 wuchs das Eigenkapital von 130,1 auf 168,5 Mio. EUR (S. 22). Ab 2026 plant der Kreis jedes Jahr Fehlbeträge zwischen 35,0 und 48,0 Mio. EUR (S. 120); das Eigenkapital sinkt dadurch auf 89,7 Mio. EUR Ende 2027 und 4,5 Mio. EUR Ende 2029 und ist 2030 aufgebraucht [R]. Der Vorbericht sagt dazu nur, das Eigenkapital werde sich „verringern“ (S. 94).

**Grafik (Atlas):** Säulen Eigenkapital 31.12. 2021–2030, Ist und Plan unterschieden, Nulllinie markiert, 2030 unter null als Überschuldung (Daten: `out/t10_atlas.json`, Schlüssel `eigenkapital`).

### Weitere Details

**Entwicklung** (Mio. EUR, 31.12.)

| | Ist 2021 | Ist 2022 | Ist 2023 | Ist 2024 | Ist 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Jahresergebnis | 5,8 | 5,4 | −1,2 | 5,5 | 28,7 | −38,1 | −35,0 | −40,5 | −44,7 | −48,0 |
| **Eigenkapital** [R ab 2026] | **130,1** | **135,5** | **134,3** | **139,8** | **168,5** | **124,7** | **89,7** | **49,2** | **4,5** | **−43,5** |
| Variante Hochrechnung 2026 [R] |  |  |  |  |  | 134,7 | 99,7 | 59,2 | 14,5 | −33,5 |
| darunter Rücklage aus der Eröffnungsbilanz | 48,1 | 48,1 | 48,1 | 48,1 | 48,1 |  |  |  |  |  |
| darunter Rücklage aus Überschüssen des ordentlichen Ergebnisses | 69,0 | 66,6 | 70,4 | 73,0 | 66,0 | | | | | |
| davon frei für den Haushaltsausgleich | 26,6 | 31,6 | 32,9 | 31,2 | 36,5 | 19,7 | | | | |
| davon gebunden (finanziertes Anlagevermögen) [R] | 42,4 | 35,0 | 37,5 | 41,8 | 29,5 | | | | | |
| darunter Rücklage aus außerordentlichen Überschüssen | 0,7 | 1,0 | 1,0 | 1,0 | 1,0 | | | | | |
| darunter Sonderrücklage | 6,5 | 14,4 | 16,0 | 12,2 | 24,6 | 2,2 | | | | |
| nachrichtlich: Sonderposten (kein Eigenkapital) | 128,1 | 134,8 | 137,6 | 171,9 |  |  |  |  |  |  |

Belege: Eigenkapital, Sonderrücklage und Jahresergebnis 2021–2025 S. 22, für 2021–2024 gleich der Bilanz (`JA2022` S. 10, `JA2024` S. 13); Rücklagen aus der Eröffnungsbilanz, aus ordentlichen und außerordentlichen Überschüssen sowie Sonderposten 2021–2024 aus der Bilanz (ebd.), 2025 aus S. 769 (Stand zu Beginn 2026); der frei verfügbare Teil der ordentlichen Rücklage steht nur auf S. 22, der Rest ist an finanziertes Anlagevermögen gebunden [R]. Die „darunter“-Zeilen und das Jahresergebnis ergeben zusammen das Eigenkapital [R]; Jahresergebnis 2026–2030 Ergebnisplan Zeile 22, S. 120; Rücklagen Ende 2026 S. 92. Der Jahresabschluss 2025 ist erstellt, aber noch nicht geprüft (S. 22).

- **Rechnung [R]:** Eigenkapital Ende 2025 (168.496,5 TEUR), vermindert um die Haushaltsreste 2025 (5.657,4 TEUR, S. 92) und die geplanten Jahresergebnisse. Das ist dieselbe Rechnung, mit der die Verwaltung die ordentliche Rücklage von 19,7 Mio. EUR zu Beginn 2027 herleitet (S. 92; bestätigt mit Mitteilung vom 07.12.2026).
- **Variante Hochrechnung 2026:** Die Verwaltung erwartet für 2026 eine Ergebnisverbesserung von ca. 10,0 Mio. EUR (S. 92; bekräftigt in der Mitteilung des Amts für Finanzwesen vom 07.12.2026). Dann bleiben Ende 2029 14,5 Mio. EUR; 2030 ist das Eigenkapital trotzdem aufgebraucht (−33,5 Mio. EUR) [R]. Ohne Abzug der Haushaltsreste wären es Ende 2029 10,2 und Ende 2030 −37,8 Mio. EUR [R].
- **Was zuerst verbraucht wird:** Frei für den Haushaltsausgleich ist nur die ordentliche Rücklage von 19,7 Mio. EUR zu Beginn 2027 (S. 92). Sie reicht nicht für den Fehlbetrag 2027 von 35,0 Mio. EUR; es fehlen 15,4 Mio. EUR [R]. Danach werden die Fehlbeträge vorgetragen (§ 24 Abs. 1 KomHVO) und zehren das übrige Eigenkapital auf: das Basis-Reinvermögen (Rücklage aus der Eröffnungsbilanz, 48,1 Mio. EUR) und die Rücklage, die an finanziertes Anlagevermögen gebunden ist (S. 769). Diese Teile stehen nicht für den Ausgleich zur Verfügung, zählen aber zum Eigenkapital; erst wenn auch sie aufgezehrt sind, ist der Kreis überschuldet.
- **Sonderposten** (2024: 171,9 Mio. EUR, `JA2024` S. 13) sind Fördermittel und Zuschüsse, die über die Nutzungsdauer aufgelöst werden. Sie stehen in der Bilanz als eigener Posten neben dem Eigenkapital und schützen nicht vor Überschuldung.
- **Rechtslage.** § 98 Abs. 5 KVG LSA: „Die Kommune darf sich nicht überschulden. Sie ist überschuldet, wenn nach der Haushaltsplanung das Eigenkapital im Haushaltsjahr aufgebraucht wird oder in der Vermögensrechnung ein ‚Nicht durch Eigenkapital gedeckter Fehlbetrag‘ auszuweisen ist.“ (R-Q01, S. 59). Bei Überschuldung ist ein Haushaltskonsolidierungskonzept aufzustellen, auch wenn der Haushaltsausgleich erreicht wird (§ 100 Abs. 4, S. 61). Fehlt Eigenkapital, wird auf der Aktivseite der Posten „Nicht durch Eigenkapital gedeckter Fehlbetrag“ ausgewiesen (§ 24 Abs. 2 KomHVO).
- **Einordnung [KI]:** Formal greift § 98 Abs. 5 mit dem Haushaltsplan, der den Verzehr für sein Haushaltsjahr ausweist, nach heutiger Planung also spätestens mit dem HH 2030; angelegt ist er schon in der Finanzplanung 2027. Der Abstand Ende 2029 ist klein: Fehlbeträge, die um wenige Mio. EUR höher ausfallen (z. B. durch die nicht veranschlagten Zinsen für Kassenkredite, V3), ziehen die Überschuldung auf 2029 vor. Umgekehrt fielen die Ist-Ergebnisse zuletzt besser aus als geplant: 2025 geplant 11,5 Mio. EUR Überschuss nach dem Nachtrag (S. 19), Ist 28,7 Mio. EUR (S. 22).

## 2 Faktencheck

| Aussage der Verwaltung | Zahlen im Plan | Bewertung |
|---|---|---|
| „Ab dem HHJ 2026 weist die mittelfristige Finanzplanung erhebliche Haushaltsfehlbeträge aus, so dass sich dadurch das Eigenkapital verringern wird.“ (S. 94) | Fehlbeträge 2026–2030 206,3 Mio. EUR (S. 120) gegen Eigenkapital 168,5 Mio. EUR Ende 2025 (S. 22). | Stimmt, ist aber zu schwach: Nach der eigenen Planung ist das Eigenkapital 2030 aufgebraucht [R]. |
| Haushaltsausgleich mit Rücklage „ab dem HHJ 2028 nicht mehr gegeben“ (S. 94) | Ordentliche Rücklage 19,7 Mio. EUR gegen Fehlbetrag 2027 35,0 Mio. EUR (S. 92, S. 120). | Zu spät angesetzt: Rechnerisch reicht die Rücklage schon 2027 nicht [R]; die Verwaltung räumt ein, dass sich für 2027 „kein Haushaltsausgleich darstellen“ lässt (Mitteilung 07.12.2026). |

