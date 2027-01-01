# CLAUDE.md – Haushaltsmodell Landkreis Saalekreis

## Pflichtlektüre zu Beginn JEDER Session (in dieser Reihenfolge)
1. `docs/00_PROJEKTAUFTRAG.md` – Ziel, Schwerpunkte, Qualitätsgrundsätze
2. `docs/01_PHASENPLAN.md` – aktueller Stand, nächster Schritt
3. `docs/threads/00_THREAD_PROTOKOLL.md` + `01_KENNUNGEN.md` – welcher Thread bist du, was darfst du schreiben
4. Den eigenen Auftrag `docs/threads/Tx_AUFTRAG.md`
5. **Gesamtanalyse-Threads zusätzlich:** `gesamtanalyse/00_steuerung/STEUERUNG.md` (verbindlich), dann `DOKUPRAXIS.md`, `ARBEITSWEISE.md`.
Bei Bedarf: `docs/02_DATENMODELL.md`, `03_ENTSCHEIDUNGEN.md`, `04_QUELLEN.md`, `05_OFFENE_PUNKTE.md`.

## Feste Regeln
- **Ziel nicht umdeuten.** Widerspricht oder erweitert eine Aufgabe den Projektauftrag: anhalten und nachfragen.
- **Belegpflicht:** Jede Zahl mit `dokument_id` und Seite, keine Zahlen aus Erinnerung oder früheren Analysen.
- **Fakt ≠ Einstufung ≠ Bewertung** strikt trennen (siehe Projektauftrag).
- Nur in den eigenen Pfaden schreiben; Befunde über die eigene STATUS-Datei. Am Session-Ende `docs/threads/Tx_STATUS.md` aktualisieren, committen.
- **Vor jedem PR:** `python3 -I scripts/pruefen.py` GRÜN; Prüfklasse `[A]`–`[D]` im PR-Titel; neue Generatoren in `GENERATOREN` eintragen (`docs/pruefung/QA_SYSTEM.md`).
- **Steuerungsdateien** (Liste `STEUERUNG.md` Abschn. 7): Wer eine ändert, erneuert nach dem Merge die Kopie in `/mnt/project-files/steuerung/` samt `00_STAND.md`.
- **Gesamtanalyse:** Basis-Startjahr HH 2028 (2027 nur enge Ausnahmen), Maßstab drei Ziele plus Nebenziel, gedämpftes Wachstum und Regeln laut `STEUERUNG.md`; passt ein Auftrag nicht: erst fragen.
- **Lesefassungen** (Landrat, Dezernentinnen, Kreistag): neue Teile/Versionen weitgehend aktuell an Christian, ein Durchgang Checkliste `STEUERUNG.md` Abschn. 8; Kleines sammeln, kein Feinschliff.
- **Umfang:** HH 2019–2027 (Details E-007, E-021). Werte anderer Kreise nur nach `analysen/vergleichskreise/README.md` (getrennt von der eigenen DB, nur HH 2026, nie in Modell oder Szenarien; Christian 23.12.2026).
- Ratsinfo (`ratsinfo.saalekreis.de`) nur einzeln und gezielt abrufen, keine ID-Scans.
- Rollen: Koordinator vergibt Aufträge; Threads liefern auf eigenem Branch per PR (E-006). Freigabe durch den Koordinator (PRs ohne Zahlen: Autor nach grüner Prüfung, DOKUPRAXIS §9); Fragen, Karten und PRs aus K gibt nur Christian frei.

## Konventionen
- Deutsch, präzise Fachbegriffe (Doppik LSA, KomHVO, KVG LSA, SGB VIII …).
- Versionierung: 0.x nicht durchgängig nutzbar · x.0 nutzbare Stufe · x.y abgenommene Etappe; Fehlerkorrekturen ohne neue Nummer; Tags `v0.1` …
- Commits auf Deutsch, Stichpunkte im Klartext.
- Python: `pdfplumber`, `sqlite3`; Skripte mit `python3 -I scripts/<name>.py` aus dem Repo-Root.

## Struktur
`docs/` Leitdokumente + `threads/` · `raw/` PDFs und Texte · `scripts/` Extraktion, DB, Prüfung · `db/` SQLite je Jahr ·
`data/` Zwischenergebnisse · `analysen/` Berichte · `gesamtanalyse/` Konsolidierung · `dashboard/` Atlas
