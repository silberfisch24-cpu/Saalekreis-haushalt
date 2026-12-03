# Nachtschicht 03./04.12.2026 – Checkliste Textauswertungen mit Vorjahresdaten

> **Überwachung:** Thread „Ü – Überwachung Nachtschicht Textauswertungen“. Ü schreibt keine Analysen, sondern führt diese Liste,
> beauftragt die Threads und hakt ab, was in `main` angekommen ist.
> **Auftrag Christian (03.12.2026, 22:27, verbindlich):** *alle* Textauswertungen prüfen, die mangels historischer Daten offen
> geblieben sind, die historischen Daten selbstständig ergänzen und die Texte aktualisieren.
> **Erweiterung Christian (22:28):** Wo sinnvoll, weitere Vorjahre vor 2024 aufnehmen, um langfristige Entwicklungen abzubilden,
> etwa im Stellenplan, in der Jugendhilfe, in den freiwilligen Leistungen und in den kommunengebundenen Leistungen.
> Damit ist die Datenaufnahme 2024/2025 freigegeben (E-007 ist durch T0 nachzutragen); ältere Jahre nach Nutzen je Thema (Teil C).

## Regeln für alle Threads
1. **Textmuster:** Kernaussage oben, dann Treiber, Gegenbewegung, Auffälligkeit; Abschnitt **Faktencheck** (Aussage der Verwaltung
   gegen Zahlen, mit Bewertung). Zahlen in ganzen Sätzen, keine Pfeilketten. Fakt, Einstufung und Bewertung getrennt ([R], [E], [KI]).
2. **Belegpflicht:** jede Zahl mit `dokument_id` und Seite. Werte aus Jahresabschlüssen als `REG_20xx_JA_…` belegen.
3. **Gleiche Jahre, verschiedene Quellen kennzeichnen:** Ist aus Jahresabschluss ≠ „Ergebnis“-Spalte eines späteren Plans – bei
   Abweichung beide nennen. Planstand immer angeben (Beschluss, Nachtrag, Vorlage).
4. **Prüfung und Merge** nur durch Thread „P – Unabhängige Prüfung Datenbasis 2027“. **Atlas** veröffentlicht nur T2.
5. Nicht lösbare Punkte nicht stillschweigend weglassen: in der eigenen STATUS-Datei mit Grund markieren; Ü übernimmt sie hier.

## A Historische Reihen (Datenbasis)

| ID | Reihe | Quelle | Zuständig | Status |
|---|---|---|---|---|
| H1 | Ist 2024 und Ansatz 2025 je Gesamt/TH/Amt/Produkt/Konto | `db/haushalt_2026.sqlite` (Vergleichsspalten HH 2026) | T2 | ✅ liegt vor (54.679 Werte) |
| H2 | HH 2025 Beschluss + 1. Nachtrag: Ist 2023, Ansatz 2024, Ansatz 2025, FP 2026–2028 | `raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf`, `2025_NT1_*` | T2 | ○ offen |
| H3 | HH 2024 Kurzfassung: Gesamt- und Teilpläne, soweit enthalten | `raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf` | T2 | ○ offen |
| H4 | Jahresabschlüsse 2023/2024: Ergebnis-/Finanzrechnung, Bilanz (Rücklagen, Verbindlichkeiten), Personal-Ist | `raw/pdf/2023_JA_*`, `2024_JA_*` | T2 (Eckwerte), T9/T10 | ○ offen |
| H5 | Plan-Ist je Produkt: Ansatz 2024 ↔ Ist 2024, Ansatz 2025 ↔ Ist 2025 | H1 + H2 + HH 2027 | T2 (Sicht/Tabelle), T9 | ○ offen (2025 sofort aus H1 möglich) |
| H6 | „Wandernde Finanzplanung“: Wert für 2027 in HH 2025 (FP), HH 2026 (FP), HH 2027 (Ansatz) | H1 + H2 + HH 2027 | T2, T8/T9 | ○ offen (HH 2026 sofort möglich) |
| H7 | Stellenplan 2024 und 2025 (Soll, Besetzung, befristet, KU-Vermerke) | HH 2025 Teil I, HH 2024 Kurzfassung | T4 | ○ offen |
| H8 | Investitionsprogramme 2024–2026 je Maßnahme | HH 2025/2026 Teil I, NT 2026 | T2/T10 | ○ offen |
| H9 | Anlage 3 Kreisumlage/Gemeindedaten 2024–2026 | `raw/pdf/202x_Beschluss_Anl3*` | T7/T5 | ○ offen |
| H10 | Jugendhilfe: Hilfearten, Fallzahlen, Kosten je Fall aus Vorberichten/Produktseiten 2024–2026 | HH 2025/2026 Teil I, Kurzfassung 2024 | T3 | ○ offen |

## B Textauswertungen und ihre Lücken

| Nr | Text (Pfad) | Lücke heute | Schließt mit | Zuständig | Status |
|---|---|---|---|---|---|
| B1 | **Atlas-Texte Gesamt, 10 TH, 33 Ämter, 147 Produkte** (`analysen/gesamtbericht/out/bericht_atlas.json`) | Reihe nur Ist 2025 bis FP 2030; kein Ist 2023/2024, kein Plan-Ist, keine wandernde FP | H1, H2, H5, H6 | T8 | ○ |
| B2 | Textbericht `BERICHT_HH2027.md` Abschn. 1, 3 (Muster „Plan weit vom Ist“), Z. 534/611/643 | Plan-Ist gleicher Jahre und wandernde FP ausdrücklich offen (E-007) | H5, H6 | T8 | ○ |
| B3 | A1 Defizit/Haushaltsausgleich | „Keine Vorjahrespläne“; Rücklagenentwicklung nur aus 2027 | H4 (Rücklage 2023/2024), H2 | T9 | ○ |
| B4 | A2 Liquidität | Prognose ohne Treffsicherheit der Vorjahre | H4, H2 | T9 | ○ |
| B5 | A3 Ansätze vs. Ist | Plan-Ist je Produkt fehlt (Abschn. 4 „Nächster Schritt“) | H5 | T9 | ○ |
| B6 | **A5 Treffsicherheit der Planung (neu, zuerst)** | fehlt ganz; Eckwerte 2023–2025 liegen in Z_ZEITREIHEN vor | H4, H5, H6, Vorberichte | T9 | ○ |
| B7 | A4 Mittelabfluss | Nachträge 2019–2024 nicht erfasst | H2, H3, Vorberichte | T9 | ○ |
| B8 | Jugendhilfe `BERICHT.md` (Z. 5, 506, 590, 592), Entscheidungsspur 2024–2027 | „Pläne der Vorjahre fehlen“; Ansatz nicht nachrechenbar | H10, H1, H2, H5 | T3 | ○ |
| B9 | Stellenplan `personal/BERICHT.md` Abschn. „Offene Punkte für Abschnitt 2“; `zeitreihe/BERICHT_ZEITREIHE.md` Stufe 2 | Plan-Ist je Amt, befristete Stellen, wandernde FP Personal, Methodenwechsel Vollfinanzierung/Vakanzabschlag | H7, H4, H5 | T4 | ○ |
| B10 | Freiwillige Leistungen `AUSWERTUNG.md`, `STECKBRIEFE.md`, `KULTUR_DETAIL.md` | nur Planjahr 2027 | H1, H2, H5 | T5 | ○ |
| B11 | Verteilung auf Gemeinden `TRANSFERS_TABELLEN.md`, `VERTEILUNG_2027_TABELLEN.md` | nur 2027; Einwohner/Kreisumlage je Planjahr fehlen | H1, H2, H9 | T5 | ○ |
| B12 | Leuna/Kreisumlage/FAG `BERICHT_Wirkungsmodell…` | Ist 2023/2025 Leuna offen (P-T7-04), Hebesatz 2022–2025 offen | H9; Leuna-JA (nur über Christians PC) | T7 | ○ |
| B13 | V1 Verbindlichkeiten/Rücklagen | „Keine Vorjahrespläne“ | H4 | T10 | ○ |
| B14 | V2 Sondervermögen, Abschn. 3.1 und 6, `out/vorjahresvergleich_modell.csv` leer | Maßnahmen in früheren Plänen? | H8 | T10 | ○ |
| B15 | Haushaltsatlas: neue Reihen und aktualisierte Texte sichtbar | – | B1–B14 | T2 | ○ |

## C Langfristreihen vor 2024 (Nutzen je Thema bewertet)

Vorhanden im Repo: Volltexte HH 2020 (inkl. NT 1) und HH-Entwurf 2021 (`raw/text/`, Textfassung), Vorberichte 2022/2023
(`raw/text/2022_plan.txt`, `2023_plan.txt`), JA 2023. Fehlend als PDF: HH 2021 Beschluss, HH 2022, HH 2023 → **T1 über Chrome auf
Christians PC. Stand 22:29: PC ist aus → „⏳ wartet auf PC“, T1 pausiert**; heute Nacht mit den vorhandenen Texten arbeiten (Belege als Textfassung kennzeichnen).

| Nr | Thema | Nutzen | Umfang | Zuständig | Status |
|---|---|---|---|---|---|
| C1 | Stellenplan 2020–2023 (Soll je Amt, Besetzung, Personalaufwand Plan/Ist) | **hoch** – Stellenaufwuchs und Methodenwechsel nur langfristig sichtbar | Eckwerte je Amt aus Vorberichten 2020–2023 + Stellenplan aus Volltexten 2020/2021 | T4 | ○ |
| C2 | Jugendhilfe 2020–2023 (Fälle, Kosten je Fall, Zuschussbedarf Budget 07) | **hoch** – Mengen-/Preiseffekt; Kennzahlen 2021 ff. teils schon in DB | Vorberichte 2020–2023 | T3 | ○ |
| C3 | Freiwillige Leistungen 2020–2023 (Zuschussübersichten) | mittel – Verlauf je Zuschuss, Beträge klein | Vorberichte/Zuschussanlagen | T5 | ○ |
| C4 | Kommunengebundene Leistungen (Kreisumlage je Gemeinde, Zuweisungen an Gemeinden) 2020–2023 | **hoch** für Kreisumlage, mittel für Transfers | Anlage 3 der älteren Pläne (PDF fehlt → T1) | T7, T5 | ○ |
| C5 | Treffsicherheit Plan/Ist Jahresergebnis 2019–2023 | **hoch** (A5) | Vorberichte + JA | T9 | ○ |
| C6 | Produktdaten je Konto 2020–2023 vollständig in DB | gering gegenüber Aufwand | – | – | ⏸ nicht geplant (Begründung: Kernaussagen hängen an Eckwerten, nicht an Kontenreihen) |

## Stand der Überwachung

| Zeit (Berlin) | Befund | Maßnahme |
|---|---|---|
| 03.12. 22:40 | Inventar erstellt; main = PR #98; Christians PC aus (22:29) → keine neue PDF-Beschaffung | Threads beauftragt |

**Wartet auf PC:** PDFs HH 2021 (Beschluss), HH 2022, HH 2023 (Teil I mit Anlage 3); Jahresabschlüsse Leuna 2023/2025 (P-T7-04).
