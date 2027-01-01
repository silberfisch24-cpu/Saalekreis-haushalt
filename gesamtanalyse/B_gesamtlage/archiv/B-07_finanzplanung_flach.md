---
id: B-07
teil: B
titel: Finanzplanung zu flach und wandernd
status: Entwurf
ampel: gelb
massstab: [GG1, GG6]
quellenstand: original
---

## Kernaussage

Die Finanzplanung schreibt die großen Aufwandsblöcke zu flach fort: Personal wuchs 2020–2025 um 5,9 % im Jahr, die Finanzplanung rechnet mit gut 2 %; der Jugend-Zuschuss wuchs um 7,5 %, der Plan 2027 rechnet mit 4,7 %[^q1] [R]. Deshalb wandert dasselbe Jahr von Plan zu Plan: Das Defizit 2027 erwarteten die Pläne 2024 und 2025 mit 16,9 und 15,8, der Plan 2026 mit 39,7 und der Plan 2027 mit 35,0 Mio. EUR[^q2].

![Dasselbe Jahr 2027 erwarteten vier Pläne mit 16 bis 40 Mio. EUR Defizit](../grafiken/B-07_1.svg)[^q3]

## Befund

- Drei Jahre im Voraus lagen die Aufwendungen im Mittel 56,8 und die Erträge 73,6 Mio. EUR unter dem späteren Ist[^q4] [R]; im Ergebnis hoben sich die Fehler bis 2024 weitgehend auf.
- Mit dem Ist-Wachstum fortgeschrieben fehlen 2030 zusätzlich rund 10 Mio. EUR beim Personal und 7 Mio. EUR bei der Jugend [R] (T15, Szenario Ansatz 2027 mit Ist-Wachstum).
- Die Kreisumlage 2028 setzt der Plan mit 116,0 Mio. EUR an[^q5]; die Verwaltung nennt selbst einen möglichen Rückgang um 18 Mio. EUR durch Leuna, eingeplant sind 7,7 Mio. EUR (Antwort Amt für Finanzwesen 07.12.2026)[^q5] [R]. Vertiefung in Teil C.

## Fragen an die Verwaltung

1. Mit welchen Steigerungsraten rechnet die Finanzplanung 2028–2030 je Aufwandsart, und warum liegen sie unter dem Trend 2020–2025?
2. Wird die Finanzplanung zum Haushalt 2028 auf Ist-Trends und eine gemeindescharfe Kreisumlage umgestellt?

## Chancen (Best Case)

- Ehrlich fortgeschrieben (GG1, Preis und Menge getrennt nach GG6 in [Teil 0](../0_massstab/MASSSTAB.md)) zeigt die Finanzplanung den Konsolidierungsbedarf früh und vermeidet den Sprung, wie er mit dem Plan 2026 kam [KI].

[^q1]: T15 L5.
[^q2]: T9 A5.
[^q3]: T9 A5 Abschnitt 3: REG_2024_Beschluss_HH_Plan_Kurzfassung S. 116, REG_2025_Beschluss_HH_Plan_Teil_I S. 122, HH2026_T1 S. 128, HH2027_T1 S. 120.
[^q4]: T15 L2.
[^q5]: S. 765.

<details><summary>Weitere Details</summary>

### Rechenweg

- Wachstum je Jahr als geometrisches Mittel; Personalaufwand 55,3 (2020) → 73,8 Mio. EUR (2025) (HH2022_HP S. 112; HH2027_T1 S. 120) [R]; Finanzplanungs-Wachstum vom Ansatz bis zum dritten Planjahr (T15 L5, `out/ketten_gesamt_th.csv`).
- Prognosefehler: Planwert für ein Zieljahr gegen Ist, je Vorlauf (T15 L2, `out/l2_prognosefehler.csv`) [R].
- Kreisumlage: 123,7 (2027) → 116,0 Mio. EUR (2028), S. 765 [R].

### Belege

- T15 `analysen/langfristlinien/BERICHT.md` Abschnitt 2, `out/TABELLEN.md` L2/L5; T9 A5 Abschnitt 3; HH2027_T1 S. 120, 765; Antwort Amt für Finanzwesen 07.12.2026.

</details>
