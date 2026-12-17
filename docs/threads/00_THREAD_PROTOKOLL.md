# Thread-Organisation

> **Leitdokument (≤ 3 KB).** Langfassung bis 16.12.2026: `docs/archiv/00_THREAD_PROTOKOLL_bis_2026-12-16.md`.
> Das Repo ist die einzige gemeinsame Wahrheit: Ergebnisse gelten erst, wenn sie per PR in `main` gemergt sind.

## Rollen
- **Christian** – Auftraggeber, fachliche Abnahme, liefert Quell-PDFs.
- **Koordinator (Master)** – stimmt sich mit Christian ab, startet Threads, vergibt Aufträge, gibt PRs frei;
  programmiert und recherchiert nicht selbst.
- **Ausführende Threads** – je ein Auftrag, eigener Branch, Lieferung per PR. Namen `<Kennung> – <Thema>`, je Kennung ein aktiver Thread.
- **K – Konzept & Entscheidungen:** Fragen, Karten und PRs aus K gibt **nur Christian** frei.

## Kennungen
Tabelle mit Thema und Schreibpfaden je Kennung: `docs/threads/01_KENNUNGEN.md`. Neue Kennungen nur durch den Koordinator.

## Spielregeln
1. **Start:** `CLAUDE.md`, `00_PROJEKTAUFTRAG.md`, `01_PHASENPLAN.md`, dieses Dokument, eigener Auftrag.
2. **Nur eigene Pfade.** Bedarf an anderen Bereichen an den Koordinator.
3. **Lieferung:** eigener Branch, PR; Prüfung durch P, Freigabe durch den Koordinator (K: Christian).
4. **Ende jeder Session:** eigene STATUS-Datei aktualisieren und committen.
5. **Befunde** an den Koordinator → `05_OFFENE_PUNKTE.md`.
6. **Zahlen** nur aus der DB oder Originaldokumenten.
7. **Grundsatzänderungen** nur über Koordinator und Christian mit Eintrag in `03_ENTSCHEIDUNGEN.md`.
8. **Atlas:** erst Prüfung P und Merge, dann Veröffentlichung durch T2 mit neuer Datenversion.
