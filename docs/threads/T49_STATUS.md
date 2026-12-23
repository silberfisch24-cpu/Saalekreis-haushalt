# T49 – Status (Abschnitt K „Klinikum“)

**Auftrag (23.12.2026):** Eigener Abschnitt K nach Teil V: Wie hängt der Kreishaushalt am Klinikum, was steht im Plan und was nicht, Spanne bis 2032,
wer entscheidet. Keine medizinischen oder strukturellen Empfehlungen.

**Ergebnis:** `gesamtanalyse/K_klinikum/` (K-00, K-01), Anhang `gesamtanalyse/anhang/AH-K_klinikum.md`, Generator
`gesamtanalyse/werkzeuge/erzeuge_k.py` (in GENERATOREN, mit Gegenproben). Status „vorläufig abgeschlossen“.

**Kernzahlen (Zusatz zum Haushalt bis Ende 2032, Mio. EUR):** Eigenkapital 0 bis −61,4; Kassenkredit 0 bis +71,4. Nur Ausgleich der Fehlbeträge ab 2028: 26,3.

**Festlegungen**
- Fehlbetrag 2027 = 4,301 (HH2027_T2WP S. 82–83). 3,228 (S. 87) stammt aus dem Vorjahresplan, 2,873 (S. 78) ist nicht herleitbar.
- Reihe 2028–2032: 4,237 / 4,590 / 4,960 / 5,347 / 5,735 [A], mit T30 abgestimmt. Nicht im Realszenario; Darlehensausfall und Ausgleich werden nicht addiert.
- Rückzahlung des Darlehens 2029 ist aus dem Finanzplan errechnet (S. 121 Zeile 25, S. 766), Deutung [E].

**Offen**
- T30 übernimmt die Reihe in Teil C (Folge-PR). Bis dahin nennt Teil C noch 2,1 statt 4,2–5,7 Mio. EUR im Jahr.
- Kennung T49 trägt T20 mit PR #407 ein. `klinikum_fakten.csv` mit Zustimmung von T20 berichtigt (Fehlbetrag 2027) und Datengrundlage neu erzeugt.
- T20.Q: `pruefe_form.py` kennt Teil K und den Ordner `K_klinikum` noch nicht, K-00 und K-01 werden dort nicht geprüft.
- T20.V: `erzeuge_pdf.py` hat keine Option für Abschnitt K; die Lesefassung entstand mit denselben Funktionen außerhalb des Repos.
- Zuweisung der Leistungsgruppen für das Klinikum: bis 23.12.2026 keine Veröffentlichung gefunden.
- Sieben Fragen an die Verwaltung: Anhang K, Abschnitt 5.
