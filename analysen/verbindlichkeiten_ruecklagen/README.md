# T10 – Verbindlichkeiten, Rücklagen und Sondervermögen (HH 2027)

Erzeugt mit `python3 -I analysen/verbindlichkeiten_ruecklagen/erzeuge_t10.py` (liest `db/haushalt.sqlite` nur lesend), die Vorjahrespläne 2024–2026 (`db/haushalt_2026.sqlite`, PDFs 2024/2025) und die Jahresabschlüsse 2023/2024 (PDF). Planstand Vorlage.

| Datei | Inhalt |
|---|---|
| `V1_VERBINDLICHKEITEN_RUECKLAGEN.md` | Kreditschulden 2021–2030, Verbindlichkeiten (S. 768), ordentliche Rücklage (S. 92 gilt, S. 769 fehlerhaft), Sonderrücklage, Kassenlage, Faktencheck |
| `V2_SONDERVERMOEGEN.md` | Sondervermögen Infrastruktur, Maßnahmen, Prüfung der These, Faktencheck, Vorjahresmodell |
| `V3_SCHULDENDIENST_VE.md` | Tilgung, Zinsen 2021–2030 (Summe 2027–2030, Kassenkredite) und Verpflichtungsermächtigungen 2022–2027 |
| `V4_EIGENKAPITAL.md` | Eigenkapital 2021–2030 und Überschuldung nach § 98 Abs. 5 KVG LSA |
| `out/sv_massnahmen.csv` | Maßnahmen mit Sondervermögen je Jahr (Anlage 3) |
| `out/vorjahresvergleich_modell.csv` | Vorjahresabgleich der Maßnahmen mit den Plänen 2024–2026 und dem 1. Nachtrag 2026 |
| `out/pruefungen.txt` | Abstimmungen und Textbelege |
| `out/t10_atlas.json` | Kernaussagen für den Haushaltsatlas |

Verweise: T9 A1 (Defizit, Rücklage), T9 A2 (Liquidität), T7 (Kreisumlage), `docs/06_RECHTSGRUNDLAGEN.md`.

## Kernaussagen

**V1:** Die Kreditschulden des Landkreises sinken bis Ende 2026 auf 38,9 Mio. EUR und steigen dann nach Plan bis 2030 auf 69,3 Mio. EUR, also um 27,2 Mio. EUR gegenüber Ende 2025; der Höchststand liegt 2029 bei 72,8 Mio. EUR [R] (S. 36, S. 94). Zusätzlich rechnet der Plan ab 2028 mit Kassenkrediten, weil der Finanzmittelbestand bis 2030 auf −85,1 Mio. EUR fällt (S. 122). Beide Rücklagen sind Ende 2026 nahezu verbraucht: Die Sonderrücklage für Investitionen sinkt von 24,6 auf 2,2 Mio. EUR, weil sie die aus 2025 übertragenen Investitionen bezahlt (S. 92). Für die ordentliche Rücklage zu Beginn 2027 gilt 19.666,1 TEUR (S. 92); der Wert 24.600,0 TEUR auf S. 769 ist nach Auskunft der Verwaltung vom 07.12.2026 fehlerhaft und wird korrigiert. Die Jahresabschlüsse 2023 und 2024 zeigen, woher der Kreis kommt: Die Investitionskredite lagen laut Bilanz Ende 2022 bis 2024 stabil bei 44,0, 44,9 und 43,2 Mio. EUR, die frei verfügbare ordentliche Rücklage zwischen 31,2 und 32,9 Mio. EUR, Kassenkredite gab es nicht (`JA2023` S. 13, 24, `JA2024` S. 13, 26). Bis 2030 steigen die Schulden damit auf mehr als das Anderthalbfache des Standes von 2024, und die Rücklage, die 2022 bis 2025 bei rund 31 bis 36 Mio. EUR lag, ist 2026 weitgehend aufgebraucht [R].

**V2:** Der Landkreis erhält 56,7 Mio. EUR aus dem Infrastruktur-Sondervermögen des Bundes; im Investitionsprogramm 2026–2030 sind davon 32,9 Mio. EUR eingeplant, 23,8 Mio. EUR sind noch frei [R] (S. 94, Anlage 3 S. 106–112). Insgesamt erhalten 13 Maßnahmen Mittel aus dem Sondervermögen: 12 aus dem Bundesanteil des Kreises, eine (Hallenbeleuchtung Landsberg, 7,7 TEUR) aus dem Landesarm (S. 109). Der Abgleich mit den Haushalten 2024 bis 2026 bestätigt den ersten Teil von Christians These weitgehend: 12 der 13 Maßnahmen standen schon in früheren Plänen. 7 davon waren im Haushalt 2026 für 2025 bis 2029 als Investitionen ohne Bundesmittel mit zusammen 23.783,0 TEUR veranschlagt, also aus eigenen Mitteln oder Krediten [R]; jetzt trägt das Sondervermögen dort 29.983,0 TEUR. Die Straßenmaßnahmen standen vorher überwiegend als kleinere Erhaltungsansätze im Ergebnishaushalt. Bei Leuna, Wallwitz und Wettin decken die Bundesmittel zusätzlich Haushaltsreste und Zahlungen aus 2025 von zusammen 1.822,0 TEUR [R]. Mit dem Nachtrag 2026, der das Sondervermögen einführte, sank die Kreditaufnahme 2026 um 9,6 Mio. EUR (S. 22). Dass dadurch Sozialausgaben finanziert werden, steht in keinem Dokument; der Weg dahin läuft über die gemeinsame Kasse und ist nur mittelbar zu zeigen.

**V3:** Für Zinsen auf seine Investitionskredite plant der Landkreis 2027 bis 2030 zusammen **7,1 Mio. EUR**; der Jahresbetrag steigt von 0,85 Mio. EUR (2027) auf 2,30 Mio. EUR (2030) (S. 767). Die Tilgung wächst nur leicht auf 3,30 bis 4,35 Mio. EUR im Jahr; weil der Kreis 2027 bis 2030 dreimal so viel neue Kredite aufnimmt (46,0 Mio. EUR) wie er tilgt (15,5 Mio. EUR), steigen die Schulden bis 2030 auf 69,3 Mio. EUR [R]. Zinsen für die ab 2028 erwarteten Kassenkredite sind nicht veranschlagt; je Prozentpunkt Zins kämen 2028 bis 2030 rund 0,9 Mio. EUR hinzu [M]. Mit dem HH 2027 sollen Verpflichtungsermächtigungen von 34,1 Mio. EUR beschlossen werden; sie binden 2028 bereits 25,7 Mio. EUR, 59 % der für 2028 geplanten Investitionsauszahlungen [R] (S. 124, S. 121). Dieselben Großprojekte stehen seit 2025 Jahr für Jahr mit neuen VE im Plan, allen voran die Sekundarschule Leuna.

**V4:** Nach dem Haushaltsentwurf ist das Eigenkapital des Landkreises **im Jahr 2030 aufgebraucht**; damit wäre der Kreis 2030 überschuldet im Sinne von § 98 Abs. 5 KVG LSA [R]. Die geplanten Fehlbeträge 2026 bis 2030 von zusammen 206,3 Mio. EUR (S. 120) zehren das Eigenkapital von 168,5 Mio. EUR Ende 2025 (S. 22) auf; Ende 2029 bleiben nur 4,5 Mio. EUR, Ende 2030 fehlen 43,5 Mio. EUR [R]. Auch mit der von der Verwaltung erwarteten Verbesserung 2026 um 10 Mio. EUR (S. 92) tritt die Überschuldung 2030 ein.

