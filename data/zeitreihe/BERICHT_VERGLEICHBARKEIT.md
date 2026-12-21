# Vergleichbarkeit der Haushaltsjahre 2019–2027 (Stand 21.12.2026, T2)

**Kernaussage:** Nach dieser Aufbereitung liegen für 2020 bis 2027 je Produkt Ansatz, Ist (2018–2025), Stellen und
Kennzahlen vor, alle Jahre auf die 147 Produkte 2027 übergeleitet. Gleichwertig ist der Stand bis auf drei gekennzeichnete
Unterschiede: das Ist 2019/2020 je Produkt ist vorläufig (aus Entwürfen, vor dem Jahresabschluss), Produktwerte 2021/2022
stammen aus Entwürfen bzw. Vorjahresspalten, und Kennzahlen sind in keinem Jahr unabhängig geprüft.

## Was neu erfasst ist

| Baustein | Jahre | Quelle | Prüfung |
|---|---|---|---|
| Ist je Produkt (vorläufig) | 2020 | Entwurf HH 2022 (`HH2022_E`, S. 261–709), Spalte Ergebnis 2020 | Σ Sachkonten = Produkt (892 Summen), Σ Produkte = Beschluss-Gesamtplan HH2022_HP S. 112 (Z. 9/17/18 exakt) |
| Ansatz je Produkt | 2021 | Entwurf HH 2022, Vorjahresspalte Ansatz 2021 | Σ Produkte je Teilhaushalt = Beschluss HH2021_T1: 250 von 250 Summen; Gesamt = HH2022_HP |
| Teilfinanzpläne je Teilhaushalt | 2023 | HH2023_HP, Bildseiten 263 … 725, Texterkennung | 1.920 von 1.920 Zellen geprüft (Zeilenidentität und/oder Σ TH = Gesamtfinanzplan, Spalte 2022 auch gegen HH 2022) |
| Gesamtfinanzplan, Restlücken | 2023 | Σ der geprüften Teilfinanzpläne | 21 Zellen, davon 14 gleich dem OCR-Wert der Gesamtseite, 7 berechnet; verbleibend 3 Lücken (Z. 28–30, Finanzplanung 2026) |
| Stellen je Produkt | 2020–2023 | Teilstellenpläne „Anlage zum Teilplan“ (HH2020_HP, HH2021_T1, HH2022_HP, HH2023_HP) | s. unten |
| Kennzahlen/Mengen | 2020–2023 | Produktblätter HH2020_HP, HH2021_E, HH2022_E, HH2023_HP | wie 2024–2027 „nicht freigegeben“ (nicht unabhängig geprüft) |
| Zuschnitt 2027 | 2018–2027 | `ueberleitung_produkte_2027.csv`, `ist_produkt_2027.csv`, `ansatz_produkt_2027.csv` | Ist: Σ je Jahr ohne Verlust; Ansatz: Σ Produkte = Gesamtergebnisplan des Jahres (24 Prüfungen) |

## Prüfergebnisse im Einzelnen

**Ist 2020 je Produkt.** Σ der 137 Produkte = Gesamtergebnisplan Beschluss 2022, Spalte Ergebnis 2020: Erträge
358.547.378,76 €, Aufwendungen 347.814.115,67 €, ordentliches Ergebnis 10.733.263,09 € (HH2022_HP S. 112). Der
Jahresabschluss 2020 weist 10.449.415,12 € aus (REG_2020_2021_JA_Jahresabschluss S. 55); deshalb „vorläufig“.
Im Entwurf steht der ÖPNV (Produkt 54711) noch im Teilhaushalt 04, im Beschluss in 06 (HH2022_HP S. 45); die
Vorjahresspalte des Beschlusses weicht darum in TH 04/06 vom Entwurf ab (24 Zeilen), die Gesamtsumme nicht.
Der Entwurf druckt die Budgetebene nur für Teilhaushalt 05 (übrige Seiten Grafik); Σ Produkte = Budget dort ohne Abweichung (25 Summen). Übernommen sind nur Produkt- und Kontoebene, Teilhaushalte gelten aus dem Beschluss.

**Teilfinanzpläne 2023** (`scripts/ocr_teilfinanzplaene_2023.py`, Protokoll `data/hh2023/ocr_teilfinanzplaene.csv`,
Summenprobe `data/hh2023/summenprobe_teilfinanzplaene.csv`): Tabellengitter aus dem Seitenbild, je Wertspalte ein
Streifen, tesseract. 1.920 Zellen (10 TH × 32 Zeilen × 6 Spalten), alle geprüft; 5 davon durch Rechnung korrigiert und
durch Σ TH = Gesamt bestätigt (3 × verlorenes Minuszeichen, 2 × unlesbar). Σ TH = Gesamtfinanzplan: 117 Vergleiche
stimmen, 0 Abweichungen. Die Spalte Ansatz 2022 weicht in 29 von 320 Zellen vom HH 2022 ab (TH 01/04/05: Umgliederung
im Plan 2023, Summe gleich). Plausibilität 2023, Finanzplan-Identitäten: 419 geprüft, 1 Restbefund (Z. 28 2026, Lücke).

**Stellen je Produkt** (Soll des Planjahres, Σ Teilstellenpläne):

| Jahr | Produkte | Σ Teilpläne | Gesamtstellenplan | Folgeplan-Vorjahresspalte, gleiche Produkte | Abgleich T25 (Textfassung) |
|---|---|---|---|---|---|
| 2020 | 122 | 912,59 − S. 151 | – | 95 von 119 | 121 von 122 gleich |
| 2021 | 124 | 909,69 | 906,141 (lt. Vorjahresspalte 2022) | 61 von 121 | Entwurf: 118 von 124 |
| 2022 | 125 | 932,191 | 924,191 + 8 Sondervermögen = 932,191 | 93 von 124 | – |
| 2023 | 128 | 939,149 | 939,146 | 87 von 127 | – |

Die Vorjahresspalten der Folgepläne ordnen Stellen anders zu (Umsetzungen zwischen Produkten); Summen bleiben gleich.
2020: S. 151 hat keinen Produktkopf (Stellen Brandschutz/Leitstelle), nicht zugeordnet und nicht übernommen.
2021: die Teilstellenpläne des Beschlusses summieren sich auf 3,55 Stellen mehr als der Gesamtstellenplan (Quellbefund).

**Kennzahlen/Mengen:** 2020: 2.599 Werte (94 Produkte), 2021 Entwurf: 2.587, 2022 Entwurf: 2.776, 2023: 2.858;
nicht lesbare Werte protokolliert (`kennzahlen_verworfen.csv`). Gegenprobe Spaltenzuordnung: Ansatz 2023 der Kennzahlen
gleich Vorjahresspalte 2024 in 383 von 452 Fällen; die übrigen sind fortgeschriebene Planwerte, keine Spaltenverschiebung.

## Was nicht gleichwertig ist

- Ist 2019 und 2020 je Produkt: vorläufig (Entwurf vor Jahresabschluss); gesamt/Teilhaushalt gilt der Jahresabschluss.
- Ist 2025: vorläufig, Jahresabschluss 2025 unveröffentlicht.
- Plan 2024: Teilfinanzpläne im Plan 2024 nicht gedruckt; Ansatz 2024 je TH aus der Vorjahresspalte HH 2025.
- Plan 2020: Produktwerte aus dem Druckstand vor den Änderungen des Kreisausschusses; der 1. Nachtrag 2020 ist nur
  gesamt/TH erfasst.
- 2019: kein Plan erfasst (nur Ist über JA 2019 und Entwurf HH 2021).

## Reproduktion

`python3 -I scripts/uebernahme_vorjahre.py <ex>` (Extraktoraufrufe im Kopf des Skripts), `python3 -I scripts/ocr_teilfinanzplaene_2023.py`,
`python3 -I scripts/extract_2023.py`, `python3 -I scripts/build_db.py 2020 … 2023`, `python3 -I scripts/ueberleitung_produkte.py`,
`python3 -I tests/plausi_vorjahre.py <jahr>`.
