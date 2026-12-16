# Haushalt 2023 – Erfassung Ergebnisplan (Gesamt, Teilhaushalte, Produkte, Konten)

Stand 16.12.2026 · Freigabe Christian 16.12.2026 · Quelle `HH2023_HP` (raw/pdf/2023_Beschluss_HH-Plan.pdf, BV 446/2023)

## Kernaussage
Der Ergebnisplan 2023 ist vollständig erfasst und gegen vier unabhängige Quellen geprüft; alle Prüfungen bestehen.
Der Finanzplan 2023 (Gesamt und Teilhaushalte) ist **nicht** erfasst: er ist nur als Bild gedruckt und lässt sich nicht
aus Text nachrechnen. Diese Lücke ist dokumentiert, nichts wurde geschätzt. Keine OCR-Werte in der DB.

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
- **Finanzplan**: Lücke (siehe oben).

## Prüfergebnis (`data/hh2023/plausi_vorjahre.txt`, `data/hh2023/abgleich_hh2024.txt`)
| Prüfung | Ergebnis |
|---|---|
| Zeilenidentitäten (5.394), Σ Konten = Produkt (5.598), Σ Produkte = TH, Σ TH = Gesamt | 0 Abweichungen |
| Satzung § 1: Erträge 399.412.600 €, Aufwendungen 417.167.800 € | stimmt |
| JA 2023, Spalte „Plan 2023“ (Erträge, Aufwendungen, ord. Ergebnis, Jahresergebnis) | 4/4 stimmen |
| JA 2021, Ist (Spalte Ergebnis 2021 des Plans) | 4/4 stimmen |
| HH 2024, Spalte „Ansatz 2023“ je TH und Gesamt, Zeilen 1–22/25 | 247/247 stimmen (TH 10 fehlt im HH 2024 KF) |
| Satzung § 1, 6 Finanzplan-Beträge | nicht prüfbar – Finanzplan nicht erfasst |

Weil die gedruckten Gesamt- und Teilhaushaltswerte des HH 2024 (andere Druckquelle, Textebene) mit den berechneten
Summen übereinstimmen, gelten die Bildseiten als inhaltlich bestätigt. Stichprobe für P: Bildseite 106 gegen Zeilen 9/17/22.

## Offen
- Finanzplan 2023: nur über OCR oder Abschrift möglich; Zahlungs-Ansätze 2023 stehen alternativ als Spalte „Ansatz Vorjahr“
  im Finanzplan des HH 2024 (Kurzfassung, bereits in `db/haushalt_2024.sqlite`). Abgleich mit HH 2022 (Finanzplanung 2023)
  nach Merge von PR #242 mit `python3 -I tests/abgleich_2023.py`.

## Reproduktion
```
python3 -I scripts/extract_vorjahre.py raw/pdf/2023_Beschluss_HH-Plan.pdf HH2023_HP data/hh2023/plaene_text.csv 2023
python3 -I scripts/extract_2023.py && python3 -I scripts/build_db.py 2023
python3 -I tests/plausi_vorjahre.py 2023 && python3 -I tests/abgleich_2023.py
```
