# CLAUDE.md – Haushaltsmodell Landkreis Saalekreis

## Pflichtlektüre zu Beginn JEDER Session (in dieser Reihenfolge)
1. `docs/00_PROJEKTAUFTRAG.md` – Ziel, Schwerpunkte, Qualitätsgrundsätze
2. `docs/01_PHASENPLAN.md` – aktueller Stand, nächster Schritt
3. `docs/threads/00_THREAD_PROTOKOLL.md` + `01_KENNUNGEN.md` – welcher Thread bist du, was darfst du schreiben
4. Den eigenen Auftrag `docs/threads/Tx_AUFTRAG.md`
5. **Gesamtanalyse-Threads zusätzlich:** `gesamtanalyse/00_steuerung/STEUERUNG.md` (vor Beginn, verbindlich), dann `DOKUPRAXIS.md` und `ARBEITSWEISE.md` im selben Ordner.
Bei Bedarf: `docs/02_DATENMODELL.md`, `docs/03_ENTSCHEIDUNGEN.md`, `docs/04_QUELLEN.md`, `docs/05_OFFENE_PUNKTE.md`.

## Feste Regeln
- **Ziel nicht umdeuten.** Wenn eine Aufgabe dem Projektauftrag widerspricht oder ihn erweitert: anhalten und nachfragen.
- **Belegpflicht:** Jede Zahl mit `dokument_id` und Seite. Keine Zahlen aus Erinnerung oder früheren Analysen.
- **Fakt ≠ Einstufung ≠ Bewertung** strikt trennen (siehe Projektauftrag).
- Nur in den Pfaden des eigenen Threads schreiben; Befunde an T0 über die eigene STATUS-Datei.
- Am Session-Ende: eigene `docs/threads/Tx_STATUS.md` aktualisieren, committen.
- **Vor jedem PR:** `python3 -I scripts/pruefen.py` muss GRÜN sein; Prüfklasse `[A]`–`[D]` in den PR-Titel; neue Generatoren in `GENERATOREN` (`scripts/pruefen.py`) eintragen (`docs/pruefung/QA_SYSTEM.md`).
- **Steuerungsdateien** (Liste in `STEUERUNG.md` Abschnitt 7): Wer eine ändert, erneuert nach dem Merge die Kopie in `/mnt/project-files/steuerung/` samt `00_STAND.md`.
- **Gesamtanalyse:** Basis-Startjahr HH 2028 (2027 nur enge Ausnahmen), Zielpfad und Regeln laut `STEUERUNG.md`. Passt ein Auftrag nicht dazu: erst nachfragen, dann arbeiten.
- **Lesefassungen** (Leser Landrat, Dezernentinnen, Kreistag): neue Teile und neue Versionen an Christian weitgehend aktuell, ein Durchgang der Checkliste in `STEUERUNG.md` Abschnitt 8; Kleines sammeln, kein Feinschliff.
- **Werte anderer Kreise** nur nach `analysen/vergleichskreise/README.md` verwenden (getrennt von der eigenen DB, nur HH 2026, nie in Modell oder Szenarien). Der Umfang E-007 ist damit durch Christian erweitert (23.12.2026).
- Ratsinfo (`ratsinfo.saalekreis.de`) nur einzeln und gezielt abrufen, keine ID-Scans.
- Rollen: Koordinator (Master) vergibt Aufträge; ausführende Threads liefern auf eigenem Branch per PR (E-006).
  Der Koordinator gibt PRs frei; Fragen, Karten und PRs aus dem Konzept-Thread K gibt nur Christian frei.
- Aktueller Umfang (E-007): Datenaufnahme HH 2024–2027 freigegeben (2026: Satzung voll, 1. Nachtrag als Änderungsebene;
  2024/2025 seit 03.12.2026 22:27 Uhr). Textauswertungen um historische Daten ergänzen.

## Konventionen
- Sprache: Deutsch, präzise Fachbegriffe (Doppik LSA, KomHVO, KVG LSA, SGB VIII …).
- Versionierung nach Nutzbarkeitsgrad: 0.x nicht durchgängig nutzbar · x.0 nutzbare Stufe · x.y abgenommene Etappe;
  reine Fehlerkorrekturen ohne neue Versionsnummer. Versions-Tags `v0.1`, `v0.2` …
- Commit-Nachrichten auf Deutsch, Stichpunkte im Klartext – man muss Änderungen ohne Diff verstehen können.
- Python: `pdfplumber`, `sqlite3`; Skripte mit `python3 -I scripts/<name>.py` aus dem Repo-Root.

## Struktur
```
docs/        Leitdokumente (00–05) + threads/ (Aufträge, Status)
raw/pdf/     Original-PDFs (+ MANIFEST.csv)      raw/text/  Textextrakte
scripts/     Extraktion & DB-Aufbau               db/        schema.sql, haushalt.sqlite
data/        Zwischenergebnisse (CSV/JSONL)       analysen/  Berichte T3–T5
dashboard/   Darstellung T6                       tests/     Plausibilitätsprüfungen
```
