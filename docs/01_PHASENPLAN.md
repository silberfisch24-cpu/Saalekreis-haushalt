# 01 – Phasenplan und Status

> **Leitdokument.** Wird am Ende jeder Arbeitssession aktualisiert (Status, nächster Schritt).
> Versionierung nach Nutzbarkeitsgrad: **0.x** = noch nicht durchgängig nutzbar · **x.0** = neue nutzbare Stufe · **x.y** = abgenommene Etappe.
> Reine Fehlerkorrekturen ohne Funktions-/Designänderung erhalten keine neue Versionsnummer.

## Aktueller Stand
- **Version:** 0.1 (Prototyp, 02.12.2026)
- **Nächster Schritt:** Phase 1 – Volltext-PDFs lokal laden (Claude Code, Auftrag `AUFTRAG_LOKAL_01_Download.md`)
- **Blocker:** Ratsinfo aus Cloud nicht erreichbar; Drive-Connector lädt nur bis 10 MB / Text nur S. 1–80

## Phasen

| Phase | Inhalt | Ergebnis / Abnahmekriterium | Version | Status |
|---|---|---|---|---|
| 0 | Klärung, Quellenlage, Architektur, Leitdokumente, Prototyp-Extraktion | Leitdokumente, Schema, DB 0.1 aus Vorbericht-Teiltexten | 0.1 | ✅ erledigt |
| 1 | Quellenbeschaffung 2024–2027 | Alle Haushaltspläne (Teil I), Nachträge, Jahresabschlüsse 2023–2025, BV 062/2026 inkl. Anlagen als PDF im Repo; Quellenverzeichnis vollständig | 0.2 | ⏳ offen |
| 2 | Parser Volltext 2024–2027 | Gesamtergebnis-/Finanzplan, Teilergebnispläne je Produkt, Stellenplan (Detail), Investitionsprogramm, Zuschussanlage strukturiert in DB; Summenprüfungen grün | 0.3 | offen |
| 3 | Textebene & Verknüpfung | Vorbericht + Produkterläuterungen als Abschnitte mit Produkt-/Budgetbezug, Volltextsuche | 0.4 | offen |
| 4 | Einstufung Pflicht / freiwillig | Jede Produkt-/Kontoposition 2024–2027 eingestuft mit Rechtsgrundlage + Begründung; Quote „gestaltbar“ in EUR | 0.5 | offen |
| 5 | Auswertung & Dashboard (Schwerpunkte) | Dashboard Stellenplan, Jugendhilfe, freiwillige Leistungen, Gesamtentwicklung; Plan-Ist- und Planstands-Vergleich | **1.0** | offen |
| 6 | Review / Abnahme Stufe 1 | Stichprobenprüfung gegen Originale (≥ 50 Werte), Befunde geklärt | 1.1 | offen |
| 7 | Erweiterung 2020–2023 (Stufe 2) | Parser für ältere Formate, Überleitungstabellen | 2.0 | offen |
| 8 | Laufende Pflege | Jährlich: neuer Haushalt, Nachträge, Jahresabschluss | x.y | – |

## Sessionprotokoll (kurz, neueste oben)
- **02.12.2026 (claude.ai, Abschluss):** Repo `silberfisch24-cpu/saalekreis-haushalt` angelegt und befüllt; Leitstand wechselt in
  ein claude.ai-Projekt – Einrichtung siehe `docs/UEBERGABE_CLAUDE_AI_PROJEKT.md`.
- **02.12.2026 (claude.ai):** BV 062/2026 (HH 2027) im Ratsinfo gefunden; Drive-Bestand gesichtet; Vorbericht-Teiltexte
  2020/22/23/24/25/26 extrahiert; Schema 0.1 + DB 0.1 gebaut; Leitdokumente angelegt; 3 Prüfpunkte erfasst.
