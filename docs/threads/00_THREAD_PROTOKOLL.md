# Thread-Organisation (Arbeitsumgebung mit mehreren Threads)

> **Leitdokument.** Das Projekt wird in getrennten Arbeits-Threads (Chats / Claude-Code-Sessions) bearbeitet.
> Jeder Thread hat einen klaren Auftrag, eigene Zuständigkeit und berichtet über eine Statusdatei im Repo.
> Das GitHub-Repo ist die **einzige gemeinsame Wahrheit** – Threads tauschen sich nur über Dateien im Repo aus.

## Threads

| ID | Thread | Werkzeug | Zuständig für | Schreibt in |
|---|---|---|---|---|
| T0 | **Leitstand** (Projektleitung) | claude.ai | Leitdokumente, Priorisierung, Integration, Abnahme, Entscheidungslog | `docs/00–05`, `docs/threads/*_AUFTRAG.md` |
| T1 | **Quellen & Download** | Claude Code lokal | Dokumente aus Ratsinfo beschaffen, Quellenverzeichnis, Prüfsummen | `raw/pdf/`, `docs/04_QUELLEN.md` (Tabellenzeilen) |
| T2 | **Parser & Datenbank** | Claude Code (lokal oder Web) | PDF → Text → Tabellen → SQLite, Plausibilitätsprüfungen, Tests | `scripts/`, `db/`, `data/`, `tests/` |
| T3 | **Analyse Jugendhilfe** | claude.ai | Budget 07 / PB 36: Entwicklung, Fallzahlen, Kosten je Fall, Treiber | `analysen/jugendhilfe/` |
| T4 | **Analyse Stellenplan & Personal** | claude.ai | Stellen, Mehrungen, Besetzung, Personalaufwand | `analysen/personal/` |
| T5 | **Freiwillige Leistungen & Einstufung** | claude.ai | Tabelle `aufgabenart`: Pflicht/freiwillig je Position mit Rechtsgrundlage | `analysen/aufgabenart/`, `data/aufgabenart.csv` |
| T6 | **Dashboard & Darstellung** | claude.ai | Interaktive Auswertungen auf DB-Basis | `dashboard/` |

## Spielregeln für jeden Thread
1. **Start:** `CLAUDE.md`, `docs/00_PROJEKTAUFTRAG.md`, `docs/01_PHASENPLAN.md` und den eigenen `docs/threads/Tx_AUFTRAG.md` lesen.
2. **Zuständigkeit:** Nur in den eigenen Pfaden schreiben. Bedarf an anderen Bereichen → Eintrag in `docs/threads/Tx_STATUS.md` unter „Anfragen an andere Threads“.
3. **Ende jeder Session:** `docs/threads/Tx_STATUS.md` aktualisieren (Erledigt · Ergebnisse · Befunde · Nächster Schritt · Anfragen) und committen.
4. **Befunde** (Widersprüche, Auffälligkeiten) gehen zusätzlich an T0 → `docs/05_OFFENE_PUNKTE.md` (nur T0 pflegt diese Datei).
5. **Zahlen** nur aus `db/haushalt.sqlite` bzw. Originaldokumenten, nie aus anderen Analysen oder Erinnerung.
6. **Grundsatzänderungen** (Ziel, Umfang, Schema) nur über T0 und `docs/03_ENTSCHEIDUNGEN.md`.

## Ablauf
T0 schreibt Auftrag → Thread arbeitet → Thread aktualisiert STATUS + committet → T0 liest STATUS, integriert, aktualisiert Phasenplan, erteilt nächsten Auftrag.

## Thread starten (Vorlage für die erste Nachricht)
> Du bist Thread **Tx – <Name>** im Projekt Haushaltsmodell Saalekreis (Repo `silberfisch24-cpu/saalekreis-haushalt`).
> Lies `CLAUDE.md`, `docs/00_PROJEKTAUFTRAG.md`, `docs/01_PHASENPLAN.md`, `docs/threads/00_THREAD_PROTOKOLL.md` und `docs/threads/Tx_AUFTRAG.md`.
> Arbeite den Auftrag ab und aktualisiere am Ende `docs/threads/Tx_STATUS.md`.
