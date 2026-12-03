# T10 – Verbindlichkeiten, Rücklagen und Sondervermögen (HH 2027)

Erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` (liest `db/haushalt.sqlite` nur lesend). Planstand Vorlage, keine Vorjahresdaten (E-007).

| Datei | Inhalt |
|---|---|
| `V1_VERBINDLICHKEITEN_RUECKLAGEN.md` | Kreditschulden 2021–2030, Verbindlichkeiten (S. 768), ordentliche Rücklage (Widerspruch S. 92/S. 769), Sonderrücklage, Kassenlage, Faktencheck |
| `V2_SONDERVERMOEGEN.md` | Sondervermögen Infrastruktur, Maßnahmen, Prüfung der These, Faktencheck, Vorjahresmodell |
| `out/sv_massnahmen.csv` | Maßnahmen mit Sondervermögen je Jahr (Anlage 3) |
| `out/vorjahresvergleich_modell.csv` | leeres Vergleichsmodell für die Pläne 2024–2026 |
| `out/pruefungen.txt` | Abstimmungen und Textbelege |
| `out/t10_atlas.json` | Kernaussagen für den Haushaltsatlas |

Verweise: T9 A1 (Defizit, Rücklage), T9 A2 (Liquidität), T7 (Kreisumlage), `docs/06_RECHTSGRUNDLAGEN.md`.

## Kernaussagen

**V1:** Die Kreditschulden des Landkreises sinken bis Ende 2026 auf 38,9 Mio. EUR und steigen dann nach Plan bis 2030 auf 69,3 Mio. EUR, also um 27,2 Mio. EUR gegenüber Ende 2025; der Höchststand liegt 2029 bei 72,8 Mio. EUR [R] (S. 36, S. 94). Zusätzlich rechnet der Plan ab 2028 mit Kassenkrediten, weil der Finanzmittelbestand bis 2030 auf −85,1 Mio. EUR fällt (S. 122). Beide Rücklagen sind Ende 2026 nahezu verbraucht: Die Sonderrücklage für Investitionen sinkt von 24,6 auf 2,2 Mio. EUR, weil sie die aus 2025 übertragenen Investitionen bezahlt (S. 92). Für die ordentliche Rücklage nennt der Plan zwei verschiedene Stände zum Jahresbeginn 2027, 19.666,1 TEUR (S. 92) und 24.600,0 TEUR (S. 769); die Differenz von 4.933,9 TEUR ist ungeklärt.

**V2:** Der Landkreis erhält 56,7 Mio. EUR aus dem Infrastruktur-Sondervermögen des Bundes; im Investitionsprogramm 2026–2030 sind davon 32,9 Mio. EUR für 12 Maßnahmen eingeplant, 23,8 Mio. EUR sind noch frei [R] (S. 94, Anlage 3 S. 106–112). Der Plan belegt einen Teil von Christians These: Mindestens 3 Maßnahmen führen laut Plan schon vor 2026 Kosten, bei 2 davon decken die Bundesmittel auch vorher veranschlagte Kosten von zusammen 1.450,0 TEUR [R], und bei 5 Maßnahmen trägt das Sondervermögen die gesamten Kosten. Mit dem Nachtrag 2026, der die ersten Straßenbaumaßnahmen aus dem Sondervermögen brachte, sank die Kreditaufnahme 2026 um 9,6 Mio. EUR (S. 21–22, S. 110–112); einen ausdrücklichen Zusammenhang nennt der Vorbericht nicht. Dass dadurch Sozialausgaben finanziert werden, steht so in keinem Dokument; der Weg dahin läuft über die gemeinsame Kasse und ist nur mittelbar zu zeigen. Ob die Maßnahmen schon in früheren Plänen standen, lässt sich erst mit den Vorjahres-PDFs prüfen.

