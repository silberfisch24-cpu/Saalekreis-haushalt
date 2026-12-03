# T2 – Parser & Datenbank · Auftrag 01 (Phase 2, startet nach T1)

> **Hinweis (03.12.2026, E-007):** Datenaufnahme zunächst nur für **HH 2027** (BV 062/2026, Voll-PDF in `raw/pdf/`). Für 2024–2026
> Parser und Modell nur vorbereiten, keine Daten laden, bis Christian die Vorjahres-PDFs freigibt. Die Arbeit an 2027 läuft im
> Thread „T2 HH 2027 erfassen und modellieren“. BV 062/2026 ist Stand 03.12.2026 **Vorlage**, nicht Beschluss → Planstand entsprechend erfassen (P-07).

**Werkzeug:** Claude-Code-Thread in der Cloud (eigener Branch, Lieferung per PR).
**Ziel:** Volltext-PDFs HH 2024–2027 strukturiert in `db/haushalt.sqlite` (Schema `db/schema.sql`, Erläuterung `docs/02_DATENMODELL.md`).

## Ausgangslage (Version 0.1)
- `scripts/build_db.py` baut eine Prototyp-DB aus Vorbericht-Teiltexten (Drive, S. 1–80).
- Extraktoren: `extract_ergebnis.py` (Pos. 1–17), `extract_budgets.py` (Budgettabellen), `extract_zuschuesse.py`, `sections.py`.
- Bekannte Lücken: `docs/05_OFFENE_PUNKTE.md` P-03, P-04.

## Aufgaben
1. Textextraktion je Seite mit `pdfplumber` (Tabellen) → Tabelle `seite` (Seitentexte, für Belegstellen und Volltextsuche).
2. Parser je Dokumentteil, jeweils mit **Seitenzahl**:
   - Gesamtergebnisplan / Gesamtfinanzplan (alle Spalten: Ergebnis Vorvorjahr, Ansatz Vorjahr, Ansatz, Finanzplanung +1…+3)
   - Teilergebnispläne je Budget/Produkt (Kontenzeilen)
   - Stellenplan (Detail: Ämter, Besoldungs-/Entgeltgruppen; Übersicht; befristete Stellen)
   - Anlage Zuweisungen und Zuschüsse inkl. Projektförderung
   - Investitionsprogramm, Verpflichtungsermächtigungen
   - Kennzahlentabellen Jugendhilfe (alle Jahresformate)
3. Plausibilitätsprüfungen als Tests (`tests/`): Summen Teilpläne = Gesamtplan; Vorjahr + Differenz = Planjahr; Zeilensummen.
4. Planstände getrennt abbilden (Entwurf / Beschluss / Nachtrag / Ist).

## Abnahme
Alle Tests grün; Stichprobe 20 Werte gegen Original korrekt; `docs/threads/T2_STATUS.md` aktualisiert.
