# 01 – Phasenplan und Stand

> **Leitdokument (≤ 3 KB).** Stand und nächster Schritt; Historie: `docs/archiv/01_PHASENPLAN_bis_2026-12-16.md`, `CHANGELOG.md`.
> Versionierung: 0.x nicht durchgängig nutzbar · x.0 nutzbare Stufe · x.y abgenommene Etappe.

## Stand (24.12.2026)
- **Version:** 0.1 im Repo (keine Tags). Neue Versionsnummer für den nutzbaren Stand HH 2027 vergibt der Koordinator mit Christian.
- **HH 2027** (BV 062/2026, ohne weitere Änderungen beschlossen; Dateien und DB tragen weiter den Planstand „Vorlage“, Inhalt gleich; Rücklage rund 20 Mio. EUR bestätigt, 30.12.2026): voll in der DB, Haushaltsatlas online (Datenversion unten auf jeder Seite),
  Auswertungen in 5 Kategorien, Prüfung durch P.
- **Vorjahre** (E-021): 2024–2026 voll in der DB (2024 seit PR #364), 2020–2023 auf Gesamt- und Budgetebene
  (`db/haushalt_JAHR.sqlite`); dazu seit 21.12.2026 je Produkt im Zuschnitt 2027 Ist 2018–2025 und Ansatz 2020–2027
  (`data/zeitreihe/`, Ist 2019/2020 vorläufig aus Entwürfen, Bericht `BERICHT_VERGLEICHBARKEIT.md`);
  Jahresabschlüsse 2019–2024 als Eckwerte; Verwaltungstexte 2020–2027 in `data/texte/`.
- **Gesamtanalyse Haushaltskonsolidierung** (E-022, T20 mit Teil-Threads): läuft in `gesamtanalyse/`, Steuerung
  `gesamtanalyse/00_steuerung/`.

## Phasen
| Phase | Inhalt | Version | Status |
|---|---|---|---|
| 0 | Klärung, Architektur, Leitdokumente | 0.1 | ✅ |
| 1 | Quellen 2024–2027 | 0.2 | ✅ PDFs im Repo inkl. Genehmigungen 2020–2025 (#360); fehlt: JA 2025 (unveröffentlicht) |
| 2 | Parser / DB, Summenprüfungen grün | 0.3 | ✅ 2024–2027 |
| 3 | Textebene, Volltextsuche | 0.4 | ✅ 2027 · 🟡 Vorjahre |
| 4 | Einstufung Pflicht/freiwillig mit Rechtsgrundlage | 0.5 | ✅ 2027 · 🟡 Vorjahre |
| 5 | Auswertung & Atlas inkl. Plan-Ist | **1.0** | 🟡 2027 weitgehend; Plan-Ist 2023–2025 im Atlas |
| 6 | Abnahme Stufe 1: Stichprobe ≥ 50 Werte gegen Originale | 1.1 | 🟡 Prüfung P für 2027; Abnahme offen |
| 7 | Stufe 2 (2020–2023) | 2.0 | 🟡 Gesamt-/Budgetebene und Texte erfasst (E-021) |
| 8 | Laufende Pflege | x.y | – |

Ausführliche Abnahmekriterien je Phase: Archivfassung (gelten weiter).

## Nächste Schritte
1. QA-Gate für Code und Daten (Vorschlag `/mnt/project-files/qa/QA_ANALYSE_2026-12-16.md`) – wartet auf Christian.
2. Gesamtanalyse Haushaltskonsolidierung (T20, E-022; Steuerung `gesamtanalyse/00_steuerung/STEUERUNG.md`):
   Reihenfolge Einleitung 1–6, A, B, C, V, K, D, E, Abschlussrechnung, Fahrplan, Anhänge.
   Teil D: alle Kapitel auf B0 und eine Zählweise (vorläufig abgeschlossen bzw. Entwurf); Hauptrechnung und Realszenario
   von T19 (Werte nur aus `analysen/szenarien/out/`). C, V-01–05, K, E vorläufig abgeschlossen; V-06 Entwurf.
   **Nächste Schritte:** neue Lesefassungen weitgehend aktuell (STEUERUNG Abschnitt 8):
   Teil 1–6 (v19), Teil A neu (höchstens zwei Seiten), Teil B; danach Seite Abschlussrechnung, Fahrplan,
   Personalkapitel im Querschnitt, Gesamtdokument.
3. Offene Punkte und Fragen an die Kämmerei: `05_OFFENE_PUNKTE.md`.
4. Aufräumlauf alle 2 Nächte (Thread A), Berichte in `/mnt/project-files/a/`.
