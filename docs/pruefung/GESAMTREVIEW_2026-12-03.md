# Gesamtreview Projektstand HH 2027 (Thread P, 03.12.2026)

> Auftrag Christian (03.12.2026, 15:43): Gesamtreview auf Richtigkeit, Konsistenz und Vollständigkeit sowie Umsetzung aller
> Vorgaben aus dem Verlauf. Grundlage: `main` auf Commit `861bb4a` (nach PR #55), Haushaltsatlas Datenversion
> `2026-12-03-1350`, Projektdateien `t2`, `t5`, `t8`, `t9`. Belege „S.“ = Seite in `HH2027_T1`, sonst mit Dokument.

## Kernaussage

**Die Datenbasis sitzt.** 200 zufällig gezogene DB-Werte stehen alle auf der belegten PDF-Seite, die Kernzahlen der Berichte
sind am PDF bestätigt, alle 131 Plausibilitätsprüfungen sind grün, und alle zehn Auswertungsskripte erzeugen den
eingecheckten Stand exakt neu. Der Atlas zeigt genau die Daten aus `main`.

**Ein kritischer Befund:** Der Plan nennt für die Rücklage zu Beginn 2027 **zwei Werte** (S. 92: 19.666,1 TEUR;
S. 769: 24.600,0 TEUR). Die Berichte T8 und T9 rechnen nur mit S. 92 und nennen eine Lücke von 15,4 Mio. EUR; mit S. 769
wären es 10,4 Mio. EUR. Das gehört vor dem 09.12. offen ausgewiesen bzw. bei der Verwaltung erfragt.

Daneben sind die **Führungsdokumente veraltet** (Phasenplan, offene Punkte, Entscheidungslog), die **Atlas-Oberfläche ist
nicht im Repo versioniert**, und zwei Berichte (T7, T9) folgen dem Textmuster mit Faktencheck noch nicht vollständig.

## 1 Was geprüft wurde

| Prüfung | Ergebnis |
|---|---|
| Zufallsstichprobe `wert` gegen PDF-Seitentext (`werkzeuge/gesamtreview_stichprobe.py`, Seeds 20261203 und 7) | 200 / 200 gefunden |
| Kernzahlen gegen PDF: Ergebnisplan S. 120 (Defizit −35.019.900 €, 2030 −47.974.700 €), Finanzplan S. 121, Bestand S. 122, Satzung S. 9 (Liquiditätskredite 20,0 Mio.), Rücklage S. 92 und S. 769, Eigenkapital S. 22, Kreisumlage S. 765, Stellen S. 38, Heimerziehung S. 645 und S. 81, UVG S. 74, Kita-Elternbeiträge S. 76, UMA S. 649 und S. 81, Konto 502100 S. 315, KdU 531506 S. 562, Burg Querfurt S. 108–109, 114 und Teilfinanzplan 05 S. 496 | alle bestätigt, außer dem Rücklagenwert (Befund K1) |
| `tests/test_plausibilitaet.py` | 131 Prüfungen, 0 fehlgeschlagen, 29 dokumentierte Quellbefunde |
| Neulauf aller Generatoren (T3, T4, T5 ×5, T7, T8, T9) auf aktueller DB | Ausgaben identisch mit `main`; T9 ändert nur den DB-Hash im Kopf (72/72 Prüfungen OK) |
| Atlas: `daten.json` des Artifacts gegen `scripts/export_suche.py` aus `main` | identisch |
| Verteilung Gemeinden (`gemeinde_transfer.csv`, 951 Zeilen) | keine Zeile zählt in „direkt“ und „mittelbar“ zugleich; Gegenrichtung (von der Gemeinde) getrennt; Linie 5 Kreisanteil 2027 2.891.000 € (S. 71); Goethe-Theater 410 TEUR Bad Lauchstädt |
| Jugendhilfe-Zeitreihen (108 Zeilen, 14 Hilfearten) gegen S. 74, 76, 81 und Produktblätter | bestätigt (UVG-Fälle = Zahlfälle ÷ 12, wie dokumentiert) |
| Querverweise zwischen Berichten: Defizit, Rücklage, Kreisumlage, Personalaufwand, 26 Produkte / 41,7 Mio., gestaltbar 119,3 Mio., freiwillig 10,1 Mio., Burg Querfurt | gleiche Zahlen in T5, T8, T9 und Atlas; Kreisumlage 2026 bei T7 110,2 Mio. (Festsetzung) und bei T8 109,9 Mio. (Ansatz) – in T7 erklärt |

## 2 Befunde

### Kritisch

| Nr | Befund | Beleg | Zuständig |
|---|---|---|---|
| K1 | **Rücklage zu Beginn 2027 im Plan zweimal verschieden.** S. 92 rechnet 36.485,6 + 26.950,2 − 5.657,4 − 38.112,3 = **19.666,1 TEUR** zum 31.12.2026. Die Rücklagenübersicht S. 769 nennt für den Beginn 2027 **24.600,0 TEUR** („stehen zum Haushaltsausgleich zur Verfügung“). Die BV nennt 19,6 Mio. EUR „gemäß Jahresabschluss 2025“ (HH2027_VORLAGE S. 1, P-19). T8 „Auf einen Blick“ Nr. 2 und T9 A1 rechnen nur mit S. 92 (Lücke 15,4 Mio. EUR); S. 769 kommt in keinem Bericht und nicht in `05` vor. Mit S. 769 betrüge die Lücke 10,4 Mio. EUR [R]. | S. 92, S. 769, HH2027_VORLAGE S. 1 | T9 (A1 ergänzen), T8 (Auf einen Blick Nr. 2), Koordinator (Frage an die Verwaltung vor 09.12.); in `05` als **P-24** eingetragen (dieser PR) |

### Mittel

| Nr | Befund | Beleg | Zuständig |
|---|---|---|---|
| M1 | **Führungsdokumente veraltet.** `01_PHASENPLAN.md` steht auf Version 0.1, „Phase 2 läuft“, Phasen 3–5 „offen“, obwohl für 2027 Textebene, Einstufung, Atlas und Schwerpunktanalysen vorliegen; Sessionprotokoll endet am Morgen des 03.12. `T0_STATUS.md` nennt nur T1/T2 als laufend. Keine Versions-Tags im Repo (CLAUDE.md verlangt `v0.1`, `v0.2` …). Im Entscheidungslog fehlen: Schema 0.2 (Anfrage T2, `02_DATENMODELL.md` verlangt einen Eintrag), Textmuster mit Faktencheck (Christian 10:52/10:53), Kategorie „mittelbar zugeordnet“ und Linie 5 nach Haltestellen (12:37), Zaschwitz-Weisung. | `docs/01`, `docs/03`, `T0_STATUS.md`, `git tag` leer | T0 (Versionsnummer mit Christian) |
| M2 | **Offene Punkte unvollständig.** Elf Befunde aus T2, T3, T4, T5 standen nur in den Status-Dateien; P-07 war erledigt (E-013), stand aber unter „offen“; P-04 betrifft den Prototyp 0.1. | Status-Dateien T2–T5 | in diesem PR behoben: P-24 bis P-35 neu, P-04 und P-07 nach „Geklärt“ |
| M3 | **Atlas-Oberfläche nicht im Repo.** `index.html` liegt nur als Projektdatei `t2/index.html` und im Artifact; `dashboard/` ist leer, T6 wurde nie gestartet. Das Repo ist laut Thread-Protokoll die einzige gemeinsame Wahrheit; Layout-Änderungen sind so weder versioniert noch prüfbar. | `dashboard/`, `/mnt/project-files/t2/` | T2 (Datei nach `dashboard/` committen) |
| M4 | **Textmuster und Faktencheck nicht überall.** T7-Bericht (entstand vor der Vorgabe) hat keinen Faktencheck und Pfeilketten im Fließtext (z. B. Abschnitt 1 „2023 → 2025 → 2026 → 2027“, Tabelle Abschnitt 4). T9 A1–A3 zitieren die Verwaltung im Text, haben aber keinen eigenen Abschnitt „Faktencheck“ und vereinzelt „→“ (A1 Z. 42, 63; A2 Z. 24, 35; A3 Z. 62). Im Atlas werden Pfeile in Befundtexten beim Anzeigen ersetzt, in den Berichten nicht. | `analysen/leuna_kreisumlage/BERICHT_…md`, `analysen/hauptbefunde/A1–A3` | T7, T9 |
| M5 | **Prüfbericht P endet bei PR #35.** Die Prüfungen zu PR #43, #47, #50, #52, #55 sind nur in Commit-Nachrichten erwähnt; zu PR #44, #45, #46, #48, #49, #51, #53, #54 ist keine Prüfung dokumentiert. Dieser Review deckt deren Zahlen mit ab (Abschnitt 1), ersetzt aber keine PR-Prüfung. | `PRUEFBERICHT_HH2027.md` Abschnitt 14 | P (künftig je PR einen Abschnitt) |
| M6 | **Leuna-Rechenbeispiel ohne aktuellen Hebesatz.** Der Atlas bietet 350 und 470 v. H.; T7 nennt nach Presse 520 v. H. ab 2027, amtlich unbelegt (P-T7-01). | `T7_STATUS.md`, T7-Bericht Z. 188 | Christian liefert, dann T7/T2 |

### Klein

| Nr | Befund | Zuständig |
|---|---|---|
| k1 | Atlas startet in **€** statt in **T€** (Zusage an Christian 11:20: „in TEUR“). Umschalter funktioniert und merkt sich die Wahl. | T2 |
| k2 | Projektdateien veraltet: `t5/STECKBRIEFE_…md` mit dem alten Trennfehler im Faktencheck (vor PR #50), `t2/export_suche.py` Stand 08:04. **Behoben:** durch die Fassung aus `main` ersetzt. | erledigt (P) |
| k3 | Status-Dateien nicht nachgezogen: `T2_STATUS.md` „Planstand `Beschlussvorlage`“ (DB: `Vorlage`, E-013); `T8_STATUS.md` 73 statt 76 Musterbefunde; `T9_STATUS.md` 69 statt 72 Prüfungen; `T6_STATUS.md` leer. | T2, T8, T9, T0 |
| k4 | T9-Dateien tragen den älteren DB-Hash `4d4a9c3e8e60`; Neulauf ändert nur den Hash. Beim nächsten T9-Commit neu erzeugen. | T9 |
| k5 | T4 Abschnitt 1: „darunter 128 Beamtenstellen … und 887,599 Stellen für Beschäftigte“ – die 6 Beamtenstellen Sondervermögen fehlen in der Aufzählung (S. 38); die Summe 1.021,599 stimmt. | T4 |
| k6 | Formulierung im Chat „Querfurt erhält 2025–2030 zusammen 23,5 Mio. EUR“: Das sind Kosten des Kreises für Einrichtungen am Standort (v. a. Burg Querfurt), keine Zahlungen an die Stadt. Tabelle und Atlas benennen es richtig („Leistungen am Standort“). Bei Zitaten im Kreistag beachten. | Koordinator / T5 |

## 3 Abgleich mit Christians Vorgaben

| Nr | Vorgabe | Stand | Beleg / Lücke |
|---|---|---|---|
| 1 | 2027 voll erfasst; Vorjahre nur Modell, keine Datenaufnahme | ✅ / ◐ | 53.014 Werte, 147 Produkte, Stellen, Kennzahlen, Anlagen; Vorjahre nur registriert (`dokument.geladen = 0`). Modellbereitschaft siehe Abschnitt 4. |
| 2 | KISS, Kernaussage oben, Fakt/Bewertung getrennt, Seitenbelege | ✅ | Alle Berichte mit „Auf einen Blick“/Kernaussage und Kennzeichnung [R]/[E]/[Muster]/[KI]. |
| 3 | Analysetexte statt Zahlenketten, Zahlen in ganzen Sätzen | ◐ | T3, T4, T5, T8 umgesetzt; T7 und T9 noch mit einzelnen Pfeilen (M4). |
| 4 | Eigener Abschnitt „Faktencheck“ überall | ◐ | T3 (12 Aussagen), T4 (19), T5 (14 + je Objekt), T8 (je Amt/TH/Produkt), Atlas. Fehlt bei T7 und T9 (M4). |
| 5 | Spezialthemen im Muster: Stellenplan, Jugendhilfe, freiwillige Leistungen, Kultur und Sport, Verteilung (mehrjährig) | ✅ | T4, T3, T5 `freiwillig/` und `verteilung/`; mehrjährig für 2025–2030 aus dem Plan 2027, ältere Pläne laufen ohne Codeänderung. |
| 6 | Burg Querfurt/Kultur: versteckte Mittel mit Seite; Parserfehler Kleinposten behoben und neu gerechnet | ✅ | `KULTUR_DETAIL.md` (57 Fundstellen, Werterhaltung nach 11171, S. 97, 716); Anl.-4-Fix PR #47, Neuberechnung PR #43 (Burg 2027 brutto 3.865.200 €, Eigenanteil 651.400 €, nachgerechnet). |
| 7 | Atlas: volle Breite, lesbar, TEUR, Kontonamen, aktive Auswahl, Kurvenfarben, Datenversion, „Auf einen Blick“ inkl. 99-1…99-9 | ◐ | Alles im Code vorhanden (Aufklappzeilen über volle Breite, Abkürzungen ausgeschrieben, Auswahl mit Haken, Kurven blau/orange, Datenversion im Fuß jeder Seite, Texte für alle 33 Budgets inkl. 99-1…99-9). Offen: Standard-Einheit € statt T€ (k1). Bildschirmprüfung im Browser war in dieser Sitzung nicht möglich. |
| 8 | Jugendhilfe: je Hilfeart Tabelle + Grafik Fälle und Kosten/Fall, vorbereitet für Vorjahre | ✅ | 14 Hilfearten, 2023–2030, 14 Grafiken; neue Quelle wird in `zeitreihen.py` (`QUELLEN`) eingetragen. |
| 9 | Verteilung: je Jahr und kumuliert, Ausreißer, alle Zuschüsse an Kommunen, Linie 5 und Goethe-Theater, „mittelbar“ getrennt | ✅ | `TRANSFERS_TABELLEN.md`, 77 Ausreißer, Linie 5 nach 30 Haltestellen, keine Doppelzählung (geprüft). Kita-Zuweisungen (39,3 Mio., S. 630) nicht auf Gemeinden aufteilbar – im Plan nicht enthalten. |
| 10 | T9-Befunde korrekt und im Atlas | ✅ / K1 | Defizit 35,0 Mio., Liquidität −85,1 Mio. (2030), 26 Produkte 41,7 Mio. nachgerechnet; im Atlas auf der Startseite. Ergänzung Rücklage S. 769 nötig (K1). |
| 11 | Offene Punkte T7 und T1/R dokumentiert | ✅ | `T7_STATUS.md`, `T1_STATUS.md`, `06_RECHTSGRUNDLAGEN.md` P-R01…P-R11; Liste in Abschnitt 5. |

## 4 Bereitschaft für die Vorjahre

- **Bereit:** Schema 0.2 trägt `planjahr` und `planstand` je Wert; Vorjahresdokumente sind registriert. Die Extraktoren nehmen
  PDF und `dokument_id` als Argument und suchen ihre Seitenbereiche über Überschriften. T3 (`QUELLEN`), T5
  (`gemeinde_grunddaten.csv` je Planjahr), T8 (`--planjahr`, `--planstand`) und T9 sind darauf vorbereitet.
- **Noch anzupassen (T2):** `scripts/build_db.py` liest fest `data/hh2027/` mit `PLANJAHR = 2027`; `extract_2027.py` ist
  ein reiner 2027-Lauf; `extract_vorbericht.py` hat die Jugendhilfe-Seiten 74, 76, 81 fest eingetragen; mehrere
  Korrekturen gelten nur für Seiten des Plans 2027 (z. B. S. 98, 114). Ältere Pläne (2024 aus anderem Druckformat)
  brauchen eigene Prüfungen.
- **Quellen:** Teil I liegt für 2024 (nur Kurzfassung), 2025 (nur Entwurf) und 2026 nur als **Textfassung** vor. Für die
  Datenaufnahme braucht es die **PDFs** (Abschnitt 5).

## 5 Was Christian heute Abend liefern oder entscheiden muss

**Liefern (PC, Upload über GitHub-Website nach `raw/pdf/`):**
1. HH-Plan **Teil I als PDF**: 2026 (BV 871/2025), 2025 beschlossene Fassung (BV 724/2024, ca. 14,3 MB), 2024 vollständig
   (BV 575/2023/1). Danach nach Bedarf: Vorlagen BV 973/2026 und BV 833/2025, Jahresabschlüsse 2023–2025, fehlende Teile
   Teil II WP 2024/2025 (`T1_STATUS.md`).
2. **Leuna/FAG (T7):** amtlicher Gewerbesteuer-Hebesatz Leuna 2023–2025 und 2027; StaLa-Berechnung FAG 2026/2027 für Kreis
   und Leuna; Stand FAG 2027 bzw. Übergangs-FAG; optional Gewerbesteuer-Ist Leuna 2023–2025.
3. **Rechtstexte (R):** Wortlaut von `landesrecht.sachsen-anhalt.de` für P-R01 bis P-R11, vorrangig KomHVO § 21 und § 47
   (Liquiditätsreserve, P-R11) und FAG 2027 (P-R04).

**Entscheiden:**
1. Freigabe der Datenaufnahme Vorjahre (E-007), sobald T1 die PDFs geprüft hat.
2. Ob die Rücklagenfrage (K1) und weitere Planwidersprüche aus `05` vor dem 09.12. als Fragen an die Verwaltung gehen sollen.

## 6 Änderungen in diesem PR

- `docs/pruefung/GESAMTREVIEW_2026-12-03.md` (dieser Bericht) und `werkzeuge/gesamtreview_stichprobe.py` (Stichprobe, reproduzierbar).
- `docs/05_OFFENE_PUNKTE.md`: P-24 bis P-35 aus den Status-Dateien und K1 übernommen; P-04 und P-07 nach „Geklärt“.
- `docs/pruefung/PRUEFBERICHT_HH2027.md`: Verweis auf diesen Review (Abschnitt 15).
- Außerhalb des Repos: Projektdateien `t5/STECKBRIEFE_freiwillige_Leistungen_2027.md` und `t2/export_suche.py` durch die
  Fassung aus `main` ersetzt (k2).
