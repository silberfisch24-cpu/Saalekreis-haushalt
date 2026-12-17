---
id: A-03
teil: A
titel: Fehler und Widersprüche im Planwerk
status: Entwurf
ampel: gelb
massstab: [GG1, GG9]
quellenstand: original
---

## Kernaussage

Die Zahlen des Planwerks sind in sich stimmig: 50.022 Werte des Ergebnis- und Finanzplans 2027 wurden ohne Abweichung nachgerechnet (P, Prüfbericht HH 2027). Fehler stecken in Nebenrechnungen, Kennzahlen und Texten, darunter eine falsche Rücklage auf S. 769 und zwei verschiedene Bestände für Ende 2023. Für die Gesamtanalyse gilt: Tabelle vor Text, Grundzahl vor Kennzahl, Jahresabschluss vor Folgeplan.

## Befund

- Rücklage zu Beginn 2027: S. 92 nennt 19,7, S. 769 24,6 Mio. EUR; nach Auskunft der Verwaltung ist S. 769 fehlerhaft und wird korrigiert (Antwort Amt für Finanzwesen 07.12.2026)[^q1]. Die Vorlage nennt 19,6 Mio. EUR „gemäß Jahresabschluss 2025“[^q2].
- Finanzmittelbestand Ende 2023: Plan 2025 35,9 Mio. EUR, Jahresabschluss 40,8 Mio. EUR[^q3]; Klinikum-Zuschuss 2025: Plan 2026 „4,5 Mio. gewährt“, Ist-Konto 2,0 Mio. EUR[^q4].
- Druckfehler in Kennzahlen: Unterhaltung je Straßenkilometer 163.224,96 statt 13.224,96 EUR[^q5], Klassenstärke 36,34 statt 24,05[^q6], Bestand 2030 im Text 85.098,6 statt 85.128,6 TEUR[^q7]; Kinder mit Erstattung von Elternbeiträgen 2029/2030: 1.400[^q8] gegen 1.350[^q9].

## Fragen an die Verwaltung

1. Wie erklärt sich der Unterschied von 4,9 Mio. EUR [R] beim Finanzmittelbestand Ende 2023 zwischen Plan 2025 und Jahresabschluss?
2. Werden die Kennzahlen der Produktblätter künftig aus den Grundzahlen automatisch berechnet?

## Chancen (Best Case)

- Eine maschinelle Plausibilitätsprüfung vor Druck (Summen, Kennzahlen aus Grundzahlen) vermeidet solche Fehler; das Projekt hat sie bereits (`scripts/pruefen.py`) und kann sie anbieten [KI] (GG9 in [Teil 0](../0_massstab/MASSSTAB.md)).

[^q1]: HH2027_T1 S. 92, 769.
[^q2]: HH2027_VORLAGE S. 1.
[^q3]: REG_2025_Beschluss_HH_Plan_Teil_I S. 30; REG_2023_JA_Jahresabschluss S. 86.
[^q4]: HH2026_T1 S. 39; HH2027_T1 S. 301.
[^q5]: REG_2025_Beschluss_HH_Plan_Teil_I S. 742.
[^q6]: REG_2025_Beschluss_HH_Plan_Teil_I S. 399.
[^q7]: REG_2025_Beschluss_HH_Plan_Teil_I S. 35, 122.
[^q8]: REG_2025_Beschluss_HH_Plan_Teil_I S. 628.
[^q9]: REG_2025_Beschluss_HH_Plan_Teil_I S. 76.

<details><summary>Weitere Details</summary>

### Rechenweg

- Finanzmittelbestand Ende 2023: 40,8 − 35,9 = 4,9 Mio. EUR [R] (T9 A5 Abschnitt 2).

### Weitere Quellbefunde

- HH 2027: Zuschüsse Anl. 1 S. 96 doppelt gezählt (7.276.600 statt 3.590.950 EUR), Tiefbau Anl. 2/3 S. 103–112 mit Maßnahmenummer der Nachbarzeile, ÖGD 27.300 EUR doppelt (S. 97); UMA S. 649 gerechnet 5.704, gedruckt 4.704 EUR (P, Inventar G5 1.2; `docs/05_OFFENE_PUNKTE.md` P-15 bis P-18).
- Vorjahre: HH-Plan 2020 ist ein Druckstand vor den letzten Änderungen (510.000 EUR, `data/hh2020/BERICHT_HH2020_2021.md` Befund 1); Ist 2019 im Plan 2021 und Ist 2020 im Plan 2022 vorläufig, abweichend vom Jahresabschluss; Entwurf 2021 mit Quellfehler bei der Bewirtschaftung der Schulen 2019 (`data/texte/README_2021.md`); JA 2023 Anlage 5 S. 44: gedruckte Summe 1.690.515,77 EUR passt nicht zu den Maßnahmen (8.518.149,23 EUR) (`data/ja/README.md`).
- Einwohner 2022 und 2023 in allen Plänen gleich 183.974 (HH2027_T1 S. 36; T9 A5).

### Belege

- `docs/pruefung/PRUEFBERICHT_HH2027.md`, `docs/05_OFFENE_PUNKTE.md`, `tests/bekannte_befunde.csv`, T9 A1/A2/A5, T10 V1, T15 Abschnitt 8.

</details>
