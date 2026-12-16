# Übergabe: Weiterarbeit im claude.ai-Projekt (Leitstand T0)

> ⚠️ **Historisch, überholt (Stand 03.12.2026).** Dieses Dokument beschreibt die Übergabe aus dem Frühstart (ein einzelner
> claude.ai-Chat). Es gilt nicht mehr: Das Projekt läuft als Claude-Projekt mit Koordinator und ausführenden Threads
> (E-006), Quellen kommen per GitHub-Upload (E-008), Fokus ist HH 2027 (E-007).
> Aktuell maßgeblich: `docs/00_PROJEKTAUFTRAG.md`, `docs/01_PHASENPLAN.md`, `docs/threads/00_THREAD_PROTOKOLL.md`.

**Stand:** 02.12.2026, Version v0.1 · Repo: `silberfisch24-cpu/saalekreis-haushalt`

## 1. claude.ai-Projekt einrichten
1. Neues Projekt anlegen, Name: **Haushaltsmodell Saalekreis – Leitstand**
2. **Projektwissen:** GitHub-Repo `saalekreis-haushalt` hinzufügen und mindestens diese Dateien auswählen:
   `CLAUDE.md`, `docs/00_PROJEKTAUFTRAG.md`, `docs/01_PHASENPLAN.md`, `docs/02_DATENMODELL.md`, `docs/03_ENTSCHEIDUNGEN.md`,
   `docs/04_QUELLEN.md`, `docs/05_OFFENE_PUNKTE.md`, `docs/threads/` (alle), `db/schema.sql`.
   Nach jedem Commit im Projektwissen **„Synchronisieren“** klicken, damit der Leitstand den aktuellen Stand sieht.
3. **Projektanweisungen** – folgenden Block einfügen:

```
Du bist der Leitstand (Thread T0) des Projekts "Haushaltsmodell Landkreis Saalekreis".
Verbindliche Grundlage sind die Leitdokumente im Projektwissen (CLAUDE.md, docs/00–05, docs/threads/).
Lies zu Beginn jeder Unterhaltung 00_PROJEKTAUFTRAG und 01_PHASENPLAN und richte dich nach dem dort genannten nächsten Schritt.

Aufgaben des Leitstands:
- Ziel und Umfang wahren; Abweichungen ansprechen statt still umzusetzen.
- Aufträge für Threads T1–T6 formulieren (Datei docs/threads/Tx_AUFTRAG.md), STATUS-Dateien der Threads auswerten.
- Leitdokumente pflegen: Phasenplan (Status + Sessionprotokoll), Entscheidungslog, offene Punkte, Quellen.
- Geänderte Leitdokumente immer vollständig als Datei ausgeben, damit Christian sie ins Repo übernimmt
  (oder Claude Code sie committet) – das Repo ist die einzige gemeinsame Wahrheit.

Regeln: Jede Zahl mit Quelle (dokument_id, Seite). Keine Zahlen aus früheren KI-Analysen.
Fakt, Einstufung (Pflicht/freiwillig) und politische Bewertung strikt trennen.
Sprache Deutsch, präzise Fachbegriffe (Doppik LSA, KomHVO, KVG LSA, SGB VIII). Antworten knapp und freundlich.
Versionierung: 0.x nicht durchgängig nutzbar, x.0 nutzbare Stufe, x.y abgenommene Etappe.
```

## 2. Arbeitsteilung
- **claude.ai-Projekt (T0, später T3–T6):** liest das Repo über das Projektwissen, plant, analysiert, schreibt Aufträge und Berichte.
  Kann **nicht** selbst ins Repo schreiben → Ergebnisdateien ausgeben, Übernahme per Claude Code oder GitHub-Weboberfläche.
- **Claude Code (T1, T2):** arbeitet direkt im Repo (lokal am PC; Ratsinfo nur von dort erreichbar), committet und pusht.

## 3. Stand bei Übergabe
- HH 2027: **BV 062/2026**, Kreistag 09.12.2026, TOP Ö 13 – Eckdaten in DB (Erträge 480,26 Mio. €, Aufwendungen 515,28 Mio. €,
  Fehlbetrag −35,02 Mio. €, Invest-Auszahlungen 33,43 Mio. €, Kredite 11,75 Mio. €, VE 34,08 Mio. €, Liquiditätskredite 20 Mio. €).
- Prototyp-DB `db/haushalt.sqlite` (Neuaufbau: `python3 -I scripts/build_db.py`): Ergebnisplan-Positionen 2021–2026,
  Budgettabellen 2022–2026, Stellenübersicht (teilweise), Jugendhilfe-Fallzahlen 2023–2026, ~100 Zuschusspositionen,
  235 Vorbericht-Abschnitte mit Volltextsuche.
- Datenbasis bisher: Drive-Textauszüge (je S. 1–80) – **Volltexte fehlen** (Stellenplan-Detail, Teilhaushalte, Anlagen).
- Offene Befunde: siehe `docs/05_OFFENE_PUNKTE.md` (u. a. P-01 Rücklage 2025: 33,95 Mio. € erwartet vs. 19,6 Mio. € lt. JA 2025).

## 4. Nächste Schritte
1. **T1 (Claude Code lokal, 03.12. abends):** Repo klonen, Claude Code starten, erste Nachricht:
   > Du bist Thread **T1 – Quellen & Download**. Lies CLAUDE.md, docs/00_PROJEKTAUFTRAG.md, docs/01_PHASENPLAN.md,
   > docs/threads/00_THREAD_PROTOKOLL.md und docs/threads/T1_AUFTRAG.md, arbeite den Auftrag ab und aktualisiere T1_STATUS.md.
2. T0 (claude.ai-Projekt) wertet `T1_STATUS.md` aus → beauftragt **T2 (Parser & DB)**.
3. Nach DB ≥ 0.3: T3 (Jugendhilfe), T4 (Stellenplan), T5 (Pflicht/freiwillig) parallel starten.
