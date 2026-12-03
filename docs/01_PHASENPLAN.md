# 01 – Phasenplan und Status

> **Leitdokument.** Wird am Ende jeder Arbeitssession aktualisiert (Status, nächster Schritt).
> Versionierung nach Nutzbarkeitsgrad: **0.x** = noch nicht durchgängig nutzbar · **x.0** = neue nutzbare Stufe · **x.y** = abgenommene Etappe.
> Reine Fehlerkorrekturen ohne Funktions-/Designänderung erhalten keine neue Versionsnummer.

## Aktueller Stand
- **Version:** 0.1 (Prototyp, 02.12.2026)
- **Fokus (Vorgabe Christian, 03.12.2026, E-007):** HH 2027 vollständig erfassen und modellieren. Vorjahre: nur Modell
  vorbereiten, **keine Datenaufnahme**, bis Christian bestätigt, dass alle PDFs korrekt vorliegen. Fehlende Dateien liefert
  Christian über die Claude-App auf seinem PC nach (voraussichtlich Abend 03.12.2026).
- **Zweck HH 2027:** Vorbereitung der Kreistagssitzung am **09.12.2026** (BV 062/2026 ist Stand 03.12.2026 Vorlage, noch nicht beschlossen).
- **Nächster Schritt:** Phase 2 für HH 2027 – Parser/DB auf Basis der Voll-PDFs BV 062/2026 (Thread „T2 HH 2027 erfassen und modellieren“). Parallel: fehlende Vorjahres-PDFs per Upload (E-008), Lückenliste in `docs/threads/T1_STATUS.md`.
- **Quellenlage:** HH 2027 (BV 062/2026) vollständig als PDF in `raw/pdf/` (PR #1 und #2 gemergt; Anl 3 Anh 3 nur Scan, OCR nötig).
  Vorjahre nur teilweise als PDF, teils nur als Textfassung.
- **Einschränkungen:** Ratsinfo aus der Cloud gesperrt; Drive-Connector max. 10 MB; Chat-Upload wandelt große PDFs in .txt um.
  Funktionierender Weg: Upload über die GitHub-Website nach `raw/pdf/` (max. 25 MB je Datei).

## Phasen

| Phase | Inhalt | Ergebnis / Abnahmekriterium | Version | Status |
|---|---|---|---|---|
| 0 | Klärung, Quellenlage, Architektur, Leitdokumente, Prototyp-Extraktion | Leitdokumente, Schema, DB 0.1 aus Vorbericht-Teiltexten | 0.1 | ✅ erledigt |
| 1 | Quellenbeschaffung 2024–2027 | Alle Haushaltspläne (Teil I), Nachträge, Jahresabschlüsse 2023–2025, BV 062/2026 inkl. Anlagen als PDF im Repo; Quellenverzeichnis vollständig | 0.2 | 🟡 teilweise: 2027 vollständig, Vorjahre offen (`T1_STATUS.md`) |
| 2 | Parser Volltext 2024–2027 | Gesamtergebnis-/Finanzplan, Teilergebnispläne je Produkt, Stellenplan (Detail), Investitionsprogramm, Zuschussanlage strukturiert in DB; Summenprüfungen grün | 0.3 | ⏳ läuft für 2027; Vorjahre nur Modellvorbereitung (E-007) |
| 3 | Textebene & Verknüpfung | Vorbericht + Produkterläuterungen als Abschnitte mit Produkt-/Budgetbezug, Volltextsuche | 0.4 | offen |
| 4 | Einstufung Pflicht / freiwillig | Jede Produkt-/Kontoposition 2024–2027 eingestuft mit Rechtsgrundlage + Begründung; Quote „gestaltbar“ in EUR | 0.5 | offen |
| 5 | Auswertung & Dashboard (Schwerpunkte) | Dashboard Stellenplan, Jugendhilfe, freiwillige Leistungen, Gesamtentwicklung; Plan-Ist- und Planstands-Vergleich | **1.0** | offen |
| 6 | Review / Abnahme Stufe 1 | Stichprobenprüfung gegen Originale (≥ 50 Werte), Befunde geklärt | 1.1 | offen |
| 7 | Erweiterung 2020–2023 (Stufe 2) | Parser für ältere Formate, Überleitungstabellen | 2.0 | offen |
| 8 | Laufende Pflege | Jährlich: neuer Haushalt, Nachträge, Jahresabschluss | x.y | – |

## Sessionprotokoll (kurz, neueste oben)
- **03.12.2026 (Koordinator + Threads):** Projekt läuft als Claude-Projekt mit Koordinator und Threads (E-006).
  PR #1 und #2 gemergt: HH 2027 (BV 062/2026) vollständig als PDF. Vorgabe Christian: 2027 zuerst, Vorjahre ruhen (E-007).
  Quellenbeschaffung per GitHub-Upload (E-008). Führungsdokumente an den neuen Stand angepasst.
- **02.12.2026 (claude.ai, Abschluss):** Repo `silberfisch24-cpu/saalekreis-haushalt` angelegt und befüllt; Leitstand wechselt in
  ein claude.ai-Projekt – Einrichtung siehe `docs/UEBERGABE_CLAUDE_AI_PROJEKT.md`.
- **02.12.2026 (claude.ai):** BV 062/2026 (HH 2027) im Ratsinfo gefunden; Drive-Bestand gesichtet; Vorbericht-Teiltexte
  2020/22/23/24/25/26 extrahiert; Schema 0.1 + DB 0.1 gebaut; Leitdokumente angelegt; 3 Prüfpunkte erfasst.
