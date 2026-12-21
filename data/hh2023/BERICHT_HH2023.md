# Haushalt 2023 – Erfassung Ergebnisplan (Gesamt, Teilhaushalte, Produkte, Konten)

Stand 16.12.2026 · Freigabe Christian 16.12.2026 · Quelle `HH2023_HP` (raw/pdf/2023_Beschluss_HH-Plan.pdf, BV 446/2023)

## Kernaussage
Der Ergebnisplan 2023 ist vollständig erfasst und gegen vier unabhängige Quellen geprüft; alle Prüfungen bestehen.
Der Gesamtfinanzplan 2023 ist zu 85 % erfasst: Spalte Ansatz 2023 vollständig aus dem Folgeplan HH 2024 (Textebene),
die übrigen Spalten per Texterkennung – übernommen nur Werte, die eine Prüfung bestehen (153 von 180 Zellen).
Die Teilfinanzpläne je Teilhaushalt sind seit 21.12.2026 per Texterkennung vollständig erfasst und geprüft (1.920 Zellen, s. unten); damit sind 177 von 180 Zellen des Gesamtfinanzplans belegt.

## Bildseiten (keine Textebene)
| Inhalt | Seiten |
|---|---|
| Gesamtergebnisplan | 106 |
| Gesamtfinanzplan | 107–108 |
| Teilergebnisplan / Teilfinanzplan A je TH | 01: 262/263 · 02: 284/285 · 03: 320/321 · 04: 350/351 · 05: 488/489 · 06: 518/519 · 07: 601/602 · 08: 646/647 · 09: 679/680 · 10: 724/725 |

## Was erfasst ist (`db/haushalt_2023.sqlite`)
- **Produkte und Sachkonten** (Textebene): 139 Produkte × 25 Zeilen × 6 Spalten = 20.850 Produktwerte, 25.872 Kontowerte.
  Spalten: Ergebnis 2021, Ansatz 2022, Ansatz 2023, Finanzplanung 2024–2026. Kennzeichnung `wert.hinweis = 'Textebene'`.
- **Teilhaushalte und Gesamt (Ergebnisplan)**: 1.650 Werte **berechnet als Σ Produkte**. Kennzeichnung je Zeile
  `wert.hinweis = 'berechnet: Σ Produkte TH xx (Textebene); gedruckt nur als Bild S. n'`, Seite = Bildseite.
- **Gesamtfinanzplan, Spalte Ansatz 2023** (30 Zeilen): „Quelle Folgeplan“ HH 2024 Kurzfassung S. 117/118 (`dokument_id = HH2024_KF`).
- **Gesamtfinanzplan, übrige Spalten** (126 Werte): Texterkennung der Bildseiten 107/108 (tesseract 5, 300 dpi),
  Zeile 10 als „Abschrift Bild“ (OCR erkennt die Nullen nicht). Je Wert in `wert.hinweis`: Verfahren, Bildseite, Prüfgrund.
  Protokoll aller 180 Zellen mit OCR-Text und Status: `data/hh2023/ocr_gesamtfinanzplan.csv`.
  Übernommen nur, wenn (a) gleich einem unabhängig gedruckten Textwert (HH 2022 Ansatz 2022, HH 2024 Ansatz 2023) oder
  (b) alle Zeilenidentitäten der Spalte, an denen der Wert beteiligt ist, exakt aufgehen.
  Ergebnis: 153 geprüft, 20 erkannt aber nicht prüfbar (z. B. verlorene Minuszeichen in Z. 23/24 – vom Abgleich mit HH 2024
  erkannt), 7 nicht erkannt (u. a. Zeile 18). Diese 27 Zellen sind Lücke.
  Gegenprobe Spalte Ansatz 2023: 27 von 29 OCR-Werten = HH 2024; die 2 Abweichungen sind die Minuszeichen-Fehler.
- **Teilfinanzpläne A je Teilhaushalt** (21.12.2026, Freigabe Christian): `scripts/ocr_teilfinanzplaene_2023.py`, Protokoll
  `data/hh2023/ocr_teilfinanzplaene.csv`. Gitter aus dem Seitenbild, je Wertspalte ein Streifen, tesseract (nur Ziffern).
  Übernommen nur geprüfte Zellen: Zeilenidentitäten (lfd/inv 8, 15, 16), Σ TH = Gesamtfinanzplan
  (`summenprobe_teilfinanzplaene.csv`: 117 stimmen, 0 Abweichungen), Spalte Ansatz 2022 auch gegen HH 2022. Ergebnis 1.920/1.920;
  5 Zellen aus der Zeilenidentität berechnet (3 verlorene Minuszeichen, 2 unlesbar) und durch Σ TH bestätigt.
  Kennzeichnung in `wert.hinweis` („OCR Bild S. x, geprüft: …“). 21 Lücken des Gesamtfinanzplans aus Σ Teilfinanzpläne
  geschlossen (14 gleich dem OCR-Wert der Gesamtseite, 7 berechnet); offen bleiben Z. 28–30 der Finanzplanung 2026.

## Prüfergebnis (`data/hh2023/plausi_vorjahre.txt`, `data/hh2023/abgleich_hh2024.txt`)
| Prüfung | Ergebnis |
|---|---|
| Zeilenidentitäten (5.394), Σ Konten = Produkt (5.598), Σ Produkte = TH, Σ TH = Gesamt | 0 Abweichungen |
| Satzung § 1: Erträge 399.412.600 €, Aufwendungen 417.167.800 € | stimmt |
| JA 2023, Spalte „Plan 2023“ (Erträge, Aufwendungen, ord. Ergebnis, Jahresergebnis) | 4/4 stimmen |
| JA 2021, Ist (Spalte Ergebnis 2021 des Plans) | 4/4 stimmen |
| HH 2024, Spalte „Ansatz 2023“ je TH und Gesamt, Zeilen 1–22/25 | 247/247 stimmen (TH 10 fehlt im HH 2024 KF) |
| Satzung § 1, 6 Finanzplan-Beträge | stimmt (Quelle Folgeplan) |
| JA 2023, Plan-Spalte Finanzrechnung (9 Werte) | 9/9 stimmen |
| Finanzplan-Zeilenidentitäten im DB-Test (59) | 53 ok; 6 „Abweichungen“ nur, weil Summanden Lücke sind (fehlend = 0 gerechnet), keine Rechenfehler |
| JA 2021 Ist Finanzrechnung (OCR Spalte 2021) | 7/9 ok; Einzahlungen lfd. Verwaltung lt. Plan 353,52 Mio. € vs. JA 355,07 Mio. € (Druck in sich stimmig: Z. 16 = Z. 8 − Z. 15) – Befund der Quelle |

Weil die gedruckten Gesamt- und Teilhaushaltswerte des HH 2024 (andere Druckquelle, Textebene) mit den berechneten
Summen übereinstimmen, gelten die Bildseiten als inhaltlich bestätigt. Stichprobe für P: Bildseite 106 gegen Zeilen 9/17/22.

## Offen
- Gesamtfinanzplan Z. 28–30, Finanzplanung 2026 (3 Zellen).
- Abgleich mit HH 2022 (Finanzplanung 2023): Gesamtebene 17 Abweichungen, je TH weitere – erwartbar, weil der HH 2022 ein
  Jahr früher geplant hat (Fortschreibung/Umgliederung); kein Erfassungsfehler.

## Reproduktion
```
python3 -I scripts/extract_vorjahre.py raw/pdf/2023_Beschluss_HH-Plan.pdf HH2023_HP data/hh2023/plaene_text.csv 2023
python3 -I scripts/build_db.py 2024   # nur falls db/haushalt_2024.sqlite fehlt
python3 -I scripts/ocr_gesamtfinanzplan_2023.py   # benötigt tesseract-ocr, tesseract-ocr-deu
python3 -I scripts/ocr_teilfinanzplaene_2023.py   # nach build_db.py 2023 (liest den Gesamtfinanzplan aus der DB)
python3 -I scripts/extract_2023.py && python3 -I scripts/build_db.py 2023
python3 -I tests/plausi_vorjahre.py 2023 && python3 -I tests/abgleich_2023.py
```
