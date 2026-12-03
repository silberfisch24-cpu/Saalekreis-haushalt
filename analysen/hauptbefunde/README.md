# Hauptbefunde HH 2027 – Vertiefung auf Gesamtebene (T9)

> **Thread T9** · erzeugt mit `python3 -I analysen/hauptbefunde/erzeuge_hauptbefunde.py` aus `db/haushalt.sqlite` (SHA-256 eb99cf37294d…). HH 2027, Planstand **Vorlage** (BV 062/2026, Kreistag 09.12.2026). Vorjahre (E-007, Nachtschicht 03.12.2026): Vergleichsspalten aus HH 2025 (`HH2025_T1`, Beschluss) und HH 2026 (`HH2026_T1`, Beschluss), Jahresabschlüsse 2023/2024 (`REG_2023_JA_…`, `REG_2024_JA_…`).
>
> **Belege:** „S.“ = PDF-Seite in `HH2027_T1` (Haushaltsplan Teil I); andere Dokumente mit Kennung. **Kennzeichnung:** ohne Zusatz = Fakt aus dem Plan · **[R]** = Rechnung aus Planzahlen · **[E]** = Einstufung T5 · **[KI]** = Einschätzung der KI, keine Feststellung und keine politische Bewertung. Rechtsnormen nach `docs/06_RECHTSGRUNDLAGEN.md` (Abschnitt in Klammern).

Analysen zu den Hauptbefunden aus dem Gesamtbericht (T8, „Auf einen Blick“). Jede beginnt mit einer Kernaussage, dann Zahlen mit Seitenbeleg, Treiber, Rechtsrahmen und getrennt die Einschätzung der KI.

| Analyse | Kernaussage |
|---|---|
| [A1 Defizit und Haushaltsausgleich](A1_DEFIZIT_HAUSHALTSAUSGLEICH.md) | Defizit 2027 35,0 Mio. EUR, Rücklage 19,7 Mio. EUR: es fehlen 15,4 Mio. EUR; ab 2028 keine Rücklage, Eigenkapital rechnerisch bis 2030 aufgezehrt; kein Konsolidierungskonzept. |
| [A2 Liquidität](A2_LIQUIDITAET.md) | Bestand sinkt von 109,2 Mio. EUR (Ende 2025) auf −85,1 Mio. EUR (Ende 2030), zu 92 % durch laufende Defizite; ab 2028 Kassenkredite für laufende Ausgaben. |
| [A3 Ansätze vs. Ist 2025](A3_ANSAETZE_VS_IST.md) | Ist besser als Plan (2025: +17,2 Mio. EUR); 26 Produkte planen zusammen 41,7 Mio. EUR mehr Zuschuss als das Ist 2025. |
| [A4 Mittelabfluss](A4_MITTELABFLUSS.md) | Seit 2019 fließt höchstens rund die Hälfte der verfügbaren Investitionsmittel ab, 2025 nur 14 %; Übertrag nach 2026 51,3 Mio. EUR. Eigener Generator `erzeuge_a4_mittelabfluss.py` mit Zeitreihe 2019–2027. |
| [A5 Treffsicherheit der Planung](A5_TREFFSICHERHEIT.md) | Das bereinigte Ist lag 2019–2025 jedes Jahr über der Satzung, im Mittel um 9,5 Mio. EUR; die Liquiditätsprognosen lagen noch weiter daneben (Ende 2025: Ist 109,2 Mio. EUR statt erwarteter 30–38 Mio. EUR). Eigener Generator `erzeuge_a5_treffsicherheit.py`. |
| [Zeitreihen: Prioritäten](Z_ZEITREIHEN_PRIORITAETEN.md) | Vorschlag, wo Vorjahresreihen am meisten bringen: 1 Mittelabfluss, 2 Treffsicherheit der Planung, 3 Personal/Stellenplan. |

**Zuordnung zu T8 „Auf einen Blick“:** Nr. 1 Defizit und Nr. 2 Rücklage: A1 · Nr. 3 Liquidität und Nr. 6 Investitionen/Kredite: A2 · Nr. 4 Teilhaushalte: A1 Abschnitt 2, Vertiefung T3 (Jugend), T4 (Personal) · Nr. 5 Kreisumlage: T7 · Nr. 7 Musterprüfung: A3.

**Dateien:** `erzeuge_hauptbefunde.py` (Generator) · `out/pruefungen.txt` (Abstimmungen und Textbelege) · `out/ansaetze_vs_ist.csv` · `out/hauptbefunde_atlas.json` (Kernaussagen für den Haushaltsatlas).

**Grenzen:** Plan 2027 mit Vergleichsspalten, Vergleichsspalten der Pläne 2025 und 2026, Vorberichte 2020–2027 und Jahresabschlüsse 2023/2024. Plan-Ist je Produkt nur für 2024 und 2025; Jahresabschlüsse vor 2023 liegen nicht im Repo. Rechnungen [R] sind einfache Rechnungen aus Planzahlen, keine Prognosen.
