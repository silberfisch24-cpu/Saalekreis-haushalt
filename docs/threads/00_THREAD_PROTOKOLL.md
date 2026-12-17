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
| Kennung | Thema | Pfade |
|---|---|---|
| T0 | Führungsdokumente (abgeschlossen) | `docs/00–05` |
| T1 | Quellen | `raw/`, `docs/04_QUELLEN.md` |
| T2 | Parser, DB, Atlas (veröffentlicht als einziger) | `scripts/ db/ data/ tests/ dashboard/` |
| T3 / T4 / T5 | Jugendhilfe / Stellenplan / Pflicht-freiwillig | `analysen/jugendhilfe/`, `personal/`, `aufgabenart/` + `data/aufgabenart.csv` |
| T7 / T8 / T9 / T10 | Leuna-Kreisumlage / Textbericht / Hauptbefunde / Verbindlichkeiten | `analysen/leuna_kreisumlage/`, `gesamtbericht/`, `hauptbefunde/`, `verbindlichkeiten_ruecklagen/` |
| T11 / T12 / T13 / T14 | Atlas-Struktur / Konnexität / Plananpassung / Musikschulen | `dashboard/`, `analysen/konnexitaet/` u. a. |
| T15 / T16 / T17 | Langfristlinien / Konsolidierungs- / Jugendhilfe-Kostenkonzepte anderer Kommunen | `analysen/langfristlinien/`, `konsolidierung_vergleich/`, `jugendhilfe_konzepte/` |
| P | Unabhängige Prüfung (prüft und merged PRs) | `docs/pruefung/` |
| R | Rechtsgrundlagen LSA | `docs/06_RECHTSGRUNDLAGEN.md`, `docs/recht/` |
| A | Aufräumlauf alle 2 Nächte (Struktur, keine Inhalte) | `docs/` (Struktur), `docs/archiv/` |
| V | Vorjahre: Haushalte und Verwaltungstexte 20xx, Texte je Amt (E-021) | `data/hh20xx/`, `data/ja/`, `data/texte/`, `analysen/texte_chronologisch/` |
| K | Konzept & Entscheidungen | keine eigenen Pfade |
| Ü | Überwachung Nachtschicht (abgeschlossen) | – |

Im Zweifel gilt die Pfadtabelle im Archiv. Status je Thread: `docs/threads/<Kennung>_STATUS.md`. Neue Kennungen nur durch den Koordinator.

## Spielregeln
1. **Start:** `CLAUDE.md`, `00_PROJEKTAUFTRAG.md`, `01_PHASENPLAN.md`, dieses Dokument, eigener Auftrag.
2. **Nur eigene Pfade.** Bedarf an anderen Bereichen an den Koordinator.
3. **Lieferung:** eigener Branch, PR; Prüfung durch P, Freigabe durch den Koordinator (K: Christian).
4. **Ende jeder Session:** eigene STATUS-Datei aktualisieren und committen.
5. **Befunde** an den Koordinator → `05_OFFENE_PUNKTE.md`.
6. **Zahlen** nur aus der DB oder Originaldokumenten.
7. **Grundsatzänderungen** nur über Koordinator und Christian mit Eintrag in `03_ENTSCHEIDUNGEN.md`.
8. **Atlas:** erst Prüfung P und Merge, dann Veröffentlichung durch T2 mit neuer Datenversion.
