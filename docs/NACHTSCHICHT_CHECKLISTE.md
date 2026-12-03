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
| H1 | Ist 2024 und Ansatz 2025 je Gesamt/TH/Amt/Produkt/Konto | `db/haushalt_2026.sqlite` (Vergleichsspalten HH 2026) | T2 | ✅ liegt vor |
| H2 | HH 2025 Beschluss + 1. Nachtrag: Ist 2023, Ansatz 2024, Ansatz 2025, FP 2026–2028 | `raw/pdf/2025_Beschluss_HH-Plan_Teil-I.pdf`, `2025_NT1_*` | T2 | ✅ #102 (`db/haushalt_2025.sqlite`; stelle, anlage_zeile, Kennzahlen, Gemeinden, Vorbericht-JH 2025 ungeprüft → nicht verwenden) |
| H3 | HH 2024 Kurzfassung: Gesamt- und Teilpläne, soweit enthalten | `raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf` | T2 | ✅ #105 (`db/haushalt_2024.sqlite`; Budget 10 nicht lösbar: Scan) |
| H4 | Jahresabschlüsse 2023/2024: Ergebnis-/Finanzrechnung, Bilanz (Rücklagen, Verbindlichkeiten), Personal-Ist | `raw/pdf/2023_JA_*`, `2024_JA_*` | T2 (Eckwerte), T9/T10 | ✅ #107 (`data/ja/ja_eckwerte.csv`) |
| H5 | Plan-Ist je Produkt: Ansatz 2024 ↔ Ist 2024, Ansatz 2025 ↔ Ist 2025 | H1 + H2 + HH 2027 | T2 (Sicht/Tabelle), T9 | ✅ #101/#102/#105 (`data/zeitreihe/plan_ist.csv`) |
| H6 | „Wandernde Finanzplanung“: Wert für 2027 in HH 2025 (FP), HH 2026 (FP), HH 2027 (Ansatz) | H1 + H2 + HH 2027 | T2, T8/T9 | ✅ #101/#102 (`fp_wandernd.csv`) |
| H7 | Stellenplan 2024 und 2025 (Soll, Besetzung, befristet, KU-Vermerke) | HH 2025 Teil I, HH 2024 Kurzfassung | T4 | ✅ T4 #111 (aus PDF; DB-Tabelle stelle 2025 nicht verwendet) |
| H8 | Investitionsprogramme 2024–2026 je Maßnahme | HH 2025/2026 Teil I, NT 2026 | T2/T10 | ✅ T10 #106 (direkt aus PDF) |
| H9 | Anlage 3 Kreisumlage/Gemeindedaten 2024–2026 | `raw/pdf/202x_Beschluss_Anl3*` | T7/T5 | ✅ T7 #103 (2019–2027 je Gemeinde) |
| H10 | Jugendhilfe: Hilfearten, Fallzahlen, Kosten je Fall aus Vorberichten/Produktseiten 2024–2026 | HH 2025/2026 Teil I, Kurzfassung 2024 | T3 | ✅ T3 #117 |

## B Textauswertungen und ihre Lücken

| Nr | Text (Pfad) | Lücke heute | Schließt mit | Zuständig | Status |
|---|---|---|---|---|---|
| B1 | **Atlas-Texte Gesamt, 10 TH, 33 Ämter, 147 Produkte** (`analysen/gesamtbericht/out/bericht_atlas.json`) | Reihe nur Ist 2025 bis FP 2030; kein Ist 2023/2024, kein Plan-Ist, keine wandernde FP | H1, H2, H5, H6 | T8 | ✅ #104 (Ist 2023 bis FP 2030, Plan-Ist 2024/2025, wandernde FP; Querbudgets 99-4/5/7 ohne Reihe – nicht lösbar) |
| B2 | Textbericht `BERICHT_HH2027.md` Abschn. 1, 3 (Muster „Plan weit vom Ist“), Z. 534/611/643 | Plan-Ist gleicher Jahre und wandernde FP ausdrücklich offen (E-007) | H5, H6 | T8 | ✅ #104 |
| B3 | A1 Defizit/Haushaltsausgleich | „Keine Vorjahrespläne“; Rücklagenentwicklung nur aus 2027 | H4 (Rücklage 2023/2024), H2 | T9 | ✅ T9 #112 |
| B4 | A2 Liquidität | Prognose ohne Treffsicherheit der Vorjahre | H4, H2 | T9 | ✅ T9 #112 |
| B5 | A3 Ansätze vs. Ist | Plan-Ist je Produkt fehlt (Abschn. 4 „Nächster Schritt“) | H5 | T9 | ✅ T9 #112 |
| B6 | **A5 Treffsicherheit der Planung (neu, zuerst)** | fehlt ganz; Eckwerte 2023–2025 liegen in Z_ZEITREIHEN vor | H4, H5, H6, Vorberichte | T9 | ✅ T9 #112 (Ist 2025 als vorläufig lt. HH 2027 gekennzeichnet) |
| B7 | A4 Mittelabfluss | Nachträge 2019–2024 nicht erfasst | H2, H3, Vorberichte | T9 | ✅ T9 #119 (Nachträge 2020/2022; 2019/2021/2023/2024 laut Vorberichten keine) |
| B8 | Jugendhilfe `BERICHT.md` (Z. 5, 506, 590, 592), Entscheidungsspur 2024–2027 | „Pläne der Vorjahre fehlen“; Ansatz nicht nachrechenbar | H10, H1, H2, H5 | T3 | ✅ T3 #117/#123 |
| B9 | Stellenplan `personal/BERICHT.md` Abschn. „Offene Punkte für Abschnitt 2“; `zeitreihe/BERICHT_ZEITREIHE.md` Stufe 2 | Plan-Ist je Amt, befristete Stellen, wandernde FP Personal, Methodenwechsel Vollfinanzierung/Vakanzabschlag | H7, H4, H5 | T4 | ✅ T4 #111/#116 |
| B10 | Freiwillige Leistungen `AUSWERTUNG.md`, `STECKBRIEFE.md`, `KULTUR_DETAIL.md` | nur Planjahr 2027 | H1, H2, H5 | T5 | ✅ T5 #110 |
| B11 | Verteilung auf Gemeinden `TRANSFERS_TABELLEN.md`, `VERTEILUNG_2027_TABELLEN.md` | nur 2027; Einwohner/Kreisumlage je Planjahr fehlen | H1, H2, H9 | T5 | ✅ T5 #110 (Transfers 2024–2030, Verteilung 2026); Transfers 2023 offen (Anlagen HH 2025 ungeprüft) |
| B12 | Leuna/Kreisumlage/FAG `BERICHT_Wirkungsmodell…` | Ist 2023/2025 Leuna offen (P-T7-04), Hebesatz 2022–2025 offen | H9; Leuna-JA (nur über Christians PC) | T7 | ✅ #103; P-T7-01/04 ⏳ wartet auf PC |
| B13 | V1 Verbindlichkeiten/Rücklagen | „Keine Vorjahrespläne“ | H4 | T10 | ✅ #106 |
| B14 | V2 Sondervermögen, Abschn. 3.1 und 6, `out/vorjahresvergleich_modell.csv` leer | Maßnahmen in früheren Plänen? | H8 | T10 | ✅ #106 |
| B15 | Haushaltsatlas: neue Reihen und aktualisierte Texte sichtbar | – | B1–B14 | T2 | ✅ Atlas DV 2026-12-03-2300 (#114, #121, #126, #128; Version 41) |

## C Langfristreihen vor 2024 (Nutzen je Thema bewertet)

Vorhanden im Repo: Volltexte HH 2020 (inkl. NT 1) und HH-Entwurf 2021 (`raw/text/`, Textfassung), Vorberichte 2022/2023
(`raw/text/2022_plan.txt`, `2023_plan.txt`), JA 2023. Fehlend als PDF: HH 2021 Beschluss, HH 2022, HH 2023 → **T1 über Chrome auf
Christians PC. Stand 22:29: PC ist aus → „⏳ wartet auf PC“, T1 pausiert**; heute Nacht mit den vorhandenen Texten arbeiten (Belege als Textfassung kennzeichnen).

| Nr | Thema | Nutzen | Umfang | Zuständig | Status |
|---|---|---|---|---|---|
| C1 | Stellenplan 2020–2023 (Soll je Amt, Besetzung, Personalaufwand Plan/Ist) | **hoch** – Stellenaufwuchs und Methodenwechsel nur langfristig sichtbar | Eckwerte je Amt aus Vorberichten 2020–2023 + Stellenplan aus Volltexten 2020/2021 | T4 | ✅ T4 #111 (Langreihe 2017–2027, Textfassung gekennzeichnet) |
| C2 | Jugendhilfe 2020–2023 (Fälle, Kosten je Fall, Zuschussbedarf Budget 07) | **hoch** – Mengen-/Preiseffekt; Kennzahlen 2021 ff. teils schon in DB | Vorberichte 2020–2023 | T3 | ✅ T3 #117 (Ist ab 2016; Fallreihen UVG/Kita/UMA erst ab 2023/2024) |
| C3 | Freiwillige Leistungen 2020–2023 (Zuschussübersichten) | mittel – Verlauf je Zuschuss, Beträge klein | Vorberichte/Zuschussanlagen | T5 | ✅ T5 #113 (Langreihe mit Begründung des geringen Nutzens) |
| C4 | Kommunengebundene Leistungen (Kreisumlage je Gemeinde, Zuweisungen an Gemeinden) 2020–2023 | **hoch** für Kreisumlage, mittel für Transfers | Anlage 3 der älteren Pläne | T7, T5 | ✅ Kreisumlage T7 #103 (2019–2027); Transfers T5 ○ |
| C5 | Treffsicherheit Plan/Ist Jahresergebnis 2019–2023 | **hoch** (A5) | Vorberichte + JA | T9 | ✅ T9 #112 (Ist 2019–2021 nur bereinigt aus Vorberichten, JA 2019–2022 fehlen) |
| C6 | Produktdaten je Konto 2020–2023 vollständig in DB | gering gegenüber Aufwand | – | – | ⏸ nicht geplant (Begründung: Kernaussagen hängen an Eckwerten, nicht an Kontenreihen) |

## D Normierung auf Mengengrößen (Vorgabe Christian 03.12.2026, 22:46)

Wo möglich Beträge auf Mengen normieren (Fälle, Nutzer, Besucher, Schüler, Teilnehmer, Einwohner o. Ä.), über die Jahre, und die
errechneten Werte plausibilisieren: Vergleich mit anderen Jahren, ähnlichen Einrichtungen, öffentlichen Kennzahlen; Ausreißer
begründen oder als Frage markieren. Mengen nur mit Beleg (Produktblatt-Kennzahl, Vorbericht, JA); Kennzahlen mit [R] kennzeichnen.

| Nr | Bereich | Zuständig | Status |
|---|---|---|---|
| D1 | **Pilot:** Burg Querfurt und Museum Schloss Merseburg – Zuschuss je Besucher 2023–2027, Plausibilisierung | T5 | ✅ T5 #113 |
| D2 | Kultur, Sport, Musikschule, VHS, sonstige freiwillige Leistungen mit Mengenkennzahl | T5 | ✅ T5 #113 (nicht normierbar mangels Mengen: Sporthallen, Schülerwohnheime, Kultur-/Wirtschaftsförderung, Tourismus, Breitband) |
| D3 | Jugendhilfe: Kosten je Fall je Hilfeart über die Jahre plausibilisieren (Ausreißer UMA S. 649) | T3 | ✅ T3 #117 (externe Vergleichswerte und Einwohner < 21 ⏳ wartet auf PC: Statistikseiten gesperrt) |
| D4 | Atlas-Produkttexte: Kennzahlen der Produktblätter (Mengen) als „je Fall/Nutzer“-Satz mit Plausibilisierung | T8 | ✅ T8 #122 (57 Produkte; Hinweis P: Seitenangabe Ist 2024 nachtragen) |
| D5 | Personal: Personalaufwand je Stelle/VBE je Amt über die Jahre | T4 | ✅ T4 #111 |
| D6 | Gesamtbetrachtung: Zuschussbedarf und Kreisumlage je Einwohner über die Jahre | T9 (A1/A5), T7 | ✅ T7 #115, T9 #119 (Landkreisvergleich LSA ⏳ wartet auf PC: statistischebibliothek.de gesperrt) |

## Stand der Überwachung

| Zeit (Berlin) | Befund | Maßnahme |
|---|---|---|
| 03.12. 22:40 | Inventar erstellt; main = PR #98; Christians PC aus (22:29) → keine neue PDF-Beschaffung | Threads beauftragt |

**Wartet auf PC:** PDFs HH 2021 (Beschluss), HH 2022, HH 2023 (Teil I mit Anlage 3); Jahresabschlüsse Leuna 2023/2025 (P-T7-04).
| 03.12. 22:46 | Gemergt: #101 Plan-Ist 2025, #102 HH 2025, #103 Kreisumlage-Reihe, #105 HH 2024; #106 T10 V1/V2; bei P: #104 T8, #107 JA-Eckwerte | Neue Vorgabe Christian: Teil D Normierung auf Mengen, Pilot T5 |
| 03.12. 23:01 | Gemergt zusätzlich: #104 T8, #107, #110, #111, #112, #113, #114 (Atlas DV 2200), #115, #116, #118 | offen: T3 #117 (P), T9 #119 (P), D3 T3, D4 T8, nächste Atlas-Runde |
| 03.12. 23:12 | Gemergt zusätzlich: #117, #119, #121 (Atlas DV 2230), #122, #123. Keine offenen PRs. Gegenprobe Ü: alle 147 Produkttexte enthalten 2023; keine Restvermerke „Vorjahre fehlen“ in analysen/ | offen nur letzte Atlas-Runde (T2) und „wartet auf PC“ |
| 03.12. 23:15 | Gemergt: #125 (T8 Belege), #126/#128 (Atlas DV 2245/2300), #127 (T8 Text 36342). Keine offenen PRs; alle Threads melden Nachtschicht abgeschlossen | nur noch „wartet auf PC“ |
